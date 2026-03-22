import fitz  # PyMuPDF
from docx import Document


def extract_text_from_pdf(path):
    text = ""
    page_count = 0

    doc = fitz.open(path)
    for page in doc:
        page_count += 1
        text += page.get_text()

    return text.strip(), page_count


def extract_text_from_docx(path):
    doc = Document(path)
    text = "\n".join([para.text for para in doc.paragraphs])
    return text.strip()
