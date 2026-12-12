from src.rag.knowledge_base import build_knowledge_base

count = build_knowledge_base()
print(f"Knowledge base built with {count} chunks")