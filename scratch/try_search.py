from src.rag.knowledge_base import search_policies

questions = [
    "How do I reset my password?",
    "What are your opening hours?",
    "How long does delivery take?",
    "my app keeps crashing",
    "I was charged twice",
]

for q in questions:
    print(q)
    for doc in search_policies(q, k=2):
        print("   ", doc.metadata["source"], "|", doc.page_content[:70].replace("\n", " "))
    print()