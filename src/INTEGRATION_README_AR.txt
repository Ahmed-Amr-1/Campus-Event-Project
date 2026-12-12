CSAI203 - CampusHub merged (phase 4/complate + New folder)

BASE: phase 4/complate from phase 4(2).zip.
ADDED: club creation, event submission, admin approvals from New folder (2).zip.

IMPORTANT: This is a SOURCE MERGE, not a verified live integration. No MySQL server
or installed Flask dependencies were available for a real end-to-end test.

1) Back up your existing MySQL database, if any.
2) Use your existing campus_hub database. Do NOT run New folder/schema.sql.
3) If this is a new database, import deployment/schema.sql FIRST, then
   deployment/seed.sql. These original scripts contain DROP TABLE statements:
   NEVER run them over a database holding real data.
4) Open MySQL Workbench, select campus_hub and run
   deployment/migration_add_clubs_and_approvals.sql ONCE.
5) Install dependencies from requirements.txt in your venv.
6) Set CAMPUS_DB_PASSWORD and CAMPUS_SESSION_SECRET environment variables as
   described in README.md. MySQL account and privileges must match models/modelsuser.py.
7) Run from the project root: python src/app.py
8) Register a real user at /register, login at /login.
9) For a test ADMIN account, after registration set its role in MySQL Workbench:
   UPDATE campus_hub.users SET role='admin' WHERE email='your-actual-test-email';
10) Test /clubs/create (authenticated), then /admin/approvals (admin), approve
    club, then /events/create (authenticated), then /admin/approvals approve event,
    then /events and /events/<event_id> to register.

ADDED FILES:
- src/controllers/club_event_controller.py
- src/models/club_event_model.py
- src/repositories/club_event_repository.py
- src/templates/create_club.html
- src/templates/create_event.html
- src/templates/admin_approval.html
- deployment/migration_add_clubs_and_approvals.sql

CHANGED FILES:
- src/app.py adds aya_bp registration (original Flask app remains).
- src/templates/home.html adds links to project features.
- added controller now checks real logged-in user and real database role.
- added repository uses existing campus_hub connection and event_id/start_date.

KNOWN: Bootstrap CSS in the 3 new screens differs from existing custom CSS.
Other features in the original base were not modified. Test complete flows on
YOUR MySQL deployment before submitting.
