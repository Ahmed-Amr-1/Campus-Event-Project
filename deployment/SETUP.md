# Campus Hub | Team 05

## Start a private Windows demo
Install Python 3.12 or 3.14 with the Windows py launcher and MySQL Server 8.0. Run the following commands from the project root. Extract the archive before running Start-Demo.cmd. The first launch downloads packages into .venv. The demo finds mysqld on PATH or in the MySQL 8.0 installation folder. No Workbench configuration or real database password is needed. Stop with Ctrl+C. The database is temporary and changes disappear on exit.

For a manual start, install requirements.txt and run python deployment/demo.py. Run python deployment/demo.py --check to test all three demo logins without opening a browser. Use the random password printed in the console with student@zewailcity.edu.eg, manager@zewailcity.edu.eg and admin@zewailcity.edu.eg. Use different browser profiles or log out between roles.

1. Student / My tickets / Lab check-in / Save ticket. This event started one hour ago.
2. Manager / Manage events / Lab check-in / Attendance and completion. Upload the saved PNG. Try again to confirm rejection. Finish the event.
3. Student / Feedback. Add a rating and review. Open Events and register for Python Workshop to try a new ticket.
4. Admin / Manage clubs / Assign manager. Enter a registered email and upload a PNG or JPEG. An assigned manager can publish events for the approved club.
5. Admin / Approvals. Approve events and allocate club funds before expenses. Managers can download attendance and expense CSVs for their assigned clubs.

## Persistent deployment
Use a new database. Do not run the schema against existing team data. For Docker Compose create .env from .env.example with three separate random credentials. Run docker compose up --build, then docker compose exec web python admin_setup.py once to create a new admin. Browse http://127.0.0.1:5000. Use separate project names and volumes for each version. The database initializes only on the first start of an empty volume. Docker is configured but unverified on the authoring machine.

For local development install requirements.txt. Have a database administrator create campus_hub, apply deployment/schema.sql then deployment/seed.sql, and grant campus_app read/write access. Export CAMPUS_DB_PASSWORD, CAMPUS_SESSION_SECRET and CAMPUS_DB_NAME. Optional CAMPUS_DB_HOST and CAMPUS_DB_PORT default to 127.0.0.1 and 3306. Run python src/admin_setup.py then python src/app.py. A .env file alone is for Compose. Never commit credentials. Configure CAMPUS_PUBLIC_URL with your trusted HTTPS URL and CAMPUS_MAIL_HOST, CAMPUS_MAIL_USER, CAMPUS_MAIL_PASSWORD, CAMPUS_MAIL_PORT (implicit TLS, default 465) for real password recovery. Mail is disabled in the temporary demo.

## Verification
Install requirements-dev.txt. Run python -m pytest tests. For full integration use a new empty campus_hub_test database, a dedicated campus_app account with schema privileges only there and CAMPUS_INTEGRATION=1. Export CAMPUS_DB_NAME=campus_hub_test and the two secrets noted above. The test creates and populates tables. Use a fresh test database on each run. Never supply production credentials.

python -m pytest tests --cov=src/controllers --cov=src/repositories --cov-report=term-missing

See [local tests](../docs/local-tests.txt) for local results. CI starts a separate MySQL service. Live SMTP, GitHub Actions, Docker runtime, browser performance, sustained availability and concurrency require independent verification. This is a working reference for team study and review. Follow the course policy on independent implementation and authorship.
