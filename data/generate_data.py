import pandas as pd
import numpy as np
from pathlib import Path

# Make our synthetic data reproducible
rng = np.random.default_rng(42)

NUM_PATIENTS = 10000

# Generate fictional patient records
patients = pd.DataFrame({
    "patient_id": range(1, NUM_PATIENTS + 1),

    "age": rng.integers(18, 86, NUM_PATIENTS),

    "service_type": rng.choice(
        [
            "Case Management",
            "Individual Therapy",
            "Group Therapy",
            "Medication Management",
            "Psychiatric Evaluation"
        ],
        NUM_PATIENTS
    ),

    "insurance_type": rng.choice(
        ["Medicaid", "Medicare", "Private", "Uninsured"],
        NUM_PATIENTS
    ),

    "referral_source": rng.choice(
        ["Hospital", "Self Referral", "Community Agency",
         "Primary Care", "Court"],
        NUM_PATIENTS
    ),

    "patient_status": rng.choice(
        ["Active", "Discharged", "Waitlisted"],
        NUM_PATIENTS,
        p=[0.70, 0.20, 0.10]
    ),

    "transportation_access": rng.choice(
        ["Reliable", "Limited", "None"],
        NUM_PATIENTS,
        p=[0.65, 0.25, 0.10]
    )
})

# Save the dataset
output_path = Path(__file__).parent / "patients.csv"

patients.to_csv(output_path, index=False)

print("CareEquations: Dataset created successfully!")
print(f"Total patient records: {len(patients)}")
print(patients.head())
