
from openpyxl import load_workbook
import xlrd


def extract_excel_text(file_path):

    extracted_text = ""

    # File extension check karna
    if str(file_path).lower().endswith(".xlsx"):

        workbook = load_workbook(
            file_path,
            read_only=True,
            data_only=True
        )

        for sheet in workbook.worksheets:

            extracted_text += f"\n--- Sheet: {sheet.title} ---\n"

            for row in sheet.iter_rows(values_only=True):

                row_values = [
                    str(value) if value is not None else ""
                    for value in row
                ]

                extracted_text += " | ".join(row_values) + "\n"

        workbook.close()

    elif str(file_path).lower().endswith(".xls"):

        workbook = xlrd.open_workbook(str(file_path))

        for sheet in workbook.sheets():

            extracted_text += f"\n--- Sheet: {sheet.name} ---\n"

            for row_index in range(sheet.nrows):

                row_values = [
                    str(value) if value is not None else ""
                    for value in sheet.row_values(row_index)
                ]

                extracted_text += " | ".join(row_values) + "\n"

    return extracted_text
