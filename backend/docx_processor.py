
from docx import Document


def extract_docx_text(file_path):

    document = Document(file_path)

    extracted_text = ""

    # Word document ke paragraphs se text lena
    for paragraph in document.paragraphs:

        if paragraph.text.strip():
            extracted_text += paragraph.text + "\n"

    # Document ke tables se bhi text lena
    for table in document.tables:

        for row in table.rows:

            row_text = []

            for cell in row.cells:
                row_text.append(cell.text)

            extracted_text += " | ".join(row_text) + "\n"

    return extracted_text
