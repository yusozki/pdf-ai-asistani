from pypdf import PdfReader
import re


def clean_text(text):
    text = re.sub(r"\s+", " ", text)

    text = re.sub(
        r"\b([A-Za-zÇĞİÖŞÜçğıöşü])\s(?=[A-Za-zÇĞİÖŞÜçğıöşü]\b)",
        r"\1",
        text
    )

    text = re.sub(r"\s+([.,;:!?])", r"\1", text)

    return text.strip()


def pdf_to_text(pdf_path):
    reader = PdfReader(pdf_path)
    full_text = ""

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text()

        if text:
            cleaned = clean_text(text)
            full_text += f"\n--- Sayfa {page_number} ---\n"
            full_text += cleaned + "\n"

    return full_text.strip()