from pathlib import Path

joins = (Path(__file__).resolve().parents[1]/"data"/"polars-docs"/"transformations_joins.md").read_text()

paragraphs = joins.split("\n\n")
print(f"Paragraphs: {len(paragraphs)}")

for i, p in enumerate(paragraphs):
    words = len(p.split())
    preview = p[:60]
    print(f"{i:3} | {words:4} words | {preview!r}")

for i, p in enumerate(paragraphs):
    fences = p.count("```")
    if fences > 2:
        print(i, repr(p[:80]))
print("finished exploration")