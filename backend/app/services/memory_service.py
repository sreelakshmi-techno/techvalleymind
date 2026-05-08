import os

from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

MEMORY_DB_PATH = "memory_index"

embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

memory_store = None


def load_memory_store():
    global memory_store

    if os.path.exists(MEMORY_DB_PATH):

        memory_store = FAISS.load_local(
            MEMORY_DB_PATH,
            embedding_model,
            allow_dangerous_deserialization=True
        )

    else:

        memory_store = FAISS.from_documents(
            [Document(page_content="initial memory")],
            embedding_model
        )

        memory_store.save_local(MEMORY_DB_PATH)


def save_memory(session_id, user_msg, ai_reply):

    global memory_store

    if memory_store is None:
        load_memory_store()

    # =====================================================
    # FILTER OUT SPAM/GREETINGS (INTELLIGENT MEMORY)
    # =====================================================
    ignore_phrases = [
        "hi", "hello", "hey", "hai", "hii",
        "thanks", "thank you", "ok", "okay", "sure",
        "yes", "no", "bye", "goodbye", "good bye",
        "how are you", "how r u", "what's up",
        "nice to meet you", "welcome"
    ]

    msg_lower = user_msg.lower().strip()

    # Skip if it's a pure greeting or too short
    if msg_lower in ignore_phrases or len(user_msg.strip()) < 3:
        return

    # Skip if user message is only acknowledgment
    if msg_lower in ["thanks", "thank you", "ok", "okay", "sure", "got it", "understood"]:
        return

    text = f"""
Session: {session_id}

User: {user_msg}

Assistant: {ai_reply}
"""

    doc = Document(
        page_content=text,
        metadata={
            "session_id": session_id
        }
    )

    memory_store.add_documents([doc])

    memory_store.save_local(MEMORY_DB_PATH)


def retrieve_memory(query, k=3):

    global memory_store

    if memory_store is None:
        load_memory_store()

    docs = memory_store.similarity_search(
        query,
        k=k
    )

    results = []

    for doc in docs:
        results.append(doc.page_content)

    return "\n\n".join(results)