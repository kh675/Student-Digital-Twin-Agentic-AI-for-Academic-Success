# Database Monitoring Notes

The project stores application records in PostgreSQL through SQLAlchemy.

Connection:
- Read the connection string from `.env` using `DATABASE_URL`.
- Do not commit or share database passwords.
- The local database name is `student_digital_twin_db`.

Main tables:
- `users`: registered users and Google/email authentication metadata.
- `student_inputs`: submitted student form payloads as JSONB.
- `student_results`: generated digital twin results, result sections, and PDF paths.
- `password_reset_tokens`: password reset flow records.
- `email_verification_codes`: email verification flow records.

Recommended visual tools:
- pgAdmin: best PostgreSQL-native GUI.
- DBeaver: simple cross-database viewer with JSONB browsing.

One-click local HTML viewer:
- Open `OPEN_DATABASE_RECORDS_VIEWER.bat`.
- It verifies PostgreSQL is running, exports the current records, and opens `DATABASE_RECORDS_VIEWER.html`.
- Run it again whenever you want a fresh snapshot.
- The export is read-only and masks sensitive authentication values by default.

Useful read-only SQL checks:

```sql
select count(*) as users_count from users;
select count(*) as inputs_count from student_inputs;
select count(*) as results_count from student_results;
```

```sql
select id, email, full_name, auth_provider, email_verified, created_at, last_login
from users
order by created_at desc
limit 50;
```

```sql
select si.id, si.user_id, u.email, si.created_at, si.input_data ->> 'student_id' as student_id
from student_inputs si
join users u on u.id = si.user_id
order by si.created_at desc
limit 50;
```

```sql
select sr.id, sr.user_id, u.email, sr.created_at, sr.pdf_path, sr.pdf_url
from student_results sr
join users u on u.id = sr.user_id
order by sr.created_at desc
limit 50;
```

```sql
select sr.id,
       sr.result_data ->> 'student_id' as student_id,
       sr.result_data ->> 'best_track' as best_track,
       sr.created_at
from student_results sr
order by sr.created_at desc
limit 50;
```

Safety:
- Prefer read-only queries for monitoring.
- Back up before manually editing or deleting records.
- Application-generated JSONB fields should normally be changed through the app/API, not direct SQL.
