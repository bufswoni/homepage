# PUBLICATIONS에는 공저자 정보가 없어 모든 항목의 author를 Eum, Seongwon으로 기록한다.

import ast
from collections import Counter
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT.parent / "orcid_import.bib"
PUBLICATIONS = re.compile(r"^\s*const PUBLICATIONS\s*=\s*(\[.*?^\s*\])\s*;", re.M | re.S)
# Match strings before bare keys so colons and quote escapes in titles stay intact.
STRINGS_OR_KEYS = re.compile(
    r"""'(?:\\.|[^'\\])*'|"(?:\\.|[^"\\])*"|(?P<key>[A-Za-z_$][\w$]*)(?=\s*:)"""
)


def read_publications(path):
    match = PUBLICATIONS.search(path.read_text(encoding="utf-8"))
    if match is None:
        raise ValueError("index.html에서 PUBLICATIONS 배열을 찾지 못했습니다.")
    literal = STRINGS_OR_KEYS.sub(
        lambda token: repr(token["key"]) if token["key"] else token[0],
        match[1],
    )
    return ast.literal_eval(literal)


def make_entries(publications):
    date_counts = Counter()
    for publication in publications:
        date = publication["date"]
        year, month = date.split(".")
        date_counts[date] += 1
        key = f"eum{year}{month}-{date_counts[date]}"
        fields = {
            "author": "Eum, Seongwon",
            "title": "{" + publication["title"] + "}",
            "journal": publication["venue"],
            "year": year,
            "month": month,
        }
        for optional in ("doi", "publisher"):
            if publication.get(optional):
                fields[optional] = publication[optional]

        body = ",\n".join(f"  {field} = {{{value}}}" for field, value in fields.items())
        yield f"@article{{{key},\n{body}\n}}"


def main():
    publications = read_publications(ROOT / "index.html")
    OUTPUT.write_text("\n\n".join(make_entries(publications)) + "\n", encoding="utf-8")
    doi_count = sum(bool(publication.get("doi")) for publication in publications)
    print(f"총 {len(publications)}건, DOI 있음 {doi_count}건, DOI 없음 {len(publications) - doi_count}건")
    print(f"저장 위치 {OUTPUT}")


if __name__ == "__main__":
    main()
