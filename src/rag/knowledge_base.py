import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

ROOT = Path(__file__).resolve().parent.parent.parent
load_dotenv(ROOT / ".env", override=True)

KB_DIR = ROOT / "knowledge_base"
STORE_PATH = ROOT / "kb_store.json"


def _embeddings() -> GoogleGenerativeAIEmbeddings:
    return GoogleGenerativeAIEmbeddings(model=os.environ["EMBEDDING_MODEL"])


def build_knowledge_base() -> int:
    documents = [
        Document(
            page_content=path.read_text(encoding="utf-8"),
            metadata={"source": path.name},
        )
        for path in sorted(KB_DIR.glob("*.md"))
    ]

    splitter = RecursiveCharacterTextSplitter(chunk_size=600, chunk_overlap=60)
    chunks = splitter.split_documents(documents)

    store = InMemoryVectorStore(_embeddings())
    store.add_documents(chunks)
    store.dump(str(STORE_PATH))
    _load_store.cache_clear()
    return len(chunks)


@lru_cache(maxsize=1)
def _load_store() -> InMemoryVectorStore:
    if not STORE_PATH.exists():
        build_knowledge_base()
    return InMemoryVectorStore.load(str(STORE_PATH), _embeddings())

def search_policies(query: str, k: int = 3):
    return _load_store().similarity_search(query, k=k)


def search_with_scores(query: str, k: int = 3):
    return _load_store().similarity_search_with_score(query, k=k)