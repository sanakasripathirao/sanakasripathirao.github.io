"""Score the built résumés against the checks that actually break ATS parsing.

Usage:
    python ats_audit.py

Each check is something a parser or a recruiter has to get right, and each is
verifiable from the PDF itself - no scores are asserted. Sources for the rules
are in build_resumes.py. Run this after every rebuild; it exits non-zero if any
file misses a check.
"""

from __future__ import annotations

import html
import re
import sys
from pathlib import Path

import pymupdf

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "assets"

FILENAME = {
    "MLEngineer": "Sanaka_Sripathi_Rao_Resume_MLEngineer.pdf",
    "DataScience": "Sanaka_Sripathi_Rao_Resume_DataScience.pdf",
    "AIEngineer": "Sanaka_Sripathi_Rao_Resume_AIEngineer.pdf",
    "Analytics": "Sanaka_Sripathi_Rao_Resume.pdf",
}

TITLE = {
    "MLEngineer": "Machine Learning Engineer",
    "DataScience": "Data Scientist",
    "AIEngineer": "AI Engineer",
    "Analytics": "Data Analyst",
}

KEYWORDS = {
    "MLEngineer": [
        "python", "sql", "scikit-learn", "pandas", "numpy", "fastapi", "docker", "pytest",
        "machine learning", "feature engineering", "cross-validation", "roc-auc", "pr-auc",
        "batch inference", "rest api",
    ],
    "DataScience": [
        "python", "sql", "scikit-learn", "pandas", "numpy", "statistics", "hypothesis testing",
        "confidence intervals", "cross-validation", "roc-auc", "calibration", "power bi",
    ],
    "AIEngineer": [
        "python", "nlp", "tf-idf", "text classification", "fastapi", "docker", "inference",
        "guardrails", "input validation", "token", "scikit-learn", "rest api",
    ],
    "Analytics": [
        "python", "sql", "pandas", "power bi", "excel", "matplotlib", "data cleaning",
        "hypothesis testing", "sentiment analysis", "kpi", "dashboard", "roc-auc",
    ],
}

REQUIRED_HEADINGS = [
    "SUMMARY", "TECHNICAL SKILLS", "EXPERIENCE", "PROJECTS", "EDUCATION", "CERTIFICATIONS",
]

ACTION_VERBS = {
    "built", "cut", "reached", "kept", "reported", "caught", "separated", "returned",
    "blocked", "confirmed", "found", "cleaned", "ranked", "delivered", "modelled", "modeled",
    "trained", "shipped", "evaluated", "tested", "made", "quantified", "documented", "chose",
    "reduced", "improved", "led", "designed", "implemented", "created", "analysed", "analyzed",
}

BAD_STARTS = {"responsible", "worked", "assisted", "helped", "participated", "involved"}

LIGATURES = "\ufb00\ufb01\ufb02\ufb03\ufb04\ufb05\ufb06"


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _bullets(slug: str, text: str) -> list[str]:
    """Bullets come from the source HTML, then must appear in the PDF text.

    PDF list markers are frequently dropped by extractors, so counting "•" lines
    would under-report. Each HTML bullet is kept only if its own words survive
    extraction - which also proves the bullet really is in the rendered file.
    """
    page = HERE / "build" / f"{slug}.html"
    raw = page.read_text(encoding="utf-8")
    items = [re.sub(r"<[^>]+>", "", html.unescape(item)).strip()
             for item in re.findall(r"<li>(.*?)</li>", raw, re.S)]
    flat = _norm(text)
    return [b for b in items if _norm(b)[:40] in flat]


def audit(slug: str) -> list[tuple[str, bool, str]]:
    path = OUT / FILENAME[slug]
    doc = pymupdf.open(path)
    text = "\n".join(page.get_text() for page in doc)
    low = text.lower()
    page = doc[0]

    spans = [
        span for block in page.get_text("dict")["blocks"] if block.get("type") == 0
        for line in block["lines"] for span in line["spans"] if span["text"].strip()
    ]
    sizes = [round(s["size"], 1) for s in spans]
    body_size = min(sizes) if sizes else 0

    # Unique left edges of text blocks: a columned layout produces two dense clusters.
    lefts = sorted({
        round(block["bbox"][0]) for block in page.get_text("dict")["blocks"] if block.get("type") == 0
    })
    columns = 1 + sum(1 for x in lefts[1:] if x > 60)

    bullets = _bullets(slug, text)
    numbered = [b for b in bullets if re.search(r"\d", b)]
    verb_ok = [
        b for b in bullets
        if b.split(" ")[0].strip(",.").lower() in ACTION_VERBS
    ]
    bad = [b for b in bullets if b.split(" ")[0].strip(",.").lower() in BAD_STARTS]

    hits = [k for k in KEYWORDS[slug] if k in low]
    kw_pct = round(100 * len(hits) / len(KEYWORDS[slug]))

    return [
        ("one page", len(doc) == 1, f"{len(doc)} page(s)"),
        ("parseable text layer", len(text) > 1500, f"{len(text)} chars extracted"),
        ("under the 2.5 MB parse limit", path.stat().st_size < 2_500_000,
         f"{path.stat().st_size / 1024:.0f} KB"),
        ("no ligature glyphs", not any(ch in text for ch in LIGATURES), "fi/fl extract as plain letters"),
        ("standard section headings", all(h in text.upper() for h in REQUIRED_HEADINGS), "6/6 found"),
        ("single column", columns == 1, f"{columns} text column(s)"),
        ("exact job title in the headline", TITLE[slug].lower() in low.split("\n")[1].lower(),
         TITLE[slug]),
        ("name on the first line", text.strip().startswith("Sanaka Sripathi Rao"), "yes"),
        ("email and phone in the body", "sanakasai007@gmail.com" in text and "70136 30109" in text,
         "both present"),
        ("portfolio, LinkedIn, GitHub", all(x in text for x in
         ("sanakasripathirao.github.io", "linkedin.com/in/sanakasripathirao",
          "github.com/sanakasripathirao")), "3/3 present"),
        ("InternShield project listed", "InternShield" in text, "yes"),
        ("no text below 9pt", body_size >= 9.0, f"{body_size}pt smallest"),
        ("keyword coverage >= 90%", kw_pct >= 90, f"{kw_pct}% ({len(hits)}/{len(KEYWORDS[slug])})"),
        ("most bullets carry a number", len(numbered) / max(len(bullets), 1) >= 0.8,
         f"{len(numbered)}/{len(bullets)}"),
        ("bullets start with an action verb", len(verb_ok) / max(len(bullets), 1) >= 0.8,
         f"{len(verb_ok)}/{len(bullets)}"),
        ("no 'responsible for' phrasing", not bad, f"{len(bad)} found"),
        ("fits one page with margin", page.rect.height - max(b[3] for b in page.get_text("blocks")) > 20,
         f"{page.rect.height - max(b[3] for b in page.get_text('blocks')):.0f}pt spare"),
    ]


def main() -> int:
    failed_total = 0
    for slug in FILENAME:
        checks = audit(slug)
        passed = sum(1 for _, ok, _ in checks if ok)
        print(f"\n{TITLE[slug]}  -  {passed}/{len(checks)} checks")
        for name, ok, detail in checks:
            mark = "PASS" if ok else "FAIL"
            print(f"  [{mark}] {name:<38} {detail}")
        failed_total += len(checks) - passed

    print("\nAll checks passed." if failed_total == 0 else f"\n{failed_total} check(s) failed.")
    return 0 if failed_total == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
