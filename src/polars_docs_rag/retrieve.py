from pathlib import Path
from sentence_transformers import SentenceTransformer
import numpy as np
import json
from tabulate import tabulate

index_path = Path(__file__).resolve().parents[2]/"index"
index_files = ["chunks.json", "vectors.npy"]
model = SentenceTransformer("all-MiniLM-L6-v2")
min_score = 0.4

for file in index_files:
    if file.endswith(".json"):
        raw = (index_path/file).read_text()
        chunks = json.loads(raw)
    else:
        vector = np.load(index_path/f"{file}")

def retrieve(question, k=3):
    enc_q = model.encode(question)
    similarity = vector @ enc_q
    similarity_sort = np.argsort(similarity)
    top_n = similarity_sort[::-1][:k]
    context_from_docs = []
    for n in top_n:
        if similarity[n] > min_score:
            print(similarity[n])
            context_from_docs.append(chunks[n])
        else:
            print(similarity[n])
            context_from_docs.append("No data found for this question in docs")
    print(context_from_docs)
    return context_from_docs

if __name__ == "__main__":
    retrieve("How to join two dataframes?")