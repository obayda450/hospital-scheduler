# Hospital Shift Scheduler (HHS)

A full-stack web application built with Django and JavaScript to streamline medical staff shift scheduling, automate roster distribution, and manage peer-to-peer shift swaps in hospital departments.

🔗 **Live Demo:** [Add your PythonAnywhere URL here]  
🎥 **Video Walkthrough:** [Add your YouTube/Demo link here]

---

## 📋 Overview

Coordinating shifts for a cohort of medical doctors involves balancing complex constraints, preventing scheduling conflicts, and handling last-minute availability changes. **Hospital Shift Scheduler (HHS)** replaces manual spreadsheet coordination with an interactive, role-based web platform where administrators can generate and adjust schedules while doctors can view rosters and trade shifts seamlessly.

---

## ✨ Key Features

- **Custom Scheduling Engine:** Automates monthly shift allocation across multiple doctors while enforcing scheduling rules and fairness constraints.
- **Interactive Grid Interface:** Dynamic administrative schedule view built with responsive CSS Grid, allowing real-time inspection and adjustments across desktop and mobile devices.
- **Peer-to-Peer Shift Trading:** Enables doctors to propose, review, and accept shift swaps with colleagues, automatically updating the master roster upon approval.
- **Role-Based Access Control (RBAC):** Distinct permission tiers separating department administrators (schedule generation, override controls, user management) from medical staff (personal schedule views, swap requests).
- **Mobile-Responsive Design:** Optimized schedule tables and navigation for doctors checking shifts on the go.

---

## 🛠️ Tech Stack

- **Backend:** Python, Django
- **Frontend:** HTML5, CSS3 (Responsive CSS Grid), Vanilla JavaScript
- **Database:** SQLite
- **Deployment:** PythonAnywhere

---

## 📂 Project Structure

```text
hospital-scheduler/
├── HHS/                # Main Django project configuration and settings
├── scheduler/          # Core application (models, scheduling logic, views, templates, static assets)
├── manage.py           # Django CLI utility
└── requirements.txt    # Python dependencies

🚀 Local Setup & Installation
Clone the repository:

Bash
git clone [https://github.com/obayda450/hospital-scheduler.git](https://github.com/obayda450/hospital-scheduler.git)
cd hospital-scheduler
Create and activate a virtual environment:

Bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
Install dependencies:

Bash
pip install -r requirements.txt
Apply database migrations and run the server:

Bash
python manage.py migrate
python manage.py runserver
Open http://127.0.0.1:8000/ in your browser.


