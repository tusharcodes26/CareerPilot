from pypdf import PdfReader
from io import BytesIO


def extract_resume_text(file_content: bytes) -> str:

    pdf = PdfReader(BytesIO(file_content))

    extracted_text = []

    for page in pdf.pages:
        text = page.extract_text()

        if text:
            extracted_text.append(text)

    return "\n".join(extracted_text)