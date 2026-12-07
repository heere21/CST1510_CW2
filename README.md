# Personal Expense Tracker

A Streamlit application built with Python, `pandas`, `bcrypt`, and SQLite that supports user registration/login, initial CSV data cleaning, an `Expense` model class, full CRUD operations, and a protected dashboard.
git clone [https://github.com/heere21/CST1510_CW2](https://github.com/your-username/your-repo.git)
cd CST1510_CW2
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m streamlit run expense_tracker/app.py
## Setup & Run

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Run automated tests:
   ```bash
   pytest
   ```
3. Run the Streamlit app:
   ```bash
   streamlit run app.py
   ```

## Security & Configuration
- Passwords are salted and hashed with `bcrypt` before storage; plain-text passwords are never stored.
- Database queries use parameterized `?` placeholders and `WHERE` clauses scoped by user.
- Local `.env` files and `*.db` database files are excluded via `.gitignore`.

## Author
Name: Heeresha Nawjee
Student ID: M01125872
GitHub: https://github.com/heere21/CST1510_CW2
