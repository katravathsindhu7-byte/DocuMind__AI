
import fitz
import pytesseract
from PIL import Image
from io import BytesIO


# Tesseract installation path
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


def extract_text_from_pdf(uploaded_file):
    """
    Extract text from normal and scanned PDFs.
    Automatically use OCR when a page has no selectable text.
    """

    pdf_bytes = uploaded_file.read()

    document = fitz.open(
        stream=pdf_bytes,
        filetype="pdf"
    )

    pages = []
    ocr_pages = []
    failed_pages = []

    for page_number, page in enumerate(document, start=1):

        # First attempt: normal PDF text extraction
        text = page.get_text("text").strip()

        extraction_method = "Text extraction"

        # Second attempt: OCR for scanned pages
        if len(text) < 30:

            try:
                pix = page.get_pixmap(
                    matrix=fitz.Matrix(2, 2),
                    alpha=False
                )

                image = Image.open(
                    BytesIO(pix.tobytes("png"))
                )

                ocr_text = pytesseract.image_to_string(
                    image,
                    lang="eng"
                ).strip()

                if ocr_text:
                    text = ocr_text
                    extraction_method = "OCR"

                    ocr_pages.append(page_number)

                else:
                    failed_pages.append(page_number)

            except Exception as error:
                failed_pages.append(page_number)
                print(
                    f"OCR failed on page {page_number}: {error}"
                )

        if text:

            pages.append({
                "page": page_number,
                "text": text,
                "document": uploaded_file.name,
                "extraction_method": extraction_method
            })

    document.close()

    # Save extraction status for the application
    extraction_status = {
        "total_pages": len(pages) + len(failed_pages),
        "ocr_pages": ocr_pages,
        "failed_pages": failed_pages,
        "ocr_used": len(ocr_pages) > 0
    }

    return pages, extraction_status
