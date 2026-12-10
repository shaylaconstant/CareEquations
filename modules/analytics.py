import sqlite3
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "careequations.db"


def run_query(query):
    with sqlite3.connect(DB_PATH) as conn:
        return pd.read_sql_query(query, conn)


def get_overview():
    return run_query("""
        SELECT
            COUNT(*) AS total_appointments,
            COUNT(DISTINCT patient_id) AS patients_served,
            SUM(CASE WHEN appointment_status = 'Completed'
                THEN 1 ELSE 0 END) AS completed,
            SUM(CASE WHEN appointment_status = 'No Show'
                THEN 1 ELSE 0 END) AS no_shows,
            SUM(CASE WHEN appointment_status = 'Cancelled'
                THEN 1 ELSE 0 END) AS cancelled,
            ROUND(
                100.0 * SUM(CASE
                    WHEN appointment_status = 'Completed'
                    THEN 1 ELSE 0 END) / COUNT(*), 2
            ) AS attendance_rate
        FROM appointments
    """)


def get_monthly_trends():
    return run_query("""
        SELECT
            strftime('%Y-%m', appointment_date) AS month,
            COUNT(*) AS total_appointments,
            SUM(CASE WHEN appointment_status = 'Completed'
                THEN 1 ELSE 0 END) AS completed,
            SUM(CASE WHEN appointment_status = 'No Show'
                THEN 1 ELSE 0 END) AS no_shows
        FROM appointments
        GROUP BY month
        ORDER BY month
    """)


def get_service_performance():
    return run_query("""
        SELECT
            service_type,
            COUNT(*) AS total_appointments,
            ROUND(
                100.0 * SUM(CASE
                    WHEN appointment_status = 'Completed'
                    THEN 1 ELSE 0 END) / COUNT(*), 2
            ) AS attendance_rate
        FROM appointments
        GROUP BY service_type
        ORDER BY total_appointments DESC
    """)


def get_transportation_impact():
    return run_query("""
        SELECT
            p.transportation_access,
            COUNT(*) AS total_appointments,
            ROUND(
                100.0 * SUM(CASE
                    WHEN a.appointment_status = 'No Show'
                    THEN 1 ELSE 0 END) / COUNT(*), 2
            ) AS no_show_rate
        FROM appointments a
        JOIN patients p
            ON a.patient_id = p.patient_id
        GROUP BY p.transportation_access
        ORDER BY no_show_rate DESC
    """)


if __name__ == "__main__":
    print("EXECUTIVE OVERVIEW")
    print(get_overview().to_string(index=False))

    print("\nMONTHLY TRENDS")
    print(get_monthly_trends().to_string(index=False))

    print("\nSERVICE PERFORMANCE")
    print(get_service_performance().to_string(index=False))

    print("\nTRANSPORTATION IMPACT")
    print(get_transportation_impact().to_string(index=False))
