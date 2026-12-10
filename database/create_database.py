import sqlite3
import pandas as pd
from pathlib import Path

# Locate project folders
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = BASE_DIR / "database" / "careequations.db"

# Ensure database directory exists
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

# Load synthetic datasets
patients = pd.read_csv(DATA_DIR / "patients.csv")
appointments = pd.read_csv(DATA_DIR / "appointments.csv")

# Validate required columns
required_patient_columns = {"patient_id"}

required_appointment_columns = {
    "appointment_id",
    "patient_id",
    "appointment_date",
    "appointment_status",
    "service_type",
    "provider_id"
}

if not required_patient_columns.issubset(patients.columns):
    raise ValueError("Missing required patient columns.")

if not required_appointment_columns.issubset(appointments.columns):
    raise ValueError("Missing required appointment columns.")

# Validate unique identifiers
if patients["patient_id"].duplicated().any():
    raise ValueError("Duplicate patient IDs detected.")

if appointments["appointment_id"].duplicated().any():
    raise ValueError("Duplicate appointment IDs detected.")

# Validate patient relationships
if not appointments["patient_id"].isin(patients["patient_id"]).all():
    raise ValueError("Invalid patient references detected.")

# Connect to SQLite database
conn = sqlite3.connect(DB_PATH)

try:

    # Import patient records
    patients.to_sql(
        "patients",
        conn,
        if_exists="replace",
        index=False
    )

    # Import appointments and all predictive variables
    appointments.to_sql(
        "appointments",
        conn,
        if_exists="replace",
        index=False
    )

    # Create indexes for faster queries
    conn.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_patient_id
        ON patients(patient_id)
    """)

    conn.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_appointment_id
        ON appointments(appointment_id)
    """)

    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_appointment_patient
        ON appointments(patient_id)
    """)

    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_appointment_date
        ON appointments(appointment_date)
    """)

    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_appointment_status
        ON appointments(appointment_status)
    """)

    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_service_type
        ON appointments(service_type)
    """)

    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_provider_id
        ON appointments(provider_id)
    """)

    conn.commit()

    # Verify database records
    patient_count = conn.execute(
        "SELECT COUNT(*) FROM patients"
    ).fetchone()[0]

    appointment_count = conn.execute(
        "SELECT COUNT(*) FROM appointments"
    ).fetchone()[0]

    columns = conn.execute(
        "PRAGMA table_info(appointments)"
    ).fetchall()

    print("\nCareEquations Database")
    print("=" * 45)

    print(f"Total patients: {patient_count:,}")
    print(f"Total appointments: {appointment_count:,}")
    print(f"Appointment columns: {len(columns)}")

    print("\nDatabase Variables:")

    for column in columns:
        print(f" - {column[1]}")

    print("\nData validation: PASSED")
    print("Database updated successfully!")

finally:
    conn.close()