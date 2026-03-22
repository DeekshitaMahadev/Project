import pytesseract
from PIL import Image
import fitz  # PyMuPDF
import os
import tempfile


# =========================
# OCR FOR IMAGES
# =========================

def ocr_image(path):
    """
    OCR for standalone image files.
    Uses preprocessing to improve Malayalam OCR quality.
    """
    image = Image.open(path).convert("L")  # grayscale

    # Basic thresholding to reduce noise
    image = image.point(lambda x: 0 if x < 140 else 255, "1")

    return pytesseract.image_to_string(
        image,
        lang="mal",
        config="--oem 3 --psm 6"
    ).strip()


# =========================
# OCR FOR PDFs
# =========================

def ocr_pdf(path):
    """
    OCR for image-based PDFs.
    Uses high DPI rendering + preprocessing for better accuracy.
    """
    text = ""
    doc = fitz.open(path)

    with tempfile.TemporaryDirectory() as temp_dir:
        for i, page in enumerate(doc):
            # 🔥 Render page at higher DPI (CRITICAL)
            pix = page.get_pixmap(dpi=300)

            img_path = os.path.join(temp_dir, f"page_{i}.png")
            pix.save(img_path)

            # Open image and preprocess
            image = Image.open(img_path).convert("L")  # grayscale

            # Noise reduction / binarization
            image = image.point(lambda x: 0 if x < 140 else 255, "1")

            page_text = pytesseract.image_to_string(
                image,
                lang="mal",
                config="--oem 3 --psm 6"
            )

            text += page_text + "\n"

    return text.strip()
