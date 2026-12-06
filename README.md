# sanakasripathirao.github.io

Personal portfolio — data analyst work, with the numbers.

- `index.html` — one-page portfolio (hand-written HTML/CSS, no framework, no JS).
- `job-market/index.html` — interactive dashboard built from the real analysis outputs of
  the [data-job-market](https://github.com/sanakasripathirao/data-job-market) project.
  Role-family tabs are CSS-only (`:checked` sibling selectors); the bars are CSS widths.
- `build_dashboard.py` — generates the dashboard page from
  `projects/job-market/output/*.csv` in the local project tree. Kept in the repo so the
  page is reproducible rather than hand-edited.

Served by GitHub Pages from `main` / root.
