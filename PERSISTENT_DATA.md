# Persistent Data — Do Not Delete on Redeploy

These folders/files contain user data, server state, or generated content
that must survive application updates. Never include them inside a
replaceable deployment ZIP. Mount or symlink them from a persistent volume.

## Persistent Data Folders

| Path | Contents | Notes |
|------|----------|-------|
| `.env` | Server secrets & config | Never commit or ship in ZIP. Copy `.env.example` for new installs. |
| `.postgres/` | Local portable PostgreSQL data | Only used in local dev; on Oracle Cloud use a managed DB. |
| `data/student_inputs/` | Per-student JSON records | Created at runtime by the API. |
| `data/student_results/` | Per-student result JSON | Created at runtime by the API. |
| `data/student_inputs.csv` | Append-only student log | Created at runtime by the API. |
| `reports/` | Generated PDF reports | Sub-dirs: `pdf_reports/`, `roadmaps/`. |
| `charts_temp/` | Temporary chart images | Auto-created; can be ephemeral. |
| `frontend/mvc/.../wwwroot/generated-avatars/` | Meshy-generated 3D avatar models (.glb) & previews (.png) | Large files (~20-80 MB each). Must persist across deploys. |

## Bundled App Data (ship with code, read-only)

| Path | Contents |
|------|----------|
| `ai/embeddings/` | Pre-built FAISS indexes & pickle embeddings |
| `ai/models/` | Trained ML model files (.pkl, .csv) |
| `ai/skill_gap_profiles/` | Pre-computed skill gap data |
| `data/datasets/` | Reference CSV datasets (courses, students, jobs) |
| `frontend/mvc/.../wwwroot/digital-twin-avatar/models/` | Fallback avatar GLB files (male/female) |
| `Tasks/` | Task library text files |

## Exclude from Deployment ZIP

- `.env` (use `.env.example` as template)
- `.venv/` / `venv/`
- `.postgres/`
- `node_modules/`
- `__pycache__/`
- `.run_logs/`
- `**/bin/` and `**/obj/` (.NET build outputs)
- `*.log`
- `frontend/skill-node-network/node_modules/`
- `frontend/mvc/.../wwwroot/generated-avatars/` (user data — mount separately)
- `data/student_inputs/`, `data/student_results/`, `data/student_inputs.csv` (runtime data — mount separately)
- `reports/` (generated output — mount separately)
