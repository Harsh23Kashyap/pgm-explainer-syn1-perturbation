# website

Static site (Vite and TypeScript) for this study. `build/project_data.py` projects claims.json and the saved explanations into data.json only after the validation, input hashes and rerun pass; `build/check_projection.py` checks the result. `tools/check_export.py <export.json> [data.json]` checks a JSON export from the inspector.

```
npm ci
npm run build
npm run check
npm run preview
```

Set `SITE_BASE` to the serving path before building (default `./`). See UI-SPEC.md and UNSLOP_REVIEW.md for the design record.
