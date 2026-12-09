# Hospital Shift Scheduler (HHS)

A full-stack web application built with Django and JavaScript to automate hospital staff shift scheduling, manage monthly rosters, and facilitate peer-to-peer shift exchanges.

**Tech Stack:** Python · Django · JavaScript · HTML5 · CSS3 · SQLite

**Live Demo:** [HHS Application](https://hhsscheduler.pythonanywhere.com/)  
**Video Walkthrough:** [Watch the Demo](https://youtu.be/NxuaaMsmBAU)

---
## Demo Credentials

You can explore the Hospital Shift Scheduler using the following demo accounts:

| Username | Password | Role |
|---|---|---|
| `test1` | `aassddff` | Scheduler |
| `test2` | `ffddssaa` | Regular User |

**Note:** These accounts are provided for demonstration purposes only. Please do not use real personal or medical information when exploring the application.
## Overview

Managing hospital staff schedules involves balancing workload distribution, avoiding scheduling conflicts, and accommodating availability changes.

Hospital Shift Scheduler (HHS) addresses these challenges by replacing manual spreadsheet-based coordination with a centralized web application.

The system provides administrators with tools to generate and manage monthly rosters, while medical staff can access their schedules, manage their availability, and coordinate shift exchanges through an integrated workflow.

## Key Features

### Automated Shift Scheduling
- Custom scheduling logic for monthly shift allocation.
- Workload distribution across medical staff.
- Scheduling constraints to help prevent conflicts.

### Interactive Schedule Management
- Dynamic administrative scheduling interface.
- Responsive CSS Grid-based roster visualization.
- Schedule inspection and manual adjustments.
- Schedule filtering and PDF export.

### Shift Exchange Workflow
- Doctors can propose shift exchanges with colleagues.
- Exchange requests can be reviewed and accepted.
- Approved exchanges update the master schedule.

### User Profiles & Availability
- Individual doctor profile management.
- Vacation Mode for managing availability.

### Role-Based Access Control
- Separate administrative and staff permissions.
- Administrative controls for schedule management and user administration.
- Staff access to personal schedules and shift exchange requests.

### Responsive Interface
- Mobile-friendly schedule visualization.
- Responsive layouts for desktop and mobile devices.

## Technology Stack

| Component | Technologies |
|---|---|
| Backend | Python, Django |
| Frontend | HTML5, CSS3, Vanilla JavaScript |
| Database | SQLite |
| Deployment | PythonAnywhere |

## Project Structure

```text
hospital-scheduler/
├── HHS/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── scheduler/
│   ├── models.py
│   ├── views.py
│   ├── templates/
│   └── static/
├── manage.py
├── requirements.txt
└── README.md
```

## Local Setup and Installation

### 1. Clone the repository

```bash
git clone https://github.com/obayda450/hospital-scheduler.git
cd hospital-scheduler
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

**Windows**
```bash
venv\Scripts\activate
```

**macOS / Linux**
```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Apply database migrations

```bash
python manage.py migrate
```

### 5. Start the development server

```bash
python manage.py runserver
```

Open the application at:

http://127.0.0.1:8000/

## Project Context

Developed as a CS50 Web Programming with Python and JavaScript Capstone project.

The project demonstrates practical experience with Django application development, database-driven web applications, scheduling logic, role-based access control, and responsive frontend development.

## Author

**Obayda Husaini**

- GitHub: [@obayda450](https://github.com/obayda450)
