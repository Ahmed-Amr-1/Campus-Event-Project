# Campus Event & Student Club Hub

CSAI 203 · Team 05 · Bonus

Students find events, register, save QR tickets and review events they attended.
Club managers publish events, record attendance and track spending.
Administrators approve events and manage club funds.

The bonus adds notification filters, favorites, a waiting list, expense categories and budget alerts.

## Team

| Member | University ID |
|---|---|
| Ahmed Amr | 202510874 |
| Aya Selim | 202202258 |
| Hamza Sami | 202511963 |
| Seif Soltan | 202511598 |

## Try the demo

1. Install Python 3.12 or 3.14 and MySQL Server 8.0. Extract the ZIP.
2. On Windows open **Start-Demo.cmd**. The first run needs internet to install the packages.
3. Use the test email addresses and temporary password shown in the terminal. Keep it open.
4. As student, open **My tickets**, choose **Lab check-in** and save the ticket.
5. As manager, open **Manage events**, choose **Attendance and completion** and upload the PNG. Try the same ticket again.
6. Finish the event. Log in as the student and submit feedback. As admin, open **Reports** to export attendance.

The demo starts a private MySQL instance. Data disappears when the demo stops.
For manual startup from the project root, use a virtual environment and run the following commands.

```text
python -m pip install -r requirements.txt
python deployment/demo.py
```

## Project layout

- [Source](src/) contains Flask routes, models, services, repositories and templates.
- [Tests](tests/) include unit tests and an end-to-end workflow.
- [Setup](deployment/SETUP.md) explains the database, local demo, email and Docker.
- [Database schema](deployment/schema.sql) and [sample data](deployment/seed.sql) are for a new database.

## Documents

- [Bonus report](docs/CSAI203_BonusReport_Team05_202510874.pdf)
- [Requirements v2](docs/CSAI203_SRS_v2_Team05_202510874.pdf)
- [Design v2](docs/CSAI203_Design_v2_Team05_202510874.pdf)
- [Local test results](docs/local-tests.txt)
- [Course topics and code examples](docs/CourseGuide.md)

## Tests

Install requirements-dev.txt and run `python -m pytest tests`. The database workflow is skipped unless you follow [the test setup](deployment/SETUP.md) with a fresh, empty campus_hub_test database.
The local test report covers the full run. It does not establish a hosted CI result.
