from pypdf import PdfReader
import os
from langchain_text_splitters import RecursiveCharacterTextSplitter

def extract_text_from_pdf(pdf_path):

    reader = PdfReader(pdf_path)

    # count the pages
    pages_count = len(reader.pages)

    # extract text
    text = []
    for page in reader.pages:
        extracted_text = page.extract_text()

        if extracted_text:
            text.append(extracted_text)

    # handling the empty texts
    if not text:
        raise ValueError("No extractable text found.")

    return "".join(text)

    # return{
    #     'pages': pages_count,
    #     'content':text
    # }
path = os.path.abspath('pdfTest.pdf')

content = extract_text_from_pdf(path)

splitter = RecursiveCharacterTextSplitter(chunk_size = 50, chunk_overlap = 10)

sol = splitter.split_text(content)

print(sol)