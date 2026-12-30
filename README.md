# Expense Tracker — Python Flask

A beginner-friendly full-stack personal finance application. Record income and expenses, see monthly totals and category spending, set a budget, and export your transactions.

**[Live Expense Tracker](https://expense-tracker-flask-rmxk.onrender.com)** · **[Health check](https://expense-tracker-flask-rmxk.onrender.com/api/health)** · **[Source code](https://github.com/chrohitha18/Expense-Tracker/tree/python-flask)** · [Original version](https://github.com/chrohitha18/Expense-Tracker/tree/main)

## Features

- Account registration and login with hashed passwords, session cookies and CSRF protection.
- Add, edit, delete, search, filter and sort transactions.
- Live monthly totals, balance, category breakdown and budget warnings.
- CSV export and persistent SQLite storage locally or PostgreSQL in the cloud.
- Responsive HTML, CSS and JavaScript dashboard; no Node or npm required for this version.

## Run locally

Install Python 3.10+ and Git, then:

```bash
git clone -b python-flask https://github.com/chrohitha18/Expense-Tracker.git
cd Expense-Tracker
python -m venv .venv
```

Activate the environment: Windows PowerShell: `.venv\Scripts\Activate.ps1`; macOS/Linux: `source .venv/bin/activate`.

```bash
pip install -r requirements.txt
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) while the server is running. Register, then add income and expenses.

## Technology and DSA

| Component | Approach |
| --- | --- |
| Frontend | HTML, CSS, vanilla JavaScript Fetch API |
| Backend | Python, Flask JSON API |
| Storage | SQLite locally, PostgreSQL on Neon in the cloud; parameterized queries, integer paise |
| Lists | Store results of database queries |
| Dictionaries | Group transactions by category and month in one pass, O(n) |
| Linear search | Filter transactions by description/category/type, O(n) |
| Sorting | Python sorted(), O(n log n) worst case |

## Project structure

```text
Expense-Tracker/
├── backend/
│   ├── __init__.py
│   ├── app.py           # Flask routes and authentication
│   ├── database.py      # SQLite / PostgreSQL connections
│   └── operations.py    # Validation, search, sort and summaries
├── frontend/
│   ├── dashboard.html   # HTML template
│   ├── style.css        # Responsive styles
│   └── script.js        # JavaScript and API calls
├── tests/
│   └── test_app.py      # Automated API tests
├── app.py               # Simple run command
├── requirements.txt
├── render.yaml
└── README.md
```

Explore [backend](backend/), [frontend](frontend/) and [tests](tests/).

Run tests: `python -m unittest discover -s tests -v`.

## Deployment and data

The hosted version uses a free Render Python web service and free Neon PostgreSQL database. Free Render instances may take a minute or longer to wake up.

Build: `pip install -r requirements.txt`  
Start: `gunicorn 'app:create_app()'`  
Health check: `/api/health`

For your own deployment, add environment variables `SECRET_KEY` (random secret), `HTTPS_ONLY=1`, and `DATABASE_URL` (private PostgreSQL connection string from Neon). Never commit secrets. Render Free disks are ephemeral; Neon stores transactions independently of the web service. See [Render](https://render.com/) and [Neon](https://neon.com/). Local runs default to SQLite, with no cloud account required.

This branch uses a separate database at `instance/expense.sqlite` by default. Back up that directory for persistence. Do not point this version at the original Node application's database: legacy account passwords and transaction records require a separately tested migration. The original branch and deployment are preserved intentionally. This is a portfolio project, not a banking platform; production deployment needs rate limiting, HTTPS, monitoring and backups.

The original Node and React version remains available on the main branch. The Flask application does not use npm packages.
