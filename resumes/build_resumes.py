"""Build the four one-page résumés from one template.

Usage:
    python build_resumes.py

Each rôle is a dict of already-approved facts. Nothing here invents a number:
every metric comes from the committed artefacts (artifacts/metrics.json in the
InternShield repo, the churn and Olist notebooks/reports) and the current
ElevanceSkills internship.

The PDFs are printed by Microsoft Edge in headless mode, which is the only
HTML-to-PDF renderer guaranteed to be present on this machine and which embeds
the fonts correctly.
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
CONTACT = [
    ("Chennai, India", None),
    ("+91 70136 30109", None),
    ("sanakasai007@gmail.com", None),
    ("sanakasripathirao.github.io", "https://sanakasripathirao.github.io"),
    ("linkedin.com/in/sanakasripathirao", "https://linkedin.com/in/sanakasripathirao"),
    ("github.com/sanakasripathirao", "https://github.com/sanakasripathirao"),
]

EDUCATION = {
    "school": "B.Tech, Data Science and Artificial Intelligence (IBM collaboration program)",
    "dates": "2024 – 2028",
    "place": "Dr. M.G.R. Educational and Research Institute, Chennai, India",
    "grade": "CGPA 8.3/10",
    "coursework": "Probability & Statistics, Database Management Systems, Python Programming, "
    "Machine Learning, Data Visualization",
}

EXPERIENCE = {
    "title": "Data Analytics Intern",
    "org": "ElevanceSkills — project-based internship program",
    "dates": "Dec 2026 – Present",
    "bullets": [
        "Cleaned and validated 10,000+ app records and 60,000+ reviews across 33 categories over six "
        "structured analytics tasks, logging every dropped row so the numbers are auditable rather than asserted.",
        "Built a within-category composite ranking that corrects for apps holding high ratings on thin "
        "review volume, then cross-checked review sentiment against star ratings.",
        "Delivered an interactive dashboard for a non-technical audience and documented the dataset's 2018 "
        "snapshot limitation so findings are not over-read.",
    ],
}

CERTS = [
    ("Introduction to Python", "IBM", "2026"),
    ("SQL for Data Analysis", "AVNL", "2026"),
    ("Python for Data Science", "NPTEL", "2026"),
]

PROJECTS = {
    "internshield": {
        "title": "InternShield — Live Internship Discovery & Scam Screening",
        "tools": "Python, FastAPI, scikit-learn, SQLite",
        "dates": "2026",
        "links": ["github.com/sanakasripathirao/internshield"],
        "bullets": {
            "ml": [
                "Built a live service that ingests 130+ current internships from Greenhouse and Ashby in "
                "about 12 s, scores every description in one batched vectorizer pass, and serves a polling "
                "dashboard while a 15-minute scheduler re-syncs in the background.",
                "Trained the detector on 17,880 EMSCAD postings (866 fraudulent) using word 1–2 and "
                "character 3–5 n-grams plus 14 rule features: 0.990 ROC-AUC and 0.931 PR-AUC on 3,576 "
                "held-out ads at 0.97 precision, with the threshold chosen on validation only.",
                "Shipped the operational parts: per-source status and latency, removal detection when a "
                "complete board stops listing a role, a Dockerfile, and 16 pytest cases covering the policy, "
                "expiry, SSRF and database layers.",
            ],
            "ds": [
                "Evaluated a fraud classifier under a 4.8% base rate — threshold picked on a validation split, "
                "holdout scored once — and reported ROC-AUC 0.990, PR-AUC 0.931 and Brier 0.013 instead of an "
                "accuracy that a 95% majority class would flatter.",
                "Tested the obvious baseline first: the 14 red-flag rules alone caught 0 of 173 fraudulent "
                "holdout ads while the model caught 138, so the rules ship as quoted evidence rather than as "
                "the detector.",
                "Made the live feed measurable: first/last-seen timestamps, per-source success and latency, and "
                "removal detection, so the dashboard separates what is current from what is merely stored.",
            ],
            "ai": [
                "Built an applied NLP classifier for recruitment fraud — TF-IDF word 1–2 and character 3–5 "
                "grams plus 14 interpretable rule features — reaching 0.990 ROC-AUC and 0.931 PR-AUC on 3,576 "
                "held-out postings.",
                "Treated explanation as an output: per-token logistic-regression contributions beside the exact "
                "quoted sentence that matched a rule, with negation handling so 'we will never ask you to pay "
                "a fee' is not flagged.",
                "Hardened the inference surface: SSRF-safe URL fetching with scheme, port, private-IP and NAT64 "
                "checks, a 2 MB cap, and a 300-character floor before a fetched page may produce a score.",
            ],
            "analytics": [
                "Built the measurement layer for a live internship feed — first/last-seen timestamps, per-source "
                "success, latency and removal detection — so a dashboard can separate current listings from "
                "stale ones instead of implying everything is fresh.",
                "Quantified the detector in business terms: 138 of 173 fraudulent holdout ads caught at 4 false "
                "positives, against 0 caught by red-flag rules alone, which is the number that decides whether "
                "the screen is worth showing a student.",
                "Documented the base-rate gap between the 4.8% training set and live employer boards, so a low "
                "score is read as 'no signal' rather than as a clearance.",
            ],
        },
    },
    "churn": {
        "title": "Customer Churn Prediction & Retention Targeting",
        "tools": "Python, scikit-learn, Pandas",
        "dates": "2026",
        "links": ["github.com/sanakasripathirao/telco-churn-prediction"],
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
        "tools": "SQL (MySQL), Python, Pandas",
        "dates": "2026",
        "links": ["github.com/sanakasripathirao/olist-ecommerce-sql"],
        "bullets": [
            "Modelled 99,441 orders across eight relational tables in SQL — joins, CTEs and window functions — "
            "finding that late delivery drops the average review from 4.30 to 2.57 stars, with 53.9% of late "
            "orders scoring 1–2 stars against 9.2% on time.",
            "Caught a confounded result and re-tested it on first orders only: 2.51% vs 3.04% repeat rate "
            "(two-proportion z = −2.59, p = 0.0096).",
        ],
    },
}

ROLES = [
    {
        "slug": "MLEngineer",
        "file": "Sanaka_Sripathi_Rao_Resume_MLEngineer.pdf",
        "title": "Machine Learning Engineer",
        "summary": "Machine-learning engineer in training, focused on systems that keep running after the "
        "notebook closes. Third-year B.Tech Data Science & AI student in Chennai and current data "
        "analytics intern at ElevanceSkills. Ships Python and scikit-learn behind FastAPI, with "
        "preprocessing inside the pipeline, thresholds chosen on validation data, batch inference and "
        "tests around the parts that break quietly.",
        "skills": [
            ("Languages", "Python, SQL (MySQL), JavaScript (vanilla)"),
            ("ML", "scikit-learn, TF-IDF, logistic regression, class imbalance, cross-validation, "
                    "ROC-AUC / PR-AUC, threshold selection, calibration (Brier), permutation importance"),
            ("Serving", "FastAPI, uvicorn, async httpx, batch inference, joblib artifacts, SQLite, Docker, pytest"),
            ("Data", "Pandas, NumPy, REST API ingestion, SQL joins / CTEs / window functions"),
            ("Tooling", "Git, GitHub Actions, Jupyter, VS Code, Power BI"),
        ],
        "project_order": ["internshield", "churn", "olist"],
        "project_variant": "ml",
    },
    {
        "slug": "DataScience",
        "file": "Sanaka_Sripathi_Rao_Resume_DataScience.pdf",
        "title": "Data Scientist",
        "summary": "Statistics-first data scientist in training: third-year B.Tech Data Science & AI student "
        "in Chennai, currently a data analytics intern at ElevanceSkills. Builds analyses where the "
        "evaluation is as careful as the model — leakage kept out of the pipeline, thresholds tuned on "
        "training folds, base rates stated, and a confounded result caught and re-tested rather than "
        "published.",
        "skills": [
            ("Languages", "Python, SQL (MySQL)"),
            ("Statistics", "hypothesis testing, two-proportion z-tests, p-values, confidence intervals, "
                           "base rates, confounding checks"),
            ("Machine learning", "scikit-learn, logistic regression, random forest, feature engineering, "
                                 "cross-validation, ROC-AUC / PR-AUC, calibration, threshold tuning"),
            ("Data & visualisation", "Pandas, NumPy, Matplotlib, Power BI, Jupyter Notebook"),
            ("Tooling", "Git, GitHub, REST APIs, SQL joins / CTEs / window functions"),
        ],
        "project_order": ["churn", "olist", "internshield"],
        "project_variant": "ds",
    },
    {
        "slug": "AIEngineer",
        "file": "Sanaka_Sripathi_Rao_Resume_AIEngineer.pdf",
        "title": "AI Engineer",
        "summary": "Applied-AI engineer in training: third-year B.Tech Data Science & AI student in Chennai, "
        "currently a data analytics intern at ElevanceSkills. Works end to end on NLP systems — text "
        "features, a served classifier, explanations a person can read, and the guardrails around "
        "untrusted input. Careful about what a model has actually seen, and explicit about what it has not.",
        "skills": [
            ("NLP", "TF-IDF (word and character n-grams), text classification, negation handling, "
                    "token-level explanations, class imbalance"),
            ("ML", "scikit-learn, logistic regression, ROC-AUC / PR-AUC, calibration, threshold selection, "
                   "permutation importance"),
            ("Applied AI", "FastAPI serving, batch inference, human-in-the-loop evidence, SSRF-safe fetching, "
                           "input validation, guardrails"),
            ("Data", "Python, SQL (MySQL), Pandas, NumPy, SQLite, REST APIs"),
            ("Tooling", "Git, GitHub, Docker, pytest, Jupyter, VS Code"),
        ],
        "project_order": ["internshield", "churn", "olist"],
        "project_variant": "ai",
    },
    {
        "slug": "Analytics",
        "file": "Sanaka_Sripathi_Rao_Resume.pdf",
        "title": "Data Analyst",
        "summary": "Data analyst with a bias toward decisions rather than dashboards for their own sake. "
        "Third-year B.Tech Data Science & AI student in Chennai and current data analytics intern at "
        "ElevanceSkills, working in SQL and Excel / Power BI across a 10,000-app, 60,000-review dataset. "
        "Comfortable owning the full loop — query, validate, visualise, recommend — and writing down the "
        "limitations so the number is trusted.",
        "skills": [
            ("Languages & query", "Python, SQL (MySQL)"),
            ("Analysis", "Pandas, NumPy, exploratory data analysis, data cleaning & validation, descriptive "
                         "statistics, hypothesis testing, correlation analysis, sentiment analysis, "
                         "metric and KPI definition"),
            ("BI & reporting", "Power BI, Microsoft Excel (pivot tables, lookups, formulas), Matplotlib, IBM Cognos"),
            ("Delivery", "Git, GitHub, Jupyter Notebook, REST APIs, ETL-style pipelines, written communication"),
            ("Modelling", "scikit-learn, logistic regression, cross-validation, ROC-AUC, threshold tuning"),
        ],
        "project_order": ["olist", "churn", "internshield"],
        "project_variant": "analytics",
    },
]


def esc(text: str) -> str:
    return html.escape(text, quote=False)


def contact_line() -> str:
    """Two tidy rows: how to reach him, then where to read more.

    Splitting deliberately stops a long phone number wrapping mid-number.
    """
    rows = [CONTACT[:3], CONTACT[3:]]
    out = []
    for row in rows:
        parts = []
        for label, href in row:
            body = f'<a href="{href}">{esc(label)}</a>' if href else esc(label)
            parts.append(body)
        out.append('<span class="dot">·</span>'.join(parts))
    return "\n  ".join(f'<span class="row">{r}</span>' for r in out)


def render_project(key: str, variant: str) -> str:
    p = PROJECTS[key]
    bullets = p["bullets"][variant] if isinstance(p["bullets"], dict) else p["bullets"]
    links = " · ".join(esc(link) for link in p["links"])
    lis = "\n".join(f"        <li>{esc(b)}</li>" for b in bullets)
    return f"""      <div class="entry">
        <div class="line">
          <span class="left">{esc(p['title'])}</span>
          <span class="right">{esc(p['dates'])}</span>
        </div>
        <div class="sub">{esc(p['tools'])}<span class="sep">|</span><span class="link">{links}</span></div>
        <ul>
{lis}
        </ul>
      </div>"""


def render(role: dict) -> str:
    skills = "\n".join(
        f"        <dt>{esc(label)}</dt><dd>{esc(value)}</dd>"
        for label, value in role["skills"]
    )
    projects = "\n".join(render_project(k, role["project_variant"]) for k in role["project_order"])
    exp = "\n".join(f"        <li>{esc(b)}</li>" for b in EXPERIENCE["bullets"])
    certs = '<span class="sep">·</span>'.join(
        f"{esc(name)} — {esc(org)}" for name, org, _ in CERTS
    )
    years = {year for _, _, year in CERTS}
    if len(years) == 1:
        certs += f'<span class="sep">·</span>{esc(next(iter(years)))}'

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{esc(NAME)} — {esc(role['title'])}</title>
<link rel="stylesheet" href="../resume.css">
</head>
<body>
<header>
  <h1 class="name">{esc(NAME)}</h1>
  <div class="role">{esc(role['title'])}</div>
  <div class="contact">{contact_line()}</div>
</header>

<section>
  <h2>Summary</h2>
  <p class="summary">{esc(role['summary'])}</p>
</section>

<section>
  <h2>Technical Skills</h2>
  <dl class="skills">
{skills}
  </dl>
</section>

<section>
  <h2>Experience</h2>
  <div class="entry">
    <div class="line">
      <span class="left">{esc(EXPERIENCE['title'])}</span>
      <span class="right">{esc(EXPERIENCE['dates'])}</span>
    </div>
    <div class="sub">{esc(EXPERIENCE['org'])}</div>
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
  <h2>Education &amp; Certifications</h2>
  <div class="entry">
    <div class="line">
      <span class="left">{esc(EDUCATION['school'])}</span>
      <span class="right">{esc(EDUCATION['dates'])}</span>
    </div>
    <div class="sub">{esc(EDUCATION['place'])}<span class="sep">|</span>{esc(EDUCATION['grade'])}</div>
    <div class="sub">Relevant coursework: {esc(EDUCATION['coursework'])}</div>
  </div>
  <p class="certs">Certifications: {certs}</p>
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
