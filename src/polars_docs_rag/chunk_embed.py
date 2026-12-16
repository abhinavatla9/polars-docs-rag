from pathlib import Path

max_words = 120

def chunk_page(text, source):

    cleaned_up_paras = []
    basket = []
    chunk = []
    basket_words = 0

    paragraphs = text.split("\n\n")
    for paragraph in paragraphs:
        words = len(paragraph.split())
        if words <= 120:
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

    # for c in chunk:
    #     if (len(c["text"].split())) > 120:
    #         print(f"{source} has a chunk exceeding 120 words: {c["text"]!r:.80}, word count {len(c["text"].split())}")

    print(sum(len(chunk)))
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


data_page_path = Path(__file__).resolve().parents[2]/"data"/"polars-docs"

files = [f.name for f in data_page_path.iterdir() if f.name != "SOURCE.md"]

for file in files:
    paragraphs = (data_page_path/file).read_text()
    chunk_page(paragraphs, file)


