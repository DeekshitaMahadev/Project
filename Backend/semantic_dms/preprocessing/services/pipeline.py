import os
import re  # ✅ FIX 1: missing import

from .extractor import extract_text_from_pdf, extract_text_from_docx
from .ocr import ocr_image, ocr_pdf
from .cleaner import clean_text
from .language import detect_language

from preprocessing.ml.embedder import get_embedding
from preprocessing.ml.classifier import predict_department
from preprocessing.services.mismatch import detect_mismatch
from preprocessing.models import Document, MismatchFlag, Department

from preprocessing.nlp.translator import translate  # ✅ FIX 2: for ML → EN (classification only)

TEXT_THRESHOLD = 100


def is_meaningful_text(text: str) -> bool:
    if not text:
        return False

    stripped = re.sub(r"\s+", "", text)

    if len(stripped) < 50:
        return False

    alpha_chars = len(re.findall(r"[A-Za-z\u0D00-\u0D7F]", stripped))

    return alpha_chars / max(len(stripped), 1) > 0.3


def preprocess_document(file_path, uploaded_department, user, custom_title=None):
    ext = os.path.splitext(file_path)[1].lower()
    raw_text = ""
    page_count = 0
    ocr_used = False

    # -----------------------------
    # TEXT EXTRACTION
    # -----------------------------
    if ext == ".pdf":
        raw_text, page_count = extract_text_from_pdf(file_path)

        # 🔥 Smart OCR trigger (kept exactly)
        if not is_meaningful_text(raw_text):
            raw_text = ocr_pdf(file_path)
            ocr_used = True

    elif ext == ".docx":
        raw_text = extract_text_from_docx(file_path)

    elif ext in [".png", ".jpg", ".jpeg"]:
        raw_text = ocr_image(file_path)
        ocr_used = True

    else:
        raise ValueError("Unsupported file format")

    # -----------------------------
    # SAFETY CHECK (HTML ERROR PAGE)
    # -----------------------------
    lowered = raw_text.strip().lower()
    if lowered.startswith("<!doctype html") or "<html" in lowered:
        raise ValueError("Invalid document content (HTML detected)")

    # -----------------------------
    # CLEANING & LANGUAGE
    # -----------------------------
    cleaned = clean_text(raw_text)
    language = detect_language(cleaned)

    # -----------------------------
    # SEMANTIC CLASSIFICATION (FIXED)
    # -----------------------------
    # ⚠️ Translate ONLY for classification if Malayalam
    classification_text = cleaned

    if language == "ml":
        classification_text = translate(cleaned, source_lang="ml")

    embedding = get_embedding(classification_text)
    classification = predict_department(embedding)

    predicted_department_name = classification.get("predicted_department")
    confidence = classification.get("confidence")

    predicted_department, _ = Department.objects.get_or_create(
        name=predicted_department_name
    )

    # -----------------------------
    # STORE DOCUMENT (PERSISTED)
    # -----------------------------
    # Use custom title if provided, otherwise use filename
    document_name = custom_title.strip() if custom_title else os.path.basename(file_path)
    
    document = Document.objects.create(
        user=user,
        name=document_name,
        raw_text=raw_text,
        clean_text=cleaned,
        language=language,
        classified_department=predicted_department,
        classification_confidence=confidence,
    )

    # -----------------------------
    # MISMATCH DETECTION
    # -----------------------------
    is_mismatch = detect_mismatch(
        uploaded_department=uploaded_department.name,
        predicted_department=predicted_department.name,
        confidence=confidence
    )

    if is_mismatch:
        MismatchFlag.objects.create(
            document=document,
            uploaded_department=uploaded_department,
            predicted_department=predicted_department,
            confidence=confidence
        )

    # -----------------------------
    # RESPONSE
    # -----------------------------
    return {
        "document_id": document.id,
        "language": language,
        "classified_department": predicted_department.name,
        "classification_confidence": confidence,
        "mismatch_flagged": is_mismatch,
        "ocr_used": ocr_used,
        "page_count": page_count,
    }
