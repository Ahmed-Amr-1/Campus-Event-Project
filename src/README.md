
# Campus Event & Student Club Hub

CSAI 203 - Introduction to Software Engineering  
Fall 2026 - Phase 4

## Team Members

- Ahmed Amr - 202510874
- Seif Soltan - 202511598
- Hamza Sami - 202511963
- Aya Selim - 202202258

## Project Description

Campus Event & Student Club Hub is a web application
designed to help Zewail City students discover and
register for campus events.

The application uses the Model-View-Controller (MVC)
architecture with Flask and MySQL.

## Technologies Used

- Python
- Flask
- HTML and CSS
- MySQL
- Git and GitHub

## Implemented Features

- User registration and login
- User profile management
- Event dashboard
- Search events by name
- Filter events by date range
- Filter events by club category
- View event details
- Register for events
- Cancel event registration

## Project Structure

- app.py: Main Flask application
- controllers/: Flask routes and request handling
- models/: Application models and event queries
- repositories/: Database operations
- templates/: HTML pages
- static/: CSS files
- deployment/: Database schema and sample data
- requirements.txt: Python dependencies

## Installation

### 1. Prerequisites

Install Python and MySQL Server.

### 2. Install Dependencies

Open PowerShell inside the project folder.

Create a virtual environment:

    py -m venv .venv

Install the required packages:

    & ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt

### 3. Database Setup

Open MySQL Workbench.

Run the following files in this order:

1. deployment/schema.sql
2. deployment/seed.sql

Important: Run schema.sql on a fresh database.
It contains DROP TABLE statements.

Create a MySQL account named campus_app with access
to the campus_hub database.

### 4. Configure Environment Variables

Open PowerShell inside the project folder.

Enter the MySQL account password:

    $secure = Read-Host "MySQL password" -AsSecureString

Set the database password variable:

    $env:CAMPUS_DB_PASSWORD = [System.Net.NetworkCredential]::new("", $secure).Password

Generate a Flask session secret:

    $env:CAMPUS_SESSION_SECRET = & ".\.venv\Scripts\python.exe" -c "import secrets; print(secrets.token_hex(32))"

### 5. Run the Application

    & ".\.venv\Scripts\python.exe" .\src\app.py

Open the application in your browser:

http://127.0.0.1:5000

## Main Pages

- /login - User login
- /register - Create an account
- /profile - User profile
- /events - Event dashboard and search
- /events/2 - Example event details

Event IDs may differ between databases.

## Testing

The application supports manual testing of account
authentication, event browsing, filtering, event
registration, and registration cancellation.

## Notes

- MySQL must be running before starting the application.
- Database credentials must not be committed to GitHub.
- The Flask server is intended for local development.
