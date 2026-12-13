from pypdf import PdfReader
import os
from langchain_text_splitters import RecursiveCharacterTextSplitter
from io import BytesIO

def extract_text_from_pdf(content):

    reader = PdfReader(content)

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
path = os.path.abspath('pdfTest.pdf')

content = extract_text_from_pdf(path)

splitter = RecursiveCharacterTextSplitter(chunk_size = 100, chunk_overlap = 40)

sol = splitter.split_text(content)

print(content)