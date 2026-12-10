import pandas as pd
import numpy as np
from pathlib import Path

rng = np.random.default_rng(123)

data_folder = Path(__file__).parent

patients = pd.read_csv(data_folder / "patients.csv")

NUM_APPOINTMENTS = 50000

selected = patients.sample(
    n=NUM_APPOINTMENTS,
    replace=True,
    random_state=42
).reset_index(drop=True)

# Appointment scheduling factors

lead_time = rng.integers(
    1, 61, NUM_APPOINTMENTS
)

reminder_sent = rng.choice(
    ["Yes", "No"],
    NUM_APPOINTMENTS,
    p=[0.75, 0.25]
)

appointment_format = rng.choice(
    ["In Person", "Telehealth"],
    NUM_APPOINTMENTS,
    p=[0.70, 0.30]
)

previous_no_shows = rng.poisson(
    0.8, NUM_APPOINTMENTS
)

appointment_hour = rng.integers(
    8, 18, NUM_APPOINTMENTS
)

scheduling_delay = rng.integers(
    0, 15, NUM_APPOINTMENTS
)

# Simulated baseline probability

risk = np.full(NUM_APPOINTMENTS, 0.05)

# Transportation barriers for in-person visits

transportation_risk = selected[
    "transportation_access"
].map({
    "Reliable": 0.00,
    "Limited": 0.10,
    "None": 0.22
}).to_numpy()

risk += np.where(
    appointment_format == "In Person",
    transportation_risk,
    0
)

# Longer scheduling lead times

risk += np.where(
    lead_time > 30, 0.07, 0
)

# Appointment reminders

risk += np.where(
    reminder_sent == "No", 0.06, 0
)

# Simulated prior attendance history

risk += np.minimum(
    previous_no_shows * 0.035,
    0.20
)

# Early appointments

risk += np.where(
    appointment_hour < 10, 0.025, 0
)

# Scheduling delays

risk += np.where(
    scheduling_delay > 7, 0.04, 0
)

# Keep probabilities within valid limits

risk = np.clip(risk, 0.02, 0.75)

random_values = rng.random(
    NUM_APPOINTMENTS
)

status = np.where(
    random_values < risk,
    "No Show",
    np.where(
        random_values < risk + 0.10,
        "Cancelled",
        "Completed"
    )
)

# Generate appointment records

appointments = pd.DataFrame({

    "appointment_id": range(
        1, NUM_APPOINTMENTS + 1
    ),

    "patient_id": selected["patient_id"],

    "appointment_date": pd.Timestamp(
        "2025-01-01"
    ) + pd.to_timedelta(
        rng.integers(
            0, 365, NUM_APPOINTMENTS
        ),
        unit="D"
    ),

    "service_type": selected["service_type"],

    "provider_id": rng.integers(
        1, 101, NUM_APPOINTMENTS
    ),

    "duration_minutes": rng.choice(
        [15, 30, 45, 60],
        NUM_APPOINTMENTS
    ),

    "appointment_status": status,

    "service_cost": rng.integers(
        50, 301, NUM_APPOINTMENTS
    ),

    "lead_time_days": lead_time,

    "reminder_sent": reminder_sent,

    "appointment_format": appointment_format,

    "previous_no_shows": previous_no_shows,

    "appointment_hour": appointment_hour,

    "scheduling_delay_days": scheduling_delay
})

appointments.to_csv(
    data_folder / "appointments.csv",
    index=False
)

print("=" * 50)
print("CareEquations: Advanced Dataset Generated")
print("=" * 50)

print(f"Total appointments: {len(appointments):,}")

print("\nAppointment outcomes:")

print(
    appointments[
        "appointment_status"
    ].value_counts()
)

print("\nNo-show rate:")

print(
    f"{(appointments['appointment_status'] == 'No Show').mean():.2%}"
)

print("\nDataset dimensions:")

print(appointments.shape)

print("\nDataset successfully saved.")
