"""Build the role résumés as ATS-safe, single-column one-page PDFs.

Usage:
    python build_resumes.py
    python ats_audit.py        # score what was built

Design rules come from ATS vendor documentation, not from template folklore:

* Greenhouse's "Unsuccessful resume parse" article lists what breaks parsing:
  images, tables, headers/footers, columned layouts, name or contact details in
  the header/footer, mixed section formats, unstyled "S U M M A R Y" spacing,
  and files over 2.5 MB.  https://support.greenhouse.io/hc/en-us/articles/200989175
* Greenhouse reads .pdf/.doc/.docx/.rtf/.txt, so a text-based PDF is fine.
* Jobscan's 2025 survey of 380+ recruiters: 99.7% use keyword filters and
  76.4% start from skills, and resumes carrying the target job title get
  materially more interview invitations.  Hence the explicit role line.

Bullets follow the X-Y-Z shape Google popularised: result, then the number,
then the method ("Accomplished X as measured by Y by doing Z").

Every metric comes from the committed artefacts (artifacts/metrics.json in the
InternShield repo, and the churn / Olist reports). Nothing is invented.
"""

from __future__ import annotations

import html
import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = HERE.parent
OUT = SITE / "assets"
EDGE_CANDIDATES = [
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
]

NAME = "Sanaka Sripathi Rao"
LOCATION = "Chennai, India"
PHONE = "+91 70136 30109"
EMAIL = "sanakasai007@gmail.com"
SITE_URL = "https://sanakasripathirao.github.io"
LINKEDIN = "https://linkedin.com/in/sanakasripathirao"
GITHUB = "https://github.com/sanakasripathirao"

EDUCATION = {
    "school": "B.Tech, Data Science and Artificial Intelligence (IBM collaboration program)",
    "place": "Dr. M.G.R. Educational and Research Institute, Chennai, India",
    "dates": "2024 – 2028",
    "grade": "CGPA 8.3/10",
    "coursework": "Probability & Statistics, Database Management Systems, Python Programming, "
    "Machine Learning, Data Visualization",
}

EXPERIENCE = {
    "title": "Data Analytics Intern",
    "org": "ElevanceSkills (project-based internship program)",
    "dates": "Dec 2026 – Present",
    "bullets": [
        "Cleaned and validated 10,000+ app records and 60,000+ reviews across 33 categories over six "
        "analytics tasks, logging every dropped row so the numbers can be audited.",
        "Ranked apps within each category by a composite that corrects for high ratings on thin review "
        "volume, then cross-checked review sentiment against star ratings.",
        "Delivered an interactive dashboard to a non-technical audience and documented the dataset's 2018 "
        "snapshot limitation so findings are not over-read.",
    ],
}

CERTS = [
    "Introduction to Python — IBM (2026)",
    "SQL for Data Analysis — AVNL Institute of Learning, Ministry of Defence (2026)",
    "Python for Data Science — NPTEL (2026)",
]

PROJECTS = {
    "internshield": {
        "title": "InternShield — Live Internship Discovery & Scam Screening",
        "tools": "Python, FastAPI, scikit-learn, TF-IDF, SQLite, JavaScript",
        "url": "https://github.com/sanakasripathirao/internshield",
        "year": "2026",
        "bullets": {
            "ml": [
                "Cut full-board ingest to about 12 seconds for 130+ live internships by batching every "
                "description through one vectorizer pass and re-syncing on a 15-minute scheduler, with no "
                "restart needed.",
                "Reached 0.990 ROC-AUC and 0.931 PR-AUC at 97.2% precision and 79.8% recall on 3,576 "
                "held-out ads by training on 17,880 EMSCAD postings with word 1–2 and character 3–5 "
                "n-grams plus 14 red-flag features, choosing the threshold on a validation split only.",
                "Kept the feed honest across 2 live sources by adding per-source status and latency, "
                "removal detection when a complete board stops listing a role, a Docker image, and 16 "
                "pytest tests over policy, expiry, SSRF and database behaviour.",
            ],
            "ds": [
                "Reported ROC-AUC 0.990, PR-AUC 0.931 and Brier 0.013 on 3,576 held-out ads by choosing the "
                "threshold on a validation split and scoring the holdout once, instead of quoting an "
                "accuracy the 95% majority class would flatter.",
                "Caught 138 of 173 fraudulent holdout ads at 4 false positives after testing the obvious "
                "baseline first — the 14 red-flag rules alone caught 0 — so the rules ship as quoted "
                "evidence rather than as the detector.",
                "Separated current listings from stored ones by adding first- and last-seen timestamps, "
                "per-source success and latency, and removal detection, which surfaced unconfigured sources "
                "honestly instead of faking results.",
            ],
            "ai": [
                "Reached 0.990 ROC-AUC and 0.931 PR-AUC on 3,576 held-out postings by pairing TF-IDF word "
                "1–2 and character 3–5 n-grams with 14 interpretable rule features.",
                "Returned per-token logistic-regression contributions beside the quoted sentence that "
                "matched a rule, with negation handling so \"we will never ask you to pay a fee\" is not "
                "flagged.",
                "Blocked SSRF on user-supplied URLs by checking scheme, port, private-IP and NAT64 ranges, "
                "capping responses at 2 MB and requiring 300 characters of text before a page can be "
                "scored.",
            ],
            "analytics": [
                "Made a live internship feed measurable by adding first- and last-seen timestamps, "
                "per-source success and latency, and removal detection, so a dashboard separates current "
                "listings from stale ones.",
                "Quantified the detector in business terms: 138 of 173 fraudulent holdout ads caught at 4 "
                "false positives, against 0 caught by red-flag rules alone.",
                "Documented the base-rate gap between the 4.8% training set and live employer boards, so a "
                "low score reads as \"no signal\" rather than as a clearance.",
            ],
        },
    },
    "churn": {
        "title": "Customer Churn Prediction & Retention Targeting",
        "tools": "Python, scikit-learn, Pandas, Matplotlib",
        "url": "https://github.com/sanakasripathirao/telco-churn-prediction",
        "year": "2026",
        "bullets": [
            "Confirmed 0.839 ROC-AUC on held-out data, catching 243 of 372 churners at 60% precision, "
            "after selecting logistic regression over random forest on 5-fold cross-validated ROC-AUC "
            "(0.847).",
            "Found a 15x churn gap — 42.6% month-to-month against 2.8% on two-year contracts, worth roughly "
            "$205K as a retention decision — using permutation importance, with preprocessing kept inside "
            "the pipeline and the threshold tuned on training folds only.",
        ],
    },
    "olist": {
        "title": "Olist E-Commerce: Delivery Performance Analysis",
        "tools": "SQL (MySQL), Python, Pandas",
        "url": "https://github.com/sanakasripathirao/olist-ecommerce-sql",
        "year": "2026",
        "bullets": [
            "Found that late delivery drops the average review from 4.30 to 2.57 stars by modelling 99,441 "
            "orders across eight relational tables in SQL with joins, CTEs and window functions.",
            "Caught a confounded loyalty result and re-tested it on first orders only, revealing a 2.51% vs "
            "3.04% repeat rate (two-proportion z = -2.59, p = 0.0096).",
        ],
    },
}

ROLES = [
    {
        "slug": "MLEngineer",
        "file": "Sanaka_Sripathi_Rao_Resume_MLEngineer.pdf",
        "title": "Machine Learning Engineer",
        "headline": "Python · scikit-learn · FastAPI · Docker · SQL",
        "summary": "Machine learning engineer with hands-on experience taking a model from raw data to a "
        "served, tested endpoint. Third-year B.Tech Data Science & AI student in Chennai and current data "
        "analytics intern at ElevanceSkills. Builds Python and scikit-learn pipelines with preprocessing "
        "inside the pipeline, evaluation that does not leak, and batch inference behind FastAPI.",
        "skills": [
            ("Languages", "Python, SQL (MySQL), JavaScript, HTML/CSS"),
            ("Machine learning", "scikit-learn (sklearn), logistic regression, random forest, TF-IDF, "
             "feature engineering, class imbalance, cross-validation, ROC-AUC, PR-AUC, precision and recall, "
             "threshold selection, calibration (Brier score), permutation importance"),
            ("ML engineering", "FastAPI, Uvicorn, REST API serving, batch inference, joblib model artifacts, "
             "SQLite, Docker, pytest, Git"),
            ("Data engineering", "Pandas, NumPy, REST API ingestion, ETL-style pipelines, data validation, "
             "SQL joins / CTEs / window functions"),
            ("Tooling", "GitHub, Jupyter Notebook, VS Code, Power BI"),
        ],
        "order": ["internshield", "churn", "olist"],
        "variant": "ml",
    },
    {
        "slug": "DataScience",
        "file": "Sanaka_Sripathi_Rao_Resume_DataScience.pdf",
        "title": "Data Scientist",
        "headline": "Python · SQL · Statistics · scikit-learn · Power BI",
        "summary": "Data scientist with a statistics-first approach: leakage kept out of the pipeline, "
        "thresholds tuned on training folds only, base rates stated, and a confounded result caught and "
        "re-tested rather than published. Third-year B.Tech Data Science & AI student in Chennai and "
        "current data analytics intern at ElevanceSkills.",
        "skills": [
            ("Languages", "Python, SQL (MySQL)"),
            ("Statistics", "hypothesis testing, two-proportion z-tests, p-values, confidence intervals, "
             "base rates, confounding checks, descriptive statistics, experiment design"),
            ("Machine learning", "scikit-learn (sklearn), logistic regression, random forest, feature "
             "engineering, cross-validation, ROC-AUC, PR-AUC, calibration, threshold tuning, permutation "
             "importance"),
            ("Data and visualisation", "Pandas, NumPy, Matplotlib, Power BI, Microsoft Excel, Jupyter Notebook"),
            ("Tooling", "Git, GitHub, REST APIs, SQL joins / CTEs / window functions, ETL-style pipelines"),
        ],
        "order": ["churn", "olist", "internshield"],
        "variant": "ds",
    },
    {
        "slug": "AIEngineer",
        "file": "Sanaka_Sripathi_Rao_Resume_AIEngineer.pdf",
        "title": "AI Engineer",
        "headline": "Natural Language Processing (NLP) · TF-IDF · FastAPI · Python",
        "summary": "Applied AI engineer focused on NLP systems end to end: text features, a served "
        "classifier, explanations a person can read, and guardrails around untrusted input. Third-year "
        "B.Tech Data Science & AI student in Chennai and current data analytics intern at ElevanceSkills.",
        "skills": [
            ("NLP", "Natural Language Processing (NLP), TF-IDF word and character n-grams, text "
             "classification, negation handling, token-level explanations, class imbalance"),
            ("Machine learning", "scikit-learn (sklearn), logistic regression, ROC-AUC, PR-AUC, calibration, "
             "threshold selection, permutation importance"),
            ("Applied AI engineering", "FastAPI model serving, batch inference, human-in-the-loop evidence, "
             "input validation, SSRF-safe URL fetching, guardrails, Docker"),
            ("Languages and data", "Python, SQL (MySQL), Pandas, NumPy, SQLite, REST APIs"),
            ("Tooling", "Git, GitHub, pytest, Jupyter Notebook, VS Code"),
        ],
        "order": ["internshield", "churn", "olist"],
        "variant": "ai",
    },
    {
        "slug": "Analytics",
        "file": "Sanaka_Sripathi_Rao_Resume.pdf",
        "title": "Data Analyst",
        "headline": "SQL · Python · Power BI · Excel · Data Visualization",
        "summary": "Data analyst who owns the full loop: query, validate, visualise, recommend — and writes "
        "down the limitations so the number is trusted. Third-year B.Tech Data Science & AI student in "
        "Chennai and current data analytics intern at ElevanceSkills, working in SQL and Power BI across a "
        "10,000-app, 60,000-review dataset.",
        "skills": [
            ("Languages and query", "Python, SQL (MySQL)"),
            ("Analysis", "Pandas, NumPy, exploratory data analysis, data cleaning and validation, "
             "descriptive statistics, hypothesis testing, correlation analysis, sentiment analysis, "
             "metric and KPI definition"),
            ("BI and reporting", "Power BI, Microsoft Excel (pivot tables, lookups, formulas), Matplotlib, "
             "IBM Cognos"),
            ("Delivery", "Git, GitHub, Jupyter Notebook, REST APIs, ETL-style pipelines, written communication"),
            ("Modelling", "scikit-learn (sklearn), logistic regression, cross-validation, ROC-AUC, "
             "threshold tuning"),
        ],
        "order": ["olist", "churn", "internshield"],
        "variant": "analytics",
    },
]


def esc(text: str) -> str:
    return html.escape(text, quote=False)


def link(url: str, label: str | None = None) -> str:
    return f'<a href="{html.escape(url)}">{esc(label or url)}</a>'


def render_skills(skills) -> str:
    return "\n".join(
        f'  <p class="skill"><b>{esc(label)}:</b> {esc(value)}</p>' for label, value in skills
    )


def render_project(key: str, variant: str) -> str:
    p = PROJECTS[key]
    bullets = p["bullets"][variant] if isinstance(p["bullets"], dict) else p["bullets"]
    lis = "\n".join(f"    <li>{esc(b)}</li>" for b in bullets)
    return f"""  <div class="entry">
    <p class="head"><b>{esc(p['title'])}</b></p>
    <p class="meta">{esc(p['tools'])} | {link(p['url'], p['url'].replace('https://', ''))} | {esc(p['year'])}</p>
    <ul>
{lis}
    </ul>
  </div>"""


def render(role: dict) -> str:
    projects = "\n".join(render_project(k, role["variant"]) for k in role["order"])
    exp = "\n".join(f"    <li>{esc(b)}</li>" for b in EXPERIENCE["bullets"])
    certs = " | ".join(esc(c) for c in CERTS)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{esc(NAME)} — {esc(role['title'])}</title>
<link rel="stylesheet" href="../resume.css">
</head>
<body>

<header>
  <h1>{esc(NAME)}</h1>
  <p class="role">{esc(role['title'])}<span class="pipe"> | </span><span class="headline">{esc(role['headline'])}</span></p>
  <p class="contact">{esc(LOCATION)} | {esc(PHONE)} | {link('mailto:' + EMAIL, EMAIL)}</p>
  <p class="contact">{link(SITE_URL, SITE_URL.replace('https://', ''))} |
    {link(LINKEDIN, LINKEDIN.replace('https://', ''))} |
    {link(GITHUB, GITHUB.replace('https://', ''))}</p>
</header>

<section>
  <h2>Summary</h2>
  <p>{esc(role['summary'])}</p>
</section>

<section>
  <h2>Technical Skills</h2>
{render_skills(role['skills'])}
</section>

<section>
  <h2>Experience</h2>
  <div class="entry">
    <p class="head"><b>{esc(EXPERIENCE['title'])}</b>, {esc(EXPERIENCE['org'])} — {esc(EXPERIENCE['dates'])}</p>
    <ul>
{exp}
    </ul>
  </div>
</section>

<section>
  <h2>Projects</h2>
{projects}
</section>

<section>
  <h2>Education</h2>
  <div class="entry">
    <p class="head"><b>{esc(EDUCATION['school'])}</b> — {esc(EDUCATION['dates'])}</p>
    <p class="meta">{esc(EDUCATION['place'])} | {esc(EDUCATION['grade'])}</p>
    <p class="meta">Relevant coursework: {esc(EDUCATION['coursework'])}</p>
  </div>
</section>

<section>
  <h2>Certifications</h2>
  <p class="cert">{certs}</p>
</section>

</body>
</html>
"""


def find_edge() -> Path:
    for candidate in EDGE_CANDIDATES:
        if candidate.exists():
            return candidate
    found = shutil.which("msedge")
    if found:
        return Path(found)
    raise SystemExit("Microsoft Edge not found; install it or edit EDGE_CANDIDATES.")


def main() -> None:
    edge = find_edge()
    build = HERE / "build"
    build.mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)
    profile = Path(tempfile.mkdtemp(prefix="resume-edge-"))

    for role in ROLES:
        page = build / f"{role['slug']}.html"
        page.write_text(render(role), encoding="utf-8")
        pdf = OUT / role["file"]
        subprocess.run(
            [
                str(edge),
                "--headless=new",
                "--disable-gpu",
                "--no-first-run",
                "--no-pdf-header-footer",
                f"--user-data-dir={profile}",
                "--virtual-time-budget=4000",
                f"--print-to-pdf={pdf}",
                page.resolve().as_uri(),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        print(f"{role['title']:<24} -> {pdf.relative_to(SITE)}  ({pdf.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
