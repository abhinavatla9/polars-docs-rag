# polars-docs-rag

A small question-answering tool over the [Polars](https://pola.rs) documentation, built from scratch to learn how **Retrieval-Augmented Generation (RAG)** works. No frameworks: every step is hand-written so it can be understood and measured.

**Example**

> **Q:** How do I join two data frames?
>
> **A:** Call the `join` method on one dataframe, passing the other dataframe, the key column(s) with `on`, and the join type via `how` (e.g. `how='left'`) [source: getting-started.md]. Polars also supports `join_asof` for nearest-key matches and `how='cross'` for a Cartesian product [source: transformations_joins.md].

## What is Polars?
Polars is a Python library for working with tables of data (**DataFrames**): rows and columns, like a spreadsheet you control with code. It's written in Rust, is often much faster than pandas, and is widely used in data and AI teams.

```python
df.group_by("city").agg(pl.col("sales").sum())   # total sales per city
```

## How it works
```
question → embed → top 3 chunks (score ≥ 0.4) → LLM answers only from them → answer + citations
```
1. **Fetch:** download 10 Polars user-guide pages and convert them to Markdown (Python code tabs only).
2. **Chunk:** split pages at paragraphs into chunks of at most 120 words (185 chunks). The embedding model reads at most 256 tokens, and these docs average about 1.9 tokens per word.
3. **Embed:** turn each chunk into a 384-number vector with `all-MiniLM-L6-v2`.
4. **Retrieve:** embed the question, score every chunk by cosine similarity, and keep the top 3 that score at least 0.4. If none pass, stop with "no results", without calling the LLM.
5. **Generate:** the LLM answers **only** from the retrieved chunks, cites a source after each claim, and refuses when the answer isn't in the context.
6. **Evaluate:** (Session 4) measure retrieval and answer quality on a labeled question set.

## Project layout
```
scripts/fetch_docs.py             download the docs
src/polars_docs_rag/chunk_embed.py  chunk + embed → index/
src/polars_docs_rag/retrieve.py     top-k search with a score threshold
src/polars_docs_rag/ask.py          retrieve → prompt → answer with citations
experiments/                      step-by-step learning scripts
data/polars-docs/                 the fetched pages (Markdown)
```

## Setup
```bash
git clone <this repo> && cd polars-docs-rag
uv sync
cp .env.example .env        # then add your free Groq API key from console.groq.com
uv run python scripts/fetch_docs.py
uv run python src/polars_docs_rag/chunk_embed.py
uv run python src/polars_docs_rag/ask.py
```

## Roadmap: v1, RAG foundations
- [x] Session 1: Fetch, chunk, embed
- [x] Session 2: Retrieve (cosine similarity, top-k, threshold)
- [x] Session 3: Generate with citations and refusals
- [ ] Session 4: Evaluate + one measured improvement

## Stack (free)
- Python 3.12, `uv`
- Ingestion: `httpx`, `beautifulsoup4`, `markdownify`
- Embeddings: `sentence-transformers` (`all-MiniLM-L6-v2`), runs locally
- Search: NumPy (hand-written cosine similarity)
- LLM: `openai/gpt-oss-20b` on the Groq free tier, `temperature=0`

## Known limitations
- **Vocabulary mismatch:** "How do I *clean* missing data?" misses the right chunk, while "How do I *fill* missing values?" finds it.
- **Multi-part questions:** "What is group_to_rows and collect()?" retrieves only group_to_rows chunks.
- **Typos:** "dataframnes" drops the top score from 0.571 to 0.394, below the threshold.
- **Split code blocks:** 18 of 185 chunks cut a code block in half.

## Results
_Filled in during Session 4._

| Setup | Right page in top 3 | Answers correct |
|---|---|---|
| Baseline (≤120-word chunks) | – | – |
| Changed chunk size | – | – |

## Data
Documentation content © the Polars authors, used under the MIT License. See `data/polars-docs/SOURCE.md`.