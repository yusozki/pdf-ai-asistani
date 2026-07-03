import requests

from app.config import OLLAMA_BASE_URL, OLLAMA_CHAT_MODEL


OLLAMA_CHAT_URL = f"{OLLAMA_BASE_URL}/api/chat"


def build_prompt(question, relevant_chunks):
    context_parts = []

    for chunk in relevant_chunks:
        source_title = f"{chunk['filename']} - Bölüm {chunk['chunk_id']}"

        context_parts.append(
            f"""
[KAYNAK: {source_title}]
{chunk['text']}
"""
        )

    context = "\n\n---\n\n".join(context_parts)

    prompt = f"""
Sen PDF belgelerine göre cevap veren bir asistansın.

Kurallar:
- Sadece verilen PDF bölümlerine göre cevap ver.
- Cevap PDF bölümlerinde yoksa "Bu bilgi PDF içinde bulunamadı." de.
- Türkçe, kısa ve anlaşılır cevap ver.
- Uydurma bilgi ekleme.
- Cevabın sonunda "Kaynaklar" başlığı aç.
- Kaynaklarda sadece kullandığın PDF dosya adlarını ve bölüm numaralarını yaz.

PDF Bölümleri:
{context}

Kullanıcının Sorusu:
{question}
"""

    return prompt


def ask_local_model(question, relevant_chunks):
    prompt = build_prompt(question, relevant_chunks)

    response = requests.post(
        OLLAMA_CHAT_URL,
        json={
            "model": OLLAMA_CHAT_MODEL,
            "messages": [
                {
                    "role": "system",
                    "content": "Sen verilen belge parçalarına göre cevap veren Türkçe bir asistansın."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "stream": False
        },
        timeout=180
    )

    response.raise_for_status()

    data = response.json()

    return data["message"]["content"]