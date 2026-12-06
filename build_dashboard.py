"""
Builds job-market/index.html from the real analysis outputs in
projects/job-market/output/.

The dashboard is deliberately JavaScript-free: role-family filtering uses
:checked sibling selectors, and the bars are plain CSS widths. It renders in
under 30 KB, works offline, and prints cleanly.

Run:  python build_dashboard.py
"""
from __future__ import annotations

import csv
import html
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "job-market"
SRC = HERE.parent / "projects" / "job-market" / "output"

FAMILIES = [
    ("all", "All roles", "Every posting in the set"),
    ("analyst", "Analyst", "Business, BI, product"),
    ("engineer", "Engineer", "Data, analytics, ML"),
    ("scientist", "Scientist", "Data science, research"),
]

SKILL_LABELS = {
    "communication": "Communication",
    "Python": "Python",
    "SQL": "SQL",
    "stakeholders": "Stakeholders",
    "Machine learning": "Machine learning",
    "AWS": "AWS",
    "Azure": "Azure",
    "Power BI": "Power BI",
    "Excel": "Excel",
    "Tableau": "Tableau",
    "Statistics": "Statistics",
    "dbt": "dbt",
    "Snowflake": "Snowflake",
    "Data modeling": "Data modeling",
    "dashboards": "Dashboards",
    "Databricks": "Databricks",
    "REST API": "REST API",
}


def read_csv(name: str) -> list[dict]:
    with (SRC / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def esc(value) -> str:
    return html.escape(str(value), quote=True)


def bars(rows: list[tuple[str, float]], unit: str = "%", decimals: int = 1) -> str:
    """Horizontal bar chart. rows = [(label, value)] already sorted desc."""
    peak = max((v for _, v in rows), default=1) or 1
    out = ['<div class="chart">']
    for label, value in rows:
        width = max(1.2, value / peak * 100)
        out.append(
            f'<div class="bar-row" title="{esc(label)}: {value:.{decimals}f}{unit}">'
            f'<div class="bar-label">{esc(label)}</div>'
            f'<div class="bar-track"><div class="bar-fill" style="width:{width:.2f}%"></div></div>'
            f'<div class="bar-value">{value:.{decimals}f}{unit}</div>'
            "</div>"
        )
    out.append("</div>")
    return "".join(out)


def diverging(rows: list[tuple[str, float]]) -> str:
    """Premium / discount chart around a zero line."""
    peak = max((abs(v) for _, v in rows), default=1) or 1
    out = ['<div class="chart diverging">']
    for label, value in sorted(rows, key=lambda r: -r[1]):
        width = abs(value) / peak * 50
        if value >= 0:
            inner = (
                f'<div class="half left"></div>'
                f'<div class="half right"><div class="dv pos" style="width:{width:.2f}%"></div></div>'
            )
        else:
            inner = (
                f'<div class="half left"><div class="dv neg" style="width:{width:.2f}%;margin-left:auto"></div></div>'
                f'<div class="half right"></div>'
            )
        out.append(
            f'<div class="bar-row dv-row" title="{esc(label)}: {value:+.1f}%">'
            f'<div class="bar-label">{esc(label)}</div>'
            f'<div class="dv-track">{inner}</div>'
            f'<div class="bar-value {"pos-t" if value >= 0 else "neg-t"}">{value:+.1f}%</div>'
            "</div>"
        )
    out.append("</div>")
    return "".join(out)


def main() -> None:
    summary = json.loads((SRC / "summary.json").read_text(encoding="utf-8"))
    skills = read_csv("skill_frequency.csv")
    families = read_csv("family_profile.csv")
    premium = read_csv("salary_premium.csv")
    seniority = read_csv("seniority_profile.csv")

    family_by_key = {r["family"]: r for r in families}

    # --- role-family panels ------------------------------------------------
    panels = []

    top_all = [(SKILL_LABELS.get(r["skill"], r["skill"]), float(r["pct_of_postings"])) for r in skills[:14]]
    panels.append(
        f'<div class="panel" id="p-all">'
        f'<p class="cap">Share of the {summary["postings_scored"]:,} postings that name each skill. '
        f'A posting can name many, so these do not sum to 100%.</p>'
        f'{bars(top_all)}</div>'
    )

    for key, _label, _desc in FAMILIES[1:]:
        row = family_by_key.get(key)
        if not row:
            continue
        pairs = []
        for col, val in row.items():
            if col in ("family", "postings"):
                continue
            pairs.append((SKILL_LABELS.get(col, col), float(val)))
        pairs.sort(key=lambda p: -p[1])
        panels.append(
            f'<div class="panel" id="p-{key}">'
            f'<p class="cap">{int(row["postings"])} {esc(key)} postings, share naming each skill.</p>'
            f'{bars(pairs[:12])}</div>'
        )

    tabs_html = "".join(
        f'<label for="t-{key}"><b>{esc(label)}</b><span>{esc(desc)}</span></label>'
        for key, label, desc in FAMILIES
    )
    radios = "".join(
        f'<input class="tab" type="radio" name="fam" id="t-{key}"{" checked" if i == 0 else ""}>'
        for i, (key, _l, _d) in enumerate(FAMILIES)
    )
    tab_css = "\n".join(
        f'#t-{key}:checked ~ .panels #p-{key}{{display:block}}' for key, _l, _d in FAMILIES
    )
    tab_active_css = "\n".join(
        f'#t-{key}:checked ~ .tabs label[for="t-{key}"]{{border-color:#16324f;background:#16324f;color:#fff}}'
        f'\n#t-{key}:checked ~ .tabs label[for="t-{key}"] span{{color:#c9dcee}}'
        for key, _l, _d in FAMILIES
    )

    # --- salary premium ----------------------------------------------------
    prem_rows = [(SKILL_LABELS.get(r["skill"], r["skill"]), float(r["premium_pct"])) for r in premium]
    prem_html = diverging(prem_rows)

    # --- seniority table ---------------------------------------------------
    sen_cols = ["communication", "Python", "SQL", "stakeholders", "Machine learning", "Power BI", "dashboards"]
    head = "".join(f"<th>{esc(SKILL_LABELS.get(c, c))}</th>" for c in sen_cols)
    body = ""
    for r in seniority:
        cells = "".join(f"<td>{float(r[c]):.1f}%</td>" for c in sen_cols)
        body += f'<tr><th scope="row">{esc(r["seniority"])}<span>{int(r["postings"])} postings</span></th>{cells}</tr>'

    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Data job market — what 650 postings actually ask for</title>
<meta name="description" content="650 live data-role postings scored against a 47-tool dictionary: which skills each role family asks for, and what they pay.">
<meta property="og:title" content="Data job market — what 650 postings actually ask for">
<meta property="og:description" content="Analyst postings name SQL and Excel. Engineer postings name Python and AWS. 650 postings, 47 tools.">
<style>
  :root{{--ink:#11161d;--muted:#5b6675;--line:#e2e7ee;--accent:#16324f;--soft:#eef3f9;--pos:#1a7f5a;--neg:#b4483c}}
  *{{box-sizing:border-box}}
  body{{margin:0;background:#fff;color:var(--ink);font:16px/1.6 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Arial,sans-serif;-webkit-font-smoothing:antialiased}}
  .wrap{{max-width:880px;margin:0 auto;padding:40px 24px 80px}}
  a{{color:var(--accent)}}
  .back{{font-size:13.5px;text-decoration:none;color:var(--muted)}}
  .back:hover{{color:var(--accent)}}
  h1{{font-size:clamp(26px,4.6vw,36px);line-height:1.12;letter-spacing:-.02em;margin:18px 0 8px;color:var(--accent)}}
  .lede{{color:var(--muted);margin:0 0 26px;font-size:16.5px}}
  h2{{font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--accent);margin:44px 0 14px;padding-bottom:8px;border-bottom:1px solid var(--line)}}
  .kpis{{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:10px;margin:0 0 8px}}
  .kpi{{border:1px solid var(--line);border-radius:9px;padding:14px 16px}}
  .kpi b{{display:block;font-size:24px;letter-spacing:-.02em;color:var(--accent);line-height:1.2}}
  .kpi span{{font-size:12.5px;color:var(--muted)}}
  .tab{{position:absolute;opacity:0;pointer-events:none}}
  .tabs{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:8px;margin:6px 0 18px}}
  .tabs label{{border:1px solid var(--line);border-radius:9px;padding:10px 12px;cursor:pointer;transition:.15s;display:block}}
  .tabs label b{{display:block;font-size:14.5px}}
  .tabs label span{{display:block;font-size:11.5px;color:var(--muted);line-height:1.35;margin-top:2px}}
  .tabs label:hover{{border-color:#c3d0e0}}
  {tab_active_css}
  .panel{{display:none}}
  {tab_css}
  .cap{{font-size:13.5px;color:var(--muted);margin:0 0 14px}}
  .chart{{margin:0}}
  .bar-row{{display:grid;grid-template-columns:150px 1fr 62px;align-items:center;gap:12px;margin-bottom:7px}}
  .bar-label{{font-size:13.5px;color:#2b3442;text-align:right;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}
  .bar-track{{background:#f2f5f9;border-radius:4px;height:18px;overflow:hidden}}
  .bar-fill{{height:100%;background:linear-gradient(90deg,#3d6f9b,#16324f);border-radius:4px}}
  .bar-value{{font-size:12.5px;color:var(--muted);font-variant-numeric:tabular-nums;text-align:right}}
  .dv-track{{display:flex;height:18px}}
  .half{{width:50%}}
  .dv{{height:100%;border-radius:3px}}
  .dv.pos{{background:var(--pos)}}
  .dv.neg{{background:var(--neg)}}
  .pos-t{{color:var(--pos)}} .neg-t{{color:var(--neg)}}
  .dv-row .bar-label{{text-align:right}}
  table{{width:100%;border-collapse:collapse;font-size:13px}}
  th,td{{padding:8px 6px;border-bottom:1px solid var(--line);text-align:right;font-variant-numeric:tabular-nums}}
  thead th{{font-size:11.5px;color:var(--muted);font-weight:600;text-align:right}}
  tbody th{{text-align:left;font-weight:600;color:#2b3442;white-space:nowrap}}
  tbody th span{{display:block;font-weight:400;font-size:11px;color:var(--muted)}}
  .note{{background:#fbfcfd;border-left:3px solid var(--accent);padding:14px 18px;border-radius:0 6px 6px 0;font-size:14.5px;color:#2b3442;margin:34px 0 0}}
  .note b{{color:var(--accent)}}
  footer{{margin-top:44px;padding-top:18px;border-top:1px solid var(--line);font-size:12.5px;color:var(--muted)}}
  @media (max-width:620px){{
    .bar-row{{grid-template-columns:104px 1fr 54px;gap:8px}}
    .bar-label{{font-size:12.5px}}
    .wrap{{padding:28px 16px 60px}}
  }}
</style>
</head>
<body>
<div class="wrap">
  <a class="back" href="../">&larr; Sanaka Sripathi Rao</a>
  <h1>What data job postings actually ask for</h1>
  <p class="lede">650 live postings, scored against a 47-tool dictionary. The finding that changed how I apply:
  the job title predicts the stack, so "data" is not one market — it is at least three.</p>

  <div class="kpis">
    <div class="kpi"><b>{summary["postings_scored"]}</b><span>postings scored</span></div>
    <div class="kpi"><b>47</b><span>tools in the dictionary</span></div>
    <div class="kpi"><b>{summary["postings_with_usd_salary"]}</b><span>with a disclosed salary</span></div>
    <div class="kpi"><b>${summary["median_salary_usd"]:,}</b><span>median where disclosed</span></div>
  </div>

  <h2>Skill mentions by role family</h2>
  {radios}
  <div class="tabs">{tabs_html}</div>
  <div class="panels">{"".join(panels)}</div>

  <div class="note">
    <b>The headline:</b> analyst postings name SQL (36%) and Excel (29%), and Python only 17%.
    Engineer postings invert it — Python 70%, AWS 47%, Excel under 2%. Applying to "data" roles with
    one generic resume is why most applications die.
  </div>

  <h2>Median pay premium by skill</h2>
  <p class="cap">Difference in median disclosed salary between postings that name the skill and those that
  do not, across the {summary["postings_with_usd_salary"]} postings with a salary figure.</p>
  {prem_html}
  <p class="cap">Read this carefully: Excel and Power BI show a <em>discount</em> because those words
  cluster in junior and analyst postings. The premium tracks seniority, not the tool.</p>

  <h2>What changes with seniority</h2>
  <table>
    <thead><tr><th></th>{head}</tr></thead>
    <tbody>{body}</tbody>
  </table>
  <p class="cap">Entry-level postings ask for SQL and communication; senior postings add modelling,
  cloud and Databricks. That gap is the study plan.</p>

  <footer>
    Method: postings pulled from a public job API, filtered to data roles, scored by a 47-tool regex
    dictionary over full descriptions, then grouped by title family. Soft-skill terms
    (&ldquo;communication&rdquo;, &ldquo;stakeholders&rdquo;) are keyword hits in descriptions, not
    survey answers. Salaries are USD and cover only the {summary["postings_with_usd_salary"]} postings
    that disclosed one, so they skew toward US listings. Code and outputs:
    <a href="https://github.com/sanakasripathirao/data-job-market">github.com/sanakasripathirao/data-job-market</a>.
  </footer>
</div>
</body>
</html>
"""
    OUT.mkdir(exist_ok=True)
    (OUT / "index.html").write_text(doc, encoding="utf-8")
    print(f"wrote {OUT / 'index.html'} ({(OUT / 'index.html').stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
