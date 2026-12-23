# polars-docs-rag

A retrieval-augmented question-answering CLI over the [Polars](https://pola.rs) user guide, built **without RAG frameworks** so that every stage (ingestion, chunking, embedding, retrieval, generation, evaluation) is explicit, inspectable and measured.

> **Q:** How do I join two data frames?
>
> **A:** Call the `join` method on one dataframe, passing the other dataframe, the key column(s) with `on`, and the join type via `how` (e.g. `how='left'`) [source: getting-started.md]. Polars also supports `join_asof` for nearest-key matches and `how='cross'` for a Cartesian product [source: transformations_joins.md].

**v1.0 results:** 78% hit@3 on a 20-question labeled eval set, 100% refusal on unanswerable questions. See [Results](#results).

---

## Architecture

```
                    ┌──────────────── offline (build index) ────────────────┐
 docs.pola.rs ──►  fetch_docs.py ──► data/polars-docs/*.md ──► chunk_embed.py ──► index/chunks.json
                                                                              └─► index/vectors.npy  (185 × 384)

                    ┌──────────────── online (per question) ────────────────┐
 question ──► embed (MiniLM) ──► cosine vs. all chunks ──► top 3, score > 0.35 ──┬─► [] ──► "no results" (LLM not called)
                                                                                 └─► context ──► Groq LLM ──► answer + citations
```

| Stage | File | What it does |
|---|---|---|
| Ingest | `scripts/fetch_docs.py` | Downloads 10 user-guide pages with `httpx`, keeps `article.md-content__inner`, keeps only the first (Python) tab of each code-tab set, converts the HTML to Markdown with `markdownify`. |
| Chunk + embed | `src/polars_docs_rag/chunk_embed.py` | Packs paragraphs into chunks of ≤120 words, embeds them with `all-MiniLM-L6-v2`, writes `index/`. |
| Retrieve | `src/polars_docs_rag/retrieve.py` | `retrieve(question, min_score=0.35, k=3)` returns up to `k` chunks `{source, text}`, or `[]`. |
| Generate | `src/polars_docs_rag/ask.py` | `ask(question)` returns a grounded answer with per-claim citations, or a refusal. |
| Evaluate | `src/polars_docs_rag/eval_retrieval.py` | `run_eval(questions, min_score)` scores retrieval; runs a threshold sweep. |

## Design decisions

**Chunking: paragraph packing, ≤120 words**
- Pages are split at `\n\n` (paragraphs), then packed greedily into chunks with a running word count. Paragraphs over 120 words (e.g. the join-types table) are first split at `\n`.
- **Why 120:** MiniLM reads at most **256 tokens** and silently truncates the rest. On these docs we measured **≈1.9 tokens per word** (WordPiece, joins page: 3,146 words → 6,024 tokens), so 120 words ≈ 230 tokens, which fits. 200 words would be ≈380 tokens.
- **Validated by experiment:** 120 beat 80 and 200 on hit@3 (see Results).
- Output: 185 chunks, 17,436 words (none lost), largest chunk 119 words.

**Embeddings: `all-MiniLM-L6-v2`**
- 384-dim, about 22M parameters, runs locally on CPU, free.
- Outputs are L2-normalized, so **dot product = cosine similarity**, and retrieval is a single `vectors @ q_vec`.

**Retrieval: exact search with NumPy, plus a threshold**
- 185 vectors don't need a vector database. Brute force is exact and takes well under a millisecond.
- `argsort` descending, take the top `k`, drop anything at or below `min_score`.
- **The threshold is a guardrail:** if no chunk passes, the LLM is **never called**. This saves quota and leaves no room for hallucination.
- `min_score = 0.35` was chosen by a sweep (see Results).

**Generation: Groq, `openai/gpt-oss-20b`, `temperature=0`**
- The context is built as labeled blocks, `[source: <file>]\n<text>`, separated by blank lines. Raw Python reprs would waste tokens and hurt citation accuracy.
- The system prompt enforces:
  1. **Grounding:** answer only from the context.
  2. **Per-claim citations** in a fixed format, `[source: <file>]`, so they can be checked by machine.
  3. **Refusal** when the context doesn't contain the answer.
  4. **False premises:** say so, instead of agreeing.
- `temperature=0` for repeatable, grounded answers.

**Evaluation data: JSONL**
- One labeled record per line, so adding a question is one line, errors stay on their own line, and diffs are clean.
- `expected_source` is always a **list** (or `null` for unanswerable questions), because several pages can correctly answer one question.

## Project layout
```
scripts/fetch_docs.py                  ingest docs → data/polars-docs/
src/polars_docs_rag/chunk_embed.py     chunk + embed → index/
src/polars_docs_rag/retrieve.py        retrieve(question, min_score=0.35, k=3) → list[dict]
src/polars_docs_rag/ask.py             ask(question) → str
src/polars_docs_rag/eval_retrieval.py  run_eval(questions, min_score) → list[dict]; threshold sweep
eval/questions.jsonl                   20 labeled eval questions
data/polars-docs/                      fetched pages (Markdown) + SOURCE.md
experiments/                           step-by-step learning scripts
index/                                 generated, gitignored
```

## Setup
Requires [uv](https://docs.astral.sh/uv/) and a free [Groq API key](https://console.groq.com).
```bash
git clone https://github.com/abhinavatla9/polars-docs-rag && cd polars-docs-rag
uv sync
cp .env.example .env                                  # add GROQ_API_KEY
uv run python scripts/fetch_docs.py                   # fetch docs
uv run python src/polars_docs_rag/chunk_embed.py      # build index/
uv run python src/polars_docs_rag/ask.py              # run the example questions
uv run python src/polars_docs_rag/eval_retrieval.py   # eval + threshold sweep
```
`.env` is gitignored. Never commit API keys.

## Results
**Eval set:** 20 questions in `eval/questions.jsonl`: 13 answerable, 3 with typos, 2 false-premise, 2 unanswerable.
- **hit@3:** at least one expected page is among the top 3 retrieved chunks (18 questions with a source).
- **Refusal rate:** nothing is retrieved for unanswerable questions (2 questions).

### Chunk size (min_score 0.35)
| Max words per chunk | Chunks | hit@3 | Refusal rate |
|---|---|---|---|
| 80 | 285 | 67% | 100% |
| **120 (chosen)** | **185** | **78%** | **100%** |
| 200 | 106 | 67% | 100% |

### Threshold (120-word chunks)
| min_score | hit@3 | Refusal rate |
|---|---|---|
| 0.30 | 78% | 100% |
| **0.35 (chosen)** | **78%** | **100%** |
| 0.40 (previous default) | 72% | 100% |
| 0.45 | 39% | 100% |
| 0.50 | 39% | 100% |

**Findings**
- 120 words beats 80 (less context per chunk) and 200 (past the 256-token limit, so chunk ends are never embedded). It also wins at each size's own best threshold (78% vs 72% vs 72%).
- **Similarity scores depend on chunk size:** at 0.50, hit@3 is 44% for 80 words and 28% for 200. The threshold must be re-tuned whenever chunking changes.
- 0.35 matches 0.30 on hit@3 while staying further above off-topic scores (≈0.27 max in manual tests).
- The 3 typo questions fail at **every** threshold, so they need a different fix, not a lower threshold.

**Caveats:** this is a small eval set; the threshold was tuned on the same questions it is scored on (no held-out split); and with only 2 unanswerable questions, the refusal rate is weak evidence.

## Known limitations
- **Typos:** "Dataframnes" drops the top score from 0.571 to 0.394. Dense embeddings alone aren't typo-robust.
- **Vocabulary mismatch:** "*clean* missing data" misses the `fill_null` chunks, while "*fill* missing values" finds them.
- **Multi-part questions:** "What is group_to_rows and collect()?" fills all 3 slots with one topic.
- **Chunking artifacts:** 18 of 185 chunks split a code block, and some chunks are output-table noise.
- **`finish_reason` isn't checked:** a cut-off answer looks complete.
- **Citations aren't verified:** the model once cited a file it wasn't given (fixed with a prompt change, but not enforced in code).
- **The index loads at import time,** so comparing indexes means rebuilding `index/`.

## Roadmap
**v1.0, RAG foundations** ✅
- [x] Session 1: Ingest, chunk, embed
- [x] Session 2: Retrieve (cosine similarity, top-k, threshold)
- [x] Session 3: Generate with citations and refusals
- [x] Session 4: Retrieval eval, threshold sweep, chunk-size experiment

**Next**
- [ ] Hybrid retrieval (BM25 + embeddings) for typos and vocabulary mismatch
- [ ] Query decomposition for multi-part questions
- [ ] Answer-level eval: refusal correctness and citation verification in code
- [ ] A held-out eval split and more unanswerable questions

## Stack
Python 3.12 · uv · httpx · BeautifulSoup · markdownify · sentence-transformers · NumPy · python-dotenv · Groq SDK · tabulate

## Data
Documentation content © the Polars authors, MIT License. See `data/polars-docs/SOURCE.md`.