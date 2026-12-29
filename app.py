"""Vehicle Service Centre Management System (Streamlit + MySQL)."""
import re
from datetime import date

import mysql.connector
import pandas as pd
import streamlit as st

from db import execute, fetch

# A job can only move forward, one step at a time.
NEXT_STATUS = {"BOOKED": "IN_SERVICE", "IN_SERVICE": "READY", "READY": "DELIVERED"}

JOBS_SQL = """
    SELECT j.job_id, c.full_name, c.phone, v.reg_number, v.model,
           j.problem, j.booked_on, j.status, j.labour_cost, j.parts_cost,
           j.labour_cost + j.parts_cost AS total
    FROM service_jobs j
    JOIN vehicles v  ON j.vehicle_id = v.vehicle_id
    JOIN customers c ON v.customer_id = c.customer_id
    ORDER BY j.job_id DESC
"""


def table(rows):
    if rows:
        st.dataframe(pd.DataFrame(rows), hide_index=True)
    else:
        st.info("No records found.")


def save(sql, values, message):
    """Run a change, then reload the page so every list is up to date."""
    try:
        execute(sql, values)
    except mysql.connector.IntegrityError as error:
        if error.errno == 1062:
            st.error("This phone or registration number already exists.")
        elif error.errno == 1451:
            st.error("Cannot delete: other records are linked to this one.")
        else:
            st.error(str(error))
        return
    st.session_state["message"] = message
    st.rerun()


def dashboard():
    st.header("Dashboard")
    counts = fetch("""
        SELECT
          (SELECT COUNT(*) FROM customers) AS customers,
          (SELECT COUNT(*) FROM vehicles) AS vehicles,
          (SELECT COUNT(*) FROM service_jobs
            WHERE status <> 'DELIVERED') AS open_jobs,
          (SELECT COALESCE(SUM(labour_cost + parts_cost), 0)
             FROM service_jobs WHERE status = 'DELIVERED') AS revenue
    """)[0]
    a, b, c, d = st.columns(4)
    a.metric("Customers", counts["customers"])
    b.metric("Vehicles", counts["vehicles"])
    c.metric("Open jobs", counts["open_jobs"])
    d.metric("Revenue (₹)", f"{counts['revenue']:,.0f}")

    st.subheader("Jobs by status")
    rows = fetch("SELECT status, COUNT(*) AS jobs FROM service_jobs GROUP BY status")
    if rows:
        st.bar_chart(pd.DataFrame(rows), x="status", y="jobs")

    st.subheader("Revenue by vehicle type")
    table(fetch("""
        SELECT v.vehicle_type, SUM(j.labour_cost + j.parts_cost) AS revenue
        FROM service_jobs j
        JOIN vehicles v ON j.vehicle_id = v.vehicle_id
        WHERE j.status = 'DELIVERED'
        GROUP BY v.vehicle_type
    """))


def customers_page():
    st.header("Customers")
    rows = fetch("SELECT * FROM customers ORDER BY full_name")
    table(rows)

    with st.expander("Add customer"):
        with st.form("add_customer"):
            name = st.text_input("Full name")
            phone = st.text_input("Phone (10 digits)")
            city = st.text_input("City")
            if st.form_submit_button("Add customer"):
                if not name.strip() or not city.strip():
                    st.warning("Name and city are required.")
                elif not re.fullmatch(r"[0-9]{10}", phone):
                    st.warning("Phone must be exactly 10 digits.")
                else:
                    save("INSERT INTO customers (full_name, phone, city) "
                         "VALUES (%s, %s, %s)",
                         (name.strip(), phone, city.strip()), "Customer added.")

    if not rows:
        return
    labels = {r["customer_id"]: f"{r['full_name']} ({r['phone']})" for r in rows}
    with st.expander("Edit or delete customer"):
        cid = st.selectbox("Customer", list(labels), format_func=labels.get)
        current = next(r for r in rows if r["customer_id"] == cid)
        name = st.text_input("Name", current["full_name"], key=f"name{cid}")
        city = st.text_input("City", current["city"], key=f"city{cid}")
        left, right = st.columns(2)
        if left.button("Save changes"):
            if not name.strip() or not city.strip():
                st.warning("Name and city are required.")
            else:
                save("UPDATE customers SET full_name=%s, city=%s "
                     "WHERE customer_id=%s",
                     (name.strip(), city.strip(), cid), "Customer updated.")
        if right.button("Delete customer"):
            save("DELETE FROM customers WHERE customer_id=%s", (cid,),
                 "Customer deleted.")


def vehicles_page():
    st.header("Vehicles")
    rows = fetch("""
        SELECT v.vehicle_id, v.reg_number, v.model, v.vehicle_type, c.full_name
        FROM vehicles v
        JOIN customers c ON v.customer_id = c.customer_id
        ORDER BY v.reg_number
    """)
    table(rows)

    owners = {r["customer_id"]: f"{r['full_name']} ({r['phone']})"
              for r in fetch("SELECT * FROM customers ORDER BY full_name")}
    with st.expander("Add vehicle"):
        if not owners:
            st.info("Add a customer first.")
        else:
            with st.form("add_vehicle"):
                owner = st.selectbox("Owner", list(owners), format_func=owners.get)
                reg = st.text_input("Registration number")
                model = st.text_input("Model")
                kind = st.selectbox("Type", ["BIKE", "SCOOTER", "CAR"])
                if st.form_submit_button("Add vehicle"):
                    reg = reg.replace(" ", "").upper()
                    if not reg or not model.strip():
                        st.warning("Registration number and model are required.")
                    elif len(reg) > 15:
                        st.warning("Registration number is too long.")
                    else:
                        save("INSERT INTO vehicles (customer_id, reg_number, "
                             "model, vehicle_type) VALUES (%s, %s, %s, %s)",
                             (owner, reg, model.strip(), kind), "Vehicle added.")

    if rows:
        labels = {r["vehicle_id"]: r["reg_number"] for r in rows}
        with st.expander("Delete vehicle"):
            vid = st.selectbox("Vehicle", list(labels), format_func=labels.get)
            if st.button("Delete vehicle"):
                save("DELETE FROM vehicles WHERE vehicle_id=%s", (vid,),
                     "Vehicle deleted.")


def jobs_page():
    st.header("Service jobs")
    jobs = fetch(JOBS_SQL)
    search = st.text_input("Search by registration number or customer name")
    shown = [j for j in jobs
             if search.lower() in f"{j['reg_number']} {j['full_name']}".lower()]
    table(shown)
    if shown:
        st.download_button("Download CSV", pd.DataFrame(shown).to_csv(index=False),
                           "service_jobs.csv", "text/csv")

    vehicles = {r["vehicle_id"]: f"{r['reg_number']} - {r['model']}"
                for r in fetch("SELECT * FROM vehicles ORDER BY reg_number")}
    with st.expander("Book a service"):
        if not vehicles:
            st.info("Add a vehicle first.")
        else:
            with st.form("book"):
                vid = st.selectbox("Vehicle", list(vehicles),
                                   format_func=vehicles.get)
                problem = st.text_area("Problem", max_chars=250)
                booked = st.date_input("Booking date", date.today())
                if st.form_submit_button("Book service"):
                    if not problem.strip():
                        st.warning("Describe the problem.")
                    else:
                        save("INSERT INTO service_jobs (vehicle_id, problem, "
                             "booked_on) VALUES (%s, %s, %s)",
                             (vid, problem.strip(), booked), "Service booked.")

    if not jobs:
        return
    labels = {j["job_id"]: f"Job {j['job_id']} - {j['reg_number']} ({j['status']})"
              for j in jobs}
    with st.expander("Update or delete a job"):
        jid = st.selectbox("Job", list(labels), format_func=labels.get)
        job = next(j for j in jobs if j["job_id"] == jid)
        status = job["status"]
        choices = [status] + ([NEXT_STATUS[status]] if status in NEXT_STATUS else [])
        new_status = st.selectbox("Status", choices, key=f"status{jid}{status}")
        labour = st.number_input("Labour cost (₹)", 0.0, 1000000.0,
                                 float(job["labour_cost"]), key=f"labour{jid}")
        parts = st.number_input("Parts cost (₹)", 0.0, 1000000.0,
                                float(job["parts_cost"]), key=f"parts{jid}")
        st.write(f"**Bill total: ₹{labour + parts:,.2f}**")
        left, right = st.columns(2)
        if left.button("Save job"):
            save("UPDATE service_jobs SET status=%s, labour_cost=%s, "
                 "parts_cost=%s WHERE job_id=%s",
                 (new_status, labour, parts, jid), "Job updated.")
        if right.button("Delete job"):
            save("DELETE FROM service_jobs WHERE job_id=%s", (jid,), "Job deleted.")


st.set_page_config(page_title="Vehicle Service Centre", page_icon="🔧", layout="wide")
st.title("🔧 Vehicle Service Centre")

if "message" in st.session_state:
    st.success(st.session_state.pop("message"))

PAGES = {"Dashboard": dashboard, "Customers": customers_page,
         "Vehicles": vehicles_page, "Service jobs": jobs_page}
choice = st.sidebar.radio("Menu", list(PAGES))
try:
    PAGES[choice]()
except mysql.connector.Error as error:
    st.error(f"Database error: {error}")
