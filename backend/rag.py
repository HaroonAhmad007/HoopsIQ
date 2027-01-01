import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

load_dotenv()

INDEX_DIR = Path("backend/faiss_index")
DOCS_DIR = Path("backend/knowledge")
EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

def get_embeddings():
    return HuggingFaceEmbeddings(model_name=EMBED_MODEL)

def build_index():
    docs = []
    for p in sorted(DOCS_DIR.glob("*.txt")):
        docs.extend(TextLoader(str(p), encoding="utf-8").load())
    splitter = RecursiveCharacterTextSplitter(chunk_size=450, chunk_overlap=60)
    chunks = splitter.split_documents(docs)
    db = FAISS.from_documents(chunks, get_embeddings())
    db.save_local(str(INDEX_DIR))
    return db

def load_index():
    if not INDEX_DIR.exists():
        return build_index()
    return FAISS.load_local(str(INDEX_DIR), get_embeddings(), allow_dangerous_deserialization=True)

def ask_question(question):
    db = load_index()
    retrieved = db.similarity_search_with_score(question, k=3)
    docs = [doc for doc, _ in retrieved]
    sources = []
    for doc in docs:
        src = Path(doc.metadata.get("source", "unknown")).name
        sources.append({"source": src, "snippet": doc.page_content[:220]})
    context = "\n\n".join(f"[{i+1}] {d.page_content}" for i, d in enumerate(docs))
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if api_key:
        try:
            llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", google_api_key=api_key, temperature=0.1)
            prompt = ChatPromptTemplate.from_messages([
                ("system", "Answer using only the provided context. Cite sources like [1], [2]. If the question asks for exact dataset totals, say to use the analytics dashboard endpoint."),
                ("human", "Context:\n{context}\n\nQuestion: {question}")
            ])
            chain = prompt | llm | StrOutputParser()
            answer = chain.invoke({"context": context, "question": question})
        except Exception as e:
            answer = f"Retrieved evidence (LLM unavailable: {e}):\n" + context[:700]
    else:
        answer = "Retrieved evidence (set GEMINI_API_KEY in .env for LLM synthesis):\n" + context[:700]
    return {"question": question, "answer": answer, "sources": sources}

if __name__ == "__main__":
    db = build_index()
    print("Chunks indexed:", db.index.ntotal)
    res = ask_question("Why do NBA home teams usually have an advantage?")
    print("Answer:", res["answer"][:300])
    print("Sources:", res["sources"])
