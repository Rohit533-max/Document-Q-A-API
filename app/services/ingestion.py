from pypdf import PdfReader
from io import BytesIO

def extract_text_from_pdf(content):

    reader = PdfReader(BytesIO(content))

    # count the pages
    #pages_count = len(reader.pages)

    # extract text
    text = []
    for page in reader.pages:
        extracted_text = page.extract_text()

        if extracted_text:
            text.append(extracted_text)

    # handling the empty texts
    if not text:
        raise ValueError("No extractable text found.")

    return "\n".join(text)

    # return{
    #     'pages': pages_count,
    #     'content':text
    # }
