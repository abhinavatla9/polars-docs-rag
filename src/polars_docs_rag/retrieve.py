from pathlib import Path
from sentence_transformers import SentenceTransformer
import numpy as np
import json

index_path = Path(__file__).resolve().parents[2]/"index"
index_files = ["chunks.json", "vectors.npy"]
model = SentenceTransformer("all-MiniLM-L6-v2")

for file in index_files:
    if file.endswith(".json"):
        raw = (index_path/file).read_text()
        chunks = json.loads(raw)
    else:
        vector = np.load(index_path/f"{file}")

question = "How do i join two Dataframes?"

question_enc = model.encode(question)

similarity = vector @ question_enc

print(len(similarity))
print(np.argmax(similarity))

print(chunks[161])