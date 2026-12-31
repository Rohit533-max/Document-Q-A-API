from app.services.retrival import get_data
from app.models.user import User
from google import genai
import os
from dotenv import load_dotenv
from app.database import SessionLocal
from app.models.query import Query
from app.services.document_processor import process_document

load_dotenv()

client = genai.Client(
    api_key=os.getenv("API_KEY")
)

def ask_llm(prompt: str):
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )
    return response.text


def generate_ans(query: str, user : User):

    chunks = get_data(query, user)

    # Chunks created before page tracking was added have a NULL page_number.
    # Reprocess each affected source document from its stored PDF, then retrieve
    # again so the returned sources use the newly indexed page metadata.
    documents_to_reprocess = {
        chunk.document_id for chunk in chunks if chunk.page_number is None
    }
    if documents_to_reprocess:
        for document_id in documents_to_reprocess:
            process_document(document_id)
        chunks = get_data(query, user)

    if not chunks:
        answer = "I don't Know, The provided document don't contain this information."
        sources = []

    else:

        context = ""
        sources = []
        for chunk in chunks:
            title = chunk.document.title
            content = chunk.content

            context += f"Document : {title}\n Content: {content}\n\n"

            sources.append({
                "id" : chunk.document_id,
                "title": title,
                "page": chunk.page_number,
                "text":chunk.content

            })

        prompt = f"Instructions: You are a helpful assistant.Answer the user's question using ONLY the provided context.Do not use your pretrained knowledge or external information.If the answer cannot be found in the provided context, respond with:'I don't know. The provided documents don't contain this information.'Do not make up facts or invent information. \n\n CONTEXT:{context} \n\n QUESTION:{query}"
        answer = ask_llm(prompt)

    
    db = SessionLocal()
    try:
        new_query = Query(
            user_id = user.id,
            question = query,
            answer = answer
        )
    
        db.add(new_query)
        db.commit()
        db.refresh(new_query)
    except Exception:
        db.rollback()
        raise
    
    finally:
        db.close()

    return {
            "answer" : answer,
            "sources" : sources
        }
