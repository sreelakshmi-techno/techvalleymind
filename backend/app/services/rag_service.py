# app/services/rag_service.py

import os
import re

from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

DOCS_PATH = "company_docs"
DB_PATH = "faiss_index"
EXTERNAL_KNOWLEDGE_FILE = os.path.join(DOCS_PATH, "external_knowledge.txt")

vector_store = None
embeddings_model = None


# ==========================================
# HELPERS
# ==========================================
def clean_query(text):
    text = text.lower().strip()
    text = re.sub(r"\s+", " ", text)
    return text


def load_external_knowledge():
    try:
        if not os.path.exists(DOCS_PATH):
            return ""

        if not os.path.exists(EXTERNAL_KNOWLEDGE_FILE):
            return ""

        with open(EXTERNAL_KNOWLEDGE_FILE, "r", encoding="utf-8") as f:
            return f.read().strip()

    except Exception as e:
        print("⚠ External knowledge load error:", e)
        return ""


def add_external_knowledge(user_message, assistant_reply):
    try:
        if not os.path.exists(DOCS_PATH):
            os.makedirs(DOCS_PATH, exist_ok=True)

        with open(EXTERNAL_KNOWLEDGE_FILE, "a", encoding="utf-8") as f:
            f.write("---\n")
            f.write(f"USER: {user_message.strip()}\n")
            f.write(f"ASSISTANT: {assistant_reply.strip()}\n")

    except Exception as e:
        print("⚠ External knowledge write error:", e)


# ==========================================
# EMBEDDINGS
# ==========================================
def get_embeddings():
    global embeddings_model

    if embeddings_model is None:
        embeddings_model = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )

    return embeddings_model


# ==========================================
# LOAD DOCUMENTS
# ==========================================
def load_documents():

    documents = []

    if not os.path.exists(DOCS_PATH):
        print("❌ company_docs folder missing")
        return documents

    for file in os.listdir(DOCS_PATH):

        if file.lower().endswith(".pdf"):

            try:
                path = os.path.join(DOCS_PATH, file)

                loader = PyPDFLoader(path)
                docs = loader.load()

                documents.extend(docs)

                print(f"✅ Loaded: {file}")

            except Exception as e:
                print(f"⚠ Error: {file} -> {e}")

        if file.lower().endswith(".txt"):

            try:
                path = os.path.join(DOCS_PATH, file)

                with open(path, "r", encoding="utf-8") as f:
                    text = f.read().strip()

                if text:
                    documents.append(
                        Document(
                            page_content=text,
                            metadata={"source": file}
                        )
                    )

                print(f"✅ Loaded: {file}")

            except Exception as e:
                print(f"⚠ Error: {file} -> {e}")

    return documents


def docs_are_newer_than_index():
    if not os.path.exists(DB_PATH):
        return True

    index_files = [
        os.path.join(DB_PATH, file)
        for file in os.listdir(DB_PATH)
    ]

    index_mtime = min(os.path.getmtime(file) for file in index_files)

    for file in os.listdir(DOCS_PATH):
        path = os.path.join(DOCS_PATH, file)

        if os.path.isfile(path) and file.lower().endswith((".pdf", ".txt")):
            if os.path.getmtime(path) > index_mtime:
                return True

    return False


# ==========================================
# CREATE VECTOR STORE
# ==========================================
def create_vector_store():
    global vector_store

    docs = load_documents()

    if not docs:
        return

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150,
        separators=["\n\n", "\n", ".", " ", ""]
    )

    split_docs = splitter.split_documents(docs)

    embeddings = get_embeddings()

    vector_store = FAISS.from_documents(
        split_docs,
        embeddings
    )

    vector_store.save_local(DB_PATH)

    print("✅ Vector DB created")


# ==========================================
# LOAD VECTOR STORE
# ==========================================
def load_vector_store():
    global vector_store

    try:
        embeddings = get_embeddings()

        if os.path.exists(DB_PATH) and not docs_are_newer_than_index():

            vector_store = FAISS.load_local(
                DB_PATH,
                embeddings,
                allow_dangerous_deserialization=True
            )

            print("✅ Vector DB loaded")

        else:
            create_vector_store()

    except Exception as e:
        print("❌ Load Error:", e)


# ==========================================
# GET CONTEXT
# ==========================================
def get_context(query):

    global vector_store

    try:
        if vector_store is None:
            load_vector_store()

        if vector_store is None:
            return ""

        query = clean_query(query)

        docs = vector_store.max_marginal_relevance_search(
            query,
            k=4,
            fetch_k=8
        )

        seen = set()
        chunks = []

        for doc in docs:

            txt = doc.page_content.strip()

            if txt not in seen:
                seen.add(txt)
                chunks.append(txt)

        context = "\n\n".join(chunks)

        external = load_external_knowledge()
        if external:
            external = external.strip()
            if external:
                if context:
                    context = f"{context}\n\nEXTERNAL KNOWLEDGE:\n{external}"
                else:
                    context = external

        return context[:2500]

    except Exception as e:
        print("❌ Context Error:", e)
        return ""
