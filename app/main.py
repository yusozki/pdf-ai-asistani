from fastapi import FastAPI, Request, UploadFile, File, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pathlib import Path
import shutil
import uuid

from app.config import TOP_K
from app.pdf_reader import pdf_to_text
from app.rag import find_relevant_chunks, build_document_chunks
from app.llm_provider import ask_local_model

app = FastAPI(
    title="PDF AI Asistanı",
    description="Local Ollama destekli PDF tabanlı RAG web uygulaması.",
    version="1.0.0"
)

BASE_DIR = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"
UPLOAD_DIR = BASE_DIR / "uploads"

UPLOAD_DIR.mkdir(exist_ok=True)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

DOCUMENTS = {}


def clear_all_documents():
    DOCUMENTS.clear()

    for file_path in UPLOAD_DIR.glob("*"):
        if file_path.is_file() and file_path.name != ".gitkeep":
            file_path.unlink()


def get_document_list():
    return [
        {
            "id": doc_id,
            "filename": doc["filename"],
            "text_length": len(doc["text"]),
            "chunk_count": len(doc["chunks"])
        }
        for doc_id, doc in DOCUMENTS.items()
    ]


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    clear_all_documents()

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )


@app.get("/api/health")
async def health_check():
    return {
        "status": "ok",
        "message": "PDF AI Asistanı çalışıyor."
    }


@app.post("/api/upload")
async def upload_pdfs(files: list[UploadFile] = File(...)):
    if not files:
        raise HTTPException(status_code=400, detail="Hiç dosya seçilmedi.")

    uploaded_files = []

    for file in files:
        if not file.filename.lower().endswith(".pdf"):
            continue

        doc_id = uuid.uuid4().hex
        safe_filename = Path(file.filename).name
        saved_filename = f"{doc_id}_{safe_filename}"
        file_path = UPLOAD_DIR / saved_filename

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        pdf_text = pdf_to_text(file_path)

        if not pdf_text:
            pdf_text = "Bu PDF içinden yazı çıkarılamadı. PDF taranmış/görsel olabilir."

        chunks = build_document_chunks(
            filename=safe_filename,
            text=pdf_text
        )

        DOCUMENTS[doc_id] = {
            "id": doc_id,
            "filename": safe_filename,
            "path": str(file_path),
            "text": pdf_text,
            "chunks": chunks
        }

        uploaded_files.append(safe_filename)

    if not uploaded_files:
        raise HTTPException(status_code=400, detail="Geçerli PDF dosyası bulunamadı.")

    return JSONResponse(
        {
            "message": f"{len(uploaded_files)} PDF başarıyla yüklendi ve embedding'leri oluşturuldu.",
            "documents": get_document_list()
        }
    )


@app.delete("/api/documents/{doc_id}")
async def delete_document(doc_id: str):
    if doc_id not in DOCUMENTS:
        raise HTTPException(status_code=404, detail="Dosya bulunamadı.")

    file_path = Path(DOCUMENTS[doc_id]["path"])

    if file_path.exists():
        file_path.unlink()

    del DOCUMENTS[doc_id]

    return JSONResponse(
        {
            "message": "PDF silindi.",
            "documents": get_document_list()
        }
    )


@app.post("/api/ask")
async def ask_question(question: str = Form(...)):
    question = question.strip()

    if not question:
        raise HTTPException(status_code=400, detail="Soru boş olamaz.")

    if not DOCUMENTS:
        raise HTTPException(status_code=400, detail="Önce en az bir PDF yüklemelisin.")

    documents = list(DOCUMENTS.values())

    relevant_chunks = find_relevant_chunks(
        question=question,
        documents=documents,
        top_k=TOP_K
    )

    if not relevant_chunks:
        return JSONResponse(
            {
                "answer": "Bu soruyla ilgili PDF'ler içinde uygun bir bölüm bulunamadı.",
                "relevant_chunks": [],
                "sources": []
            }
        )

    try:
        answer = ask_local_model(question, relevant_chunks)
    except Exception as e:
        answer = (
            "Local modelden cevap alınamadı. "
            "Ollama açık mı ve model yüklü mü kontrol et. "
            f"Hata: {e}"
        )

    sources = [
        {
            "filename": chunk["filename"],
            "chunk_id": chunk["chunk_id"],
            "score": chunk["score"]
        }
        for chunk in relevant_chunks
    ]

    return JSONResponse(
        {
            "answer": answer,
            "relevant_chunks": relevant_chunks,
            "sources": sources
        }
    )