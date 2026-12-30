# Expense Tracker — Python Flask

A beginner-friendly full-stack personal finance application. Record income and expenses, see monthly totals and category spending, set a budget, and export your transactions.

**[Source repository](https://github.com/chrohitha18/Expense-Tracker)** · **[Original version](https://github.com/chrohitha18/Expense-Tracker/tree/main)**

## Features

- Account registration and login with hashed passwords, session cookies and CSRF protection.
- Add, edit, delete, search, filter and sort transactions.
- Live monthly totals, balance, category breakdown and budget warnings.
- CSV export and persistent SQLite storage.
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
| Storage | SQLite, parameterized queries, integer paise |
| Lists | Store results of database queries |
| Dictionaries | Group transactions by category and month in one pass, O(n) |
| Linear search | Filter transactions by description/category/type, O(n) |
| Sorting | Python sorted(), O(n log n) worst case |

## Source files

- [app.py](app.py) — Flask routes and account handling
- [database.py](database.py) — SQLite tables and connection
- [operations.py](operations.py) — validation, summaries, search and sort
- [dashboard.html](dashboard.html) — frontend template
- [style.css](style.css) — responsive styling
- [script.js](script.js) — API calls and dashboard interactions
- [test_app.py](test_app.py) — automated API tests

Run tests: `python -m unittest -v`.

## Deployment and data

For a Python web service, use build command `pip install -r requirements.txt` and start command `gunicorn 'app:create_app()'`. Set a long random `SECRET_KEY`, `HTTPS_ONLY=1` and `EXPENSE_DATA_DIR` to a writable **persistent disk**, not ephemeral storage. Health check: `/api/health`. See [Render](https://render.com/) for hosting. A live Flask URL has not yet been verified.

This branch uses a separate database at `instance/expense.sqlite` by default. Back up that directory for persistence. Do not point this version at the original Node application's database: legacy account passwords and transaction records require a separately tested migration. The original branch and deployment are preserved intentionally. This is a portfolio project, not a banking platform; production deployment needs rate limiting, HTTPS, monitoring and backups.

The legacy Node and React folders remain in the branch for review, but are not used by Flask.
