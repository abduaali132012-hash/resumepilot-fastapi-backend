
from io import BytesIO

from docx import Document
from pypdf import PdfReader


MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}


def extract_text_from_file(
    filename: str,
    file_content: bytes
) -> str:
    """
    Extract text from a PDF, DOCX, or TXT resume.
    """

    if not filename:
        raise ValueError("Filename is required.")

    extension = "." + filename.lower().split(".")[-1]

    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError(
            "Unsupported file format. "
            "Please upload PDF, DOCX, or TXT."
        )

    if not file_content:
        raise ValueError("The uploaded file is empty.")

    if len(file_content) > MAX_FILE_SIZE:
        raise ValueError("File size exceeds the 5 MB limit.")

    try:
        if extension == ".pdf":
            pdf = PdfReader(BytesIO(file_content))

            extracted_text = "\n".join(
                page.extract_text() or ""
                for page in pdf.pages
            )

        elif extension == ".docx":
            document = Document(BytesIO(file_content))

            extracted_text = "\n".join(
                paragraph.text
                for paragraph in document.paragraphs
            )

        else:
            extracted_text = file_content.decode("utf-8")

    except Exception as error:
        raise ValueError(
            f"Could not read the uploaded document: {error}"
        ) from error

    extracted_text = extracted_text.strip()

    if not extracted_text:
        raise ValueError(
            "No readable text was found in the document."
        )

    return extracted_text


def extract_resume_text(filename: str, file_bytes: bytes) -> str:
    return extract_text_from_file(filename, file_bytes)
