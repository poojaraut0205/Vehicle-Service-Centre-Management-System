# Vehicle Service Centre Management System

A Python, Streamlit and MySQL project to manage customers, their vehicles and service jobs.

## Features
- Customers: add, view, edit, delete
- Vehicles: add, view, delete
- Service jobs: book, search, update status and bill, delete, CSV download
- Job status moves forward one step: BOOKED > IN_SERVICE > READY > DELIVERED
- Dashboard: counts, revenue, jobs-by-status chart, revenue by vehicle type

## Database design
CUSTOMERS (1) --- (many) VEHICLES (1) --- (many) SERVICE_JOBS

## Files
| File | Purpose |
|---|---|
| app.py | Screens and validation |
| db.py | MySQL connection, commit and rollback |
| database.sql | Tables and sample data |
| queries.sql | JOIN, GROUP BY, HAVING and subquery examples |

## How to run (Windows)
1. Install Python 3.10+ and MySQL 8+.
2. Run `database.sql` in MySQL Workbench.
3. In `db.py`, replace `YOUR_MYSQL_PASSWORD` with your MySQL password.
4. In the project folder:
       pip install -r requirements.txt
       python -m streamlit run app.py
