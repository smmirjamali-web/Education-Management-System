Markdown
# Education Management System

A Django REST Framework backend for managing schools, academic terms, classes, teachers, teacher session reports, and payroll management.

## Features

- Authentication & Authorization
- Role-Based Access Control
- School Management
- Academic Term Management
- Class Management
- Teacher Class Assignment with Overlap Prevention
- Teacher Session Reports & Attendance Tracking
- Teacher Monthly Payroll & Hourly Rates

## Phase 1 – Foundation & User Management

Phase 1 has been completed.

Implemented features:

- Authentication & Authorization
- Role-Based Access Control
- Teacher, Education Officer, and Finance Officer roles
- User management
- Soft deletion
- JWT authentication

## Phase 2 – School Management

Phase 2 has been completed.

Implemented features:

- School management
- Academic term management
- Regular and summer academic terms
- Class management
- Session duration validation
- Teacher class assignments
- Teacher assignment overlap prevention
- Teacher access restricted to assigned classes
- Filtering and search support
- Detailed teacher information in class responses[cite: 8]

## Phase 3 – Session Reporting[cite: 8]

Phase 3 has been completed[cite: 8].

Implemented features[cite: 8]:

- Class session management[cite: 8]
- Teacher session reports[cite: 8]
- Teacher can create reports only for their assigned classes[cite: 8]
- 48-hour report submission deadline[cite: 8]
- Automatic late-report detection[cite: 8]
- Report lifecycle[cite: 8]:
  - Draft[cite: 8]
  - Submitted[cite: 8]
  - Approved[cite: 8]
  - Rejected[cite: 8]
- Education Officer can approve or reject submitted reports[cite: 8]
- Rejection requires a reason[cite: 8]
- Rejected reports can be edited and resubmitted by the teacher[cite: 8]
- Report filtering by[cite: 8]:
  - School[cite: 8]
  - Class[cite: 8]
  - Teacher[cite: 8]
  - Date range[cite: 8]
  - Status[cite: 8]
  - Late status[cite: 8]

## Phase 4 – Teacher Payroll & Advanced Features[cite: 8]

Phase 4 has been completed[cite: 8].

Implemented features[cite: 8]:

- Teacher hourly rate management[cite: 8]
- Teacher monthly payroll calculation and processing[cite: 8]
- Present students count tracking in session reports[cite: 8]
- Expanded API endpoints and permissions for advanced operations[cite: 8]
- Frontend templates and static asset integration[cite: 8]

## Tech Stack[cite: 8]

- Python[cite: 8]
- Django[cite: 8]
- Django REST Framework[cite: 8]
- PostgreSQL[cite: 8]
- django-filter[cite: 8]
- SimpleJWT[cite: 8]
- drf-spectacular[cite: 8]
- Docker & Docker Compose

## Project Status[cite: 8]

- ✅ Phase 1 – Completed[cite: 8]
- ✅ Phase 2 – Completed[cite: 8]
- ✅ Phase 3 – Completed[cite: 8]
- ✅ Phase 4 – Completed[cite: 8]

## Installation & Running

### Running with Docker (Recommended)

1. Clone the repository and navigate to the project directory:
   ```bash
   git clone <repository-url>
   cd Education-Management-System
Copy the environment configuration file:

Bash
cp .env.example .env
Build and run the containers:

Bash
docker compose up -d --build
Run database migrations:

Bash
docker compose exec web python manage.py migrate
Seed sample data:

Bash
docker compose exec web python manage.py seed_data
Run tests:

Bash
docker compose exec web pytest
Local Installation
[cite: 8]
Bash
git clone <repository-url>[cite: 8]
cd Education-Management-System[cite: 8]

python -m venv .venv[cite: 8]
source .venv/bin/activate[cite: 8]

pip install -r requirements.txt[cite: 8]
Database Configuration[cite: 8]:

The project uses PostgreSQL[cite: 8].

Create a .env file and configure[cite: 8]:

Code snippet
DB_ENGINE=django.db.backends.postgresql
DB_NAME=education_management
DB_USER=postgres
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=5432
Make sure PostgreSQL is running and the configured database and user exist[cite: 8].

Migrations[cite: 8]:

Bash
python manage.py migrate[cite: 8]
User Setup and Sample Data[cite: 8]:

This project does not support public sign-up. Users are created by the system administrator[cite: 8].

Create a user with a selected role[cite: 8]:

Bash
python manage.py create_user \
  --username=teacher1 \
  --password=<password> \
  --role=teacher \
  --phone=09121234567 \
  --emergency-phone=09121230001
Available roles[cite: 8]:

Teacher[cite: 8]

Education Officer[cite: 8]

Finance Officer[cite: 8]

Load sample data[cite: 8]:

Bash
python manage.py seed_data[cite: 8]
Run[cite: 8]:

Bash
python manage.py runserver[cite: 8]
API Documentation
[cite: 8]
After starting the development server, interactive API documentation is available at[cite: 8]:

Swagger: /api/docs/swagger/

[cite: 8]

ReDoc: /api/docs/redoc/

[cite: 8]

Tests
[cite: 8]
Run the complete test suite[cite: 8]:

Bash
python manage.py test
Or via Docker using pytest:

Bash
docker compose exec web pytest
The test suite covers[cite: 8]:

Role-based access control[cite: 8]

Class session permissions[cite: 8]

Report creation & attendance tracking[cite: 8]

Teacher-class ownership[cite: 8]

48-hour submission rule[cite: 8]

Late report detection[cite: 8]

Report approval & rejection lifecycle[cite: 8]

Teacher payroll and hourly rate calculations[cite: 8]

License
[cite: 8]
This project is developed as the final project of the Python Django Bootcamp[cite: 8].