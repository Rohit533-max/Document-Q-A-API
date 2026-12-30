from pypdf import PdfReader
from io import BytesIO

def extract_text_from_pdf(content):

    reader = PdfReader(BytesIO(content))

    # count the pages
    #pages_count = len(reader.pages)

    # extract text
    text = []
    page_number = 0
    for page_number,page in enumerate(reader.pages):
        extracted_text = page.extract_text()
        page_number +=1

        if extracted_text:
            text.append({"text":extracted_text,
                         "page_number": page_number})

    # handling the empty texts
    if not text:
        raise ValueError("No extractable text found.")

    return {
        "text" : text,
        "page_count" : page_number
    }
