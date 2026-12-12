"""Build the role résumés as ATS-oriented one-page PDFs.

Usage:
    python build_resumes.py

Why this is shaped the way it is
--------------------------------
Applicant tracking systems parse text, not design. So these files are:

* single column, top to bottom, with no tables, floats or CSS grid
* standard section names (SUMMARY, TECHNICAL SKILLS, EXPERIENCE, PROJECTS,
  EDUCATION, CERTIFICATIONS) that parsers look for
* contact details in the page body, not a header/footer block
* real selectable text (printed by headless Edge), never text inside images
* keyword-explicit: each role names its own tools and methods in plain words,
  with the common alternate spelling in brackets where it helps ("scikit-learn (sklearn)")

Nothing here invents a number. Every metric comes from the committed artefacts:
artifacts/metrics.json in the InternShield repo, and the churn / Olist reports.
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
PROFILES = "sanakasripathirao.github.io | linkedin.com/in/sanakasripathirao | github.com/sanakasripathirao"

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
        "structured analytics tasks, logging every dropped row so the numbers are auditable.",
        "Built a within-category composite ranking that corrects for apps holding high ratings on thin "
        "review volume, then cross-checked review sentiment against star ratings.",
        "Delivered an interactive dashboard for a non-technical audience and documented the dataset's 2018 "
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
        "meta": "Python, FastAPI, scikit-learn, TF-IDF, SQLite, JavaScript | "
        "github.com/sanakasripathirao/internshield | 2026",
        "bullets": {
            "ml": [
                "Built a live service that ingests 130+ current internships from Greenhouse and Ashby in "
                "about 12 seconds, scores every description in one batched vectorizer pass, and serves a "
                "polling dashboard while a 15-minute scheduler re-syncs in the background.",
                "Trained the scam classifier on 17,880 EMSCAD postings (866 fraudulent) using word 1–2 and "
                "character 3–5 n-grams plus 14 red-flag features: 0.990 ROC-AUC and 0.931 PR-AUC on 3,576 "
                "held-out ads at 0.972 precision and 0.798 recall, with the threshold chosen on a "
                "validation split only.",
                "Shipped the operational layer: a FastAPI inference endpoint, per-source status and latency, "
                "removal detection when a complete board stops listing a role, a Docker image, and 16 pytest "
                "tests covering the policy, expiry, SSRF and database layers.",
            ],
            "ds": [
                "Evaluated a fraud classifier under a 4.8% base rate — threshold picked on a validation "
                "split, holdout scored once — and reported ROC-AUC 0.990, PR-AUC 0.931 and Brier 0.013 "
                "instead of an accuracy that a 95% majority class would flatter.",
                "Tested the obvious baseline first: the 14 red-flag rules alone caught 0 of 173 fraudulent "
                "holdout ads while the model caught 138, so the rules ship as quoted evidence rather than as "
                "the detector.",
                "Made the live feed measurable: first- and last-seen timestamps, per-source success and "
                "latency, and removal detection, so the dashboard separates what is current from what is "
                "merely stored.",
            ],
            "ai": [
                "Built an applied NLP classifier for recruitment fraud — TF-IDF word 1–2 and character 3–5 "
                "n-grams plus 14 interpretable rule features — reaching 0.990 ROC-AUC and 0.931 PR-AUC on "
                "3,576 held-out postings.",
                "Treated explanation as an output: per-token logistic-regression contributions beside the exact "
                "quoted sentence that matched a rule, with negation handling so \"we will never ask you to pay "
                "a fee\" is not flagged.",
                "Hardened the inference surface: SSRF-safe URL fetching with scheme, port, private-IP and "
                "NAT64 checks, a 2 MB response cap, and a 300-character floor before a fetched page may "
                "produce a score.",
            ],
            "analytics": [
                "Built the measurement layer for a live internship feed — first/last-seen timestamps, "
                "per-source success, latency and removal detection — so a dashboard can separate current "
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
        "meta": "Python, scikit-learn, Pandas, Matplotlib | "
        "github.com/sanakasripathirao/telco-churn-prediction | 2026",
        "bullets": [
            "Trained a churn classifier on 7,043 customers (26.5% churn), selecting logistic regression over "
            "random forest by 5-fold cross-validated ROC-AUC (0.847) and confirming 0.839 on held-out data, "
            "catching 243 of 372 churners at 60% precision.",
            "Kept preprocessing inside the pipeline and tuned the decision threshold on training folds only; "
            "permutation importance put contract type first — 42.6% month-to-month churn against 2.8% for "
            "two-year, a 15x gap worth roughly $205K as a retention decision.",
        ],
    },
    "olist": {
        "title": "Olist E-Commerce: Delivery Performance Analysis",
        "meta": "SQL (MySQL), Python, Pandas | "
        "github.com/sanakasripathirao/olist-ecommerce-sql | 2026",
        "bullets": [
            "Modelled 99,441 orders across eight relational tables in SQL — joins, CTEs and window "
            "functions — finding that late delivery drops the average review from 4.30 to 2.57 stars, with "
            "53.9% of late orders scoring 1–2 stars against 9.2% on time.",
            "Caught a confounded result and re-tested it on first orders only: 2.51% vs 3.04% repeat rate "
            "(two-proportion z = -2.59, p = 0.0096).",
        ],
    },
}

ROLES = [
    {
        "slug": "MLEngineer",
        "file": "Sanaka_Sripathi_Rao_Resume_MLEngineer.pdf",
        "title": "Machine Learning Engineer",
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
        "summary": "Applied AI engineer focused on NLP systems end to end: text features, a served "
        "classifier, explanations a person can read, and guardrails around untrusted input. Third-year "
        "B.Tech Data Science & AI student in Chennai and current data analytics intern at ElevanceSkills. "
        "Explicit about what a model has seen and what it has not.",
        "skills": [
            ("NLP", "TF-IDF (word and character n-grams), text classification, negation handling, "
             "token-level explanations, class imbalance"),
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
    <p class="meta">{esc(p['meta'])}</p>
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
  <p class="role">{esc(role['title'])}</p>
  <p class="contact">{esc(LOCATION)} | {esc(PHONE)} | {esc(EMAIL)}</p>
  <p class="contact">{esc(PROFILES)}</p>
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
