main is protected, so in the UI: open README.md → ✏️ Edit → paste → Commit changes → "Create a new branch and start a pull request" → merge the PR.

# polars-docs-rag

A small question-answering tool over the [Polars](https://pola.rs) documentation, built from scratch to learn how **Retrieval-Augmented Generation (RAG)** works. No frameworks: every step is hand-written so it can be understood and measured.

```
$ uv run python ask.py "How do I remove rows with missing values?"

Use df.drop_nulls() to remove rows that contain null values.
Source: data/polars-docs/missing-data.md
```

## What is Polars?
Polars is a Python library for working with tables of data (**DataFrames**): rows and columns, like a spreadsheet you control with code. It's written in Rust, is often much faster than pandas, and is widely used in data and AI teams.

```python
df.group_by("city").agg(pl.col("sales").sum())   # total sales per city
```

## How it works
```
question → embed → find top 3 chunks → LLM answers only from them → answer + source
```
1. **Chunk:** split ~10 Polars doc pages into small passages.
2. **Embed:** turn each passage into a vector (a list of numbers that captures meaning).
3. **Retrieve:** embed the question and find the closest passages (cosine similarity).
4. **Generate:** an LLM answers using *only* those passages, cites the source, and says "I don't know" otherwise.
5. **Evaluate:** measure how often the right passage is found and whether answers are correct.

## Roadmap: v1, RAG foundations
- [ ] Session 1: Embed + chunk
- [ ] Session 2: Retrieve
- [ ] Session 3: Generate with citations
- [ ] Session 4: Evaluate + one measured improvement

## Stack (free)
- Python 3.12, `uv`
- Embeddings: `sentence-transformers` (`all-MiniLM-L6-v2`), runs locally
- Search: NumPy (hand-written cosine similarity)
- LLM: a free model (Ollama locally, or a free API tier)

## Results
_Filled in during Session 4._

| Setup | Right page in top 3 | Answers correct |
|---|---|---|
| Baseline (≈200-word chunks) | – | – |
| Changed chunk size | – | – |

## Learning journal
My notes, predictions and mistakes from each session are in [`journal/`](journal/).

---
