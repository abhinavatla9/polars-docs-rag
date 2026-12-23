from pathlib import Path
from sentence_transformers import SentenceTransformer
import numpy as np
import json

max_words = 120
model = SentenceTransformer("all-MiniLM-L6-v2")

def chunk_page(text, source):

    cleaned_up_paras = []
    basket = []
    chunk = []
    basket_words = 0

    paragraphs = text.split("\n\n")
    for paragraph in paragraphs:
        words = len(paragraph.split())
        if words <= max_words:
            cleaned_up_paras.append(paragraph)
        else:
            cleaned_up_paras.extend(split_big_paragraph(paragraph))

    for c_para in cleaned_up_paras:
        words_c_para = len(c_para.split())
        if (basket_words + words_c_para) < max_words:
            basket.append(c_para)
            basket_words += words_c_para
        else:
            chunk.append({"source": source, "text": "\n\n".join(basket)})
            basket_words = 0
            basket_words += words_c_para
            basket = [c_para]
    chunk.append({"source": source, "text": "\n\n".join(basket)})

    for c in chunk:
        if (len(c["text"].split())) > max_words:
            print(f"{source} has a chunk exceeding {max_words} words: {c["text"]!r:.80}, word count {len(c["text"].split())}")
    return chunk

def split_big_paragraph(text):
    lines = text.split("\n")
    basket = []
    chunk = []
    word_count = 0
    for line in lines:
        words_in_line = len(line.split())
        if (word_count + words_in_line) < max_words:
            basket.append(line)
            word_count += words_in_line
        else:
            chunk.append("\n".join(basket))
            word_count = 0
            word_count += words_in_line
            basket = [line]
    chunk.append("\n".join(basket))
    return chunk

#main
data_page_path = Path(__file__).resolve().parents[2]/"data"/"polars-docs"
index_path = Path(__file__).resolve().parents[2]/"index"
index_path.mkdir(exist_ok=True)
final_chunk = []
final_chunk_text_only = []

files = [f.name for f in data_page_path.iterdir() if f.name != "SOURCE.md"]
for file in files:
    paragraphs = (data_page_path/file).read_text()
    final_chunk.extend(chunk_page(paragraphs, file))

for f_c in final_chunk:
    final_chunk_text_only.append(f_c["text"])

#embedding using all-MiniLM-L6-v2 model
embed = model.encode(final_chunk_text_only)

#saving to index/
np.save(index_path/"vectors.npy", embed)
with (index_path/"chunks.json").open("w", encoding="utf-8") as f:
    json.dump(final_chunk, f, indent=2)
