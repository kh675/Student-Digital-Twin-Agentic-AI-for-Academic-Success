# Cleanup Notes

This cleanup keeps the project focused on the working Student Digital Twin app.

## Kept

- `ai/`: AI models, embeddings, recommendations, and pipeline code.
- `data/datasets/`: source datasets and important CSV files.
- `backend/`: FastAPI backend.
- `frontend/`: Streamlit and ASP.NET MVC frontends.
- `security/`: authentication and security helpers/docs.
- `scripts/`: setup, email, database, and maintenance scripts.
- `.postgres/`: local PostgreSQL storage, ignored by git.
- `.env`: local secrets, ignored by git.

## Organized

- Setup documentation moved to `docs/setup/`.
- Old verification reports moved to `docs/archive/old_verification/`.
- One-off maintenance scripts moved to `scripts/maintenance/`.
- PDF generator moved to `backend/api/utils/pdf_report_generator.py`.

## Removed

- Old root test scripts.
- Python `__pycache__` folders.
- MVC `bin/` and `obj/` build artifacts.
- Runtime logs in `.run_logs/`.
- Temporary chart files.
- Old generated student JSON outputs.
- Old generated PDF reports.
- Old generated `data/student_inputs.csv`.

## Database Cleanup

The PostgreSQL `users` table was kept. The generated/student-output tables were cleaned:

- `student_inputs`
- `student_results`
- `password_reset_tokens`
- `email_verification_codes`

Users can continue logging in. Verification codes can be resent from the app when needed.
