from pathlib import Path

import httpx
from bs4 import BeautifulSoup
from markdownify import markdownify

BASE_URL = "https://docs.pola.rs/user-guide/"
PAGES = [
    "getting-started",
    "concepts/data-types-and-structures",
    "concepts/expressions-and-contexts",
    "concepts/lazy-api",
    "expressions/aggregation",
    "expressions/missing-data",
    "expressions/window-functions",
    "transformations/joins",
    "migration/pandas",
    "io/csv",
]
OUT_DIR = Path("data/polars-docs")


def fetch_page(path: str) -> str:
    url = BASE_URL + path + "/"
    response = httpx.get(url, follow_redirects=True)
    response.raise_for_status()
    return response.text


def html_to_markdown(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    article = soup.select_one("article.md-content__inner")

    for tab_set in article.select("div.tabbed-set"):
        for rust_block in tab_set.select("div.tabbed-block")[1:]:
            rust_block.decompose()
        for labels in tab_set.select("div.tabbed-labels"):
            labels.decompose()

    for junk in article.select("a.headerlink, a.md-content__button"):
        junk.decompose()

    return markdownify(str(article), heading_style="ATX")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for path in PAGES:
        markdown = html_to_markdown(fetch_page(path))
        filename = path.replace("/", "_") + ".md"
        (OUT_DIR / filename).write_text(markdown, encoding="utf-8")
        print(f"saved {filename}: {len(markdown.split())} words")


if __name__ == "__main__":
    main()