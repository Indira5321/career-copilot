"""
build_skill_db.py
Run this once to load skills_knowledge.json into the RAG vector database.
Usage: python rag/build_skill_db.py
"""

import json
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rag.vector_store import VectorStore


def build_skill_db():
    store = VectorStore("skills_db")
    data_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "skills_knowledge.json")

    with open(data_path) as f:
        data = json.load(f)

    docs, ids, metas = [], [], []
    for i, entry in enumerate(data):
        text = f"{entry['role']} requires: {', '.join(entry['required_skills'])}"
        docs.append(text)
        ids.append(str(i))
        metas.append({"role": entry["role"]})

    store.add_documents(docs, ids, metas)
    print(f"Skills knowledge base built! ({len(docs)} roles loaded)")
    return store


if __name__ == "__main__":
    build_skill_db()
