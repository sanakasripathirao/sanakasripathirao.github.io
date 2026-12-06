# sanakasripathirao.github.io

Personal portfolio — data analyst and machine-learning work, with the numbers.

- `index.html` — one-page portfolio. Hand-written HTML, CSS and JavaScript: no framework,
  no build step. Editorial dark/light theme, responsive layout, scroll reveals, and
  active-section navigation.
- `assets/Sanaka_Sripathi_Rao_Resume.pdf` — analytics résumé, linked from the hero.
- `assets/Sanaka_Sripathi_Rao_Resume_DataScience.pdf` — data-science résumé (ML-first
  summary, skills and project ordering), also linked from the hero and footer.
- `assets/Sanaka_Sripathi_Rao_Resume_MLEngineer.pdf` — ML-engineer variant, direct-link only.
- `job-market/index.html` — interactive dashboard built from the real analysis outputs of
  the [data-job-market](https://github.com/sanakasripathirao/data-job-market) project.
  Role-family tabs are CSS-only (`:checked` sibling selectors); the bars are CSS widths.
- `build_dashboard.py` — generates the dashboard page from
  `projects/job-market/output/*.csv` in the local project tree. Kept in the repo so the
  page is reproducible rather than hand-edited.
- `robots.txt` and `sitemap.xml` — crawler metadata for the GitHub Pages site.

## Preview locally

Open `index.html` directly, or serve the folder so the relative links behave like
production:

```powershell
python -m http.server 8000
# http://localhost:8000
```

Served by GitHub Pages from `main` / root.
