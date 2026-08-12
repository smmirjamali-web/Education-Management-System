# Education Management System

A Django REST Framework backend for managing schools, academic terms, classes, teacher reports, and salary calculations.

## Features

- Authentication & Authorization (Phase 1)
- Role-Based Access Control - Teacher, Education Officer, Finance Officer (Phase 1)
- School Management (Phase 2)
- Academic Term Management - Regular & Summer (Phase 2)
- Class Management - 60, 90, 120 minutes limit (Phase 2)
- Teacher Class Assignment with Overlap Prevention (Phase 2)
- Teacher Session Reports
- Teacher Salary Calculation

## Tech Stack

- Python
- Django
- Django REST Framework
- PostgreSQL / SQLite
- drf-spectacular (Swagger)
- django-filter

## Project Status

✅ Phase 1 - Completed  
✅ Phase 2 - Completed  
🚧 Phase 3 - In Progress  
🚧 Phase 4 - Pending  

### Phase 2 Summary (What was built this week)
- Created School, AcademicTerm, Class, and TeacherClassAssignment models & APIs.
- Implemented logic to prevent overlapping teacher assignments for a single class.
- Restricted class visibility so teachers can only view their own assigned classes.
- Added session duration validation (only 60, 90, or 120 minutes allowed).
- Added filter/search support for classes and detailed teacher profiles in class responses.

## Installation

```bash
git clone <repository-url>
cd Education-Management-System

python -m venv .venv

source .venv/bin/activate

pip install -r requirements.txt
Run
Bash
python manage.py migrate
python manage.py runserver
User setup and sample data
This project does not support public sign-up. All users are created by the system administrator.

Create a new user with a selected role:

Bash
python manage.py create_user --username=teacher1 --password=<password> --role=teacher --phone=09121234567 --emergency_phone=09121230001
Create default sample data for initial evaluation (Schools, Terms, Classes, Users):

Bash
python manage.py seed_data
Database: PostgreSQL (psql)

To use PostgreSQL locally, set these environment variables in your .env (example):

Code snippet
DB_ENGINE=django.db.backends.postgresql
DB_NAME=education_management
DB_USER=postgres
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=5432
Make sure a PostgreSQL server is running and the database/user exist (or create them). Then run:

Bash
python manage.py migrate
python manage.py seed_data
python manage.py runserver
If you prefer SQLite for quick local testing, keep DB_ENGINE=django.db.backends.sqlite3 and DB_NAME=db.sqlite3 in .env.

Swagger API Documentation
Interactive API Documentation is available at:

Plaintext
[http://127.0.0.1:8000/api/docs/swagger/](http://127.0.0.1:8000/api/docs/swagger/)
Tests
Run all unit tests and API boundary tests for Phase 1 and Phase 2:

Bash
python manage.py test
Limitations & Known Shortcuts
Public sign-up is disabled by design; users are managed strictly via admin or management commands.

Entities utilize soft-deletion to preserve historical integrity.

Teacher assignments strictly enforce non-overlapping date ranges per class.

License
This project is developed as the final project of the Python Django Bootcamp.