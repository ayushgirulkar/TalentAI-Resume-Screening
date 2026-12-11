
from io import BytesIO

from pypdf import PdfReader
from docx import Document


# =====================================
# READ PDF
# =====================================

def read_pdf(file_content: bytes):

    reader = PdfReader(BytesIO(file_content))

    text = ""

    for page in reader.pages:

        page_text = page.extract_text()

        if page_text:
            text += page_text + "\n"

    return text


# =====================================
# READ DOCX
# =====================================

def read_docx(file_content: bytes):

    document = Document(BytesIO(file_content))

    text = ""

    # Read paragraphs
    for para in document.paragraphs:

        if para.text.strip():
            text += para.text + "\n"

    # Read tables
    for table in document.tables:

        for row in table.rows:

            for cell in row.cells:

                if cell.text.strip():
                    text += cell.text + "\n"

    return text


# =====================================
# READ RESUME BASED ON EXTENSION
# =====================================

def read_resume(filename: str, file_content: bytes):

    extension = filename.lower().split(".")[-1]

    if extension == "pdf":

        return read_pdf(file_content)

    elif extension == "docx":

        return read_docx(file_content)

    else:

        raise ValueError("Only PDF and DOCX files are supported.")
