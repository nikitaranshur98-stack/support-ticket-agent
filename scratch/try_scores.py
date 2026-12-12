from src.rag.knowledge_base import search_with_scores

in_scope = [
    "How do I reset my password?",
    "What are your opening hours?",
    "How long does delivery take?",
    "my app keeps crashing",
    "I can't log in to my account",
]

out_of_scope = [
    "Can you recommend a good pizza place?",
    "What is the capital of France?",
    "Tell me a joke",
]

for label, questions in [("IN SCOPE", in_scope), ("OUT OF SCOPE", out_of_scope)]:
    print(label)
    for q in questions:
        doc, score = search_with_scores(q, k=1)[0]
        print(f"   {score:.3f} | {doc.metadata['source']:<24} | {q}")
    print()