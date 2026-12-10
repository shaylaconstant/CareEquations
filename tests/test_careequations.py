
import sqlite3
import pytest
import numpy as np
import pandas as pd

from pathlib import Path

from modules.prediction import (
    load_prediction_data,
    train_prediction_model
)


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "careequations.db"


@pytest.fixture(scope="module")
def prediction_data():
    return load_prediction_data()


@pytest.fixture(scope="module")
def trained_model():
    return train_prediction_model()


# TEST 1: Database exists

def test_database_exists():

    assert DB_PATH.is_file()


# TEST 2: Database connectivity

def test_database_connection():

    with sqlite3.connect(DB_PATH) as conn:

        result = conn.execute(
            "SELECT 1"
        ).fetchone()

    assert result[0] == 1


# TEST 3: Required database tables

def test_database_tables():

    with sqlite3.connect(DB_PATH) as conn:

        tables = pd.read_sql_query("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
        """, conn)

    assert "patients" in tables["name"].values
    assert "appointments" in tables["name"].values


# TEST 4: Patient record count

def test_patient_count():

    with sqlite3.connect(DB_PATH) as conn:

        result = conn.execute(
            "SELECT COUNT(*) FROM patients"
        ).fetchone()

    assert result[0] == 10000


# TEST 5: Appointment record count

def test_appointment_count():

    with sqlite3.connect(DB_PATH) as conn:

        result = conn.execute(
            "SELECT COUNT(*) FROM appointments"
        ).fetchone()

    assert result[0] == 50000


# TEST 6: Unique appointment identifiers

def test_unique_appointment_ids():

    with sqlite3.connect(DB_PATH) as conn:

        result = conn.execute("""
            SELECT
                COUNT(*),
                COUNT(DISTINCT appointment_id)
            FROM appointments
        """).fetchone()

    assert result[0] == result[1]


# TEST 7: Unique patient identifiers

def test_unique_patient_ids():

    with sqlite3.connect(DB_PATH) as conn:

        result = conn.execute("""
            SELECT
                COUNT(*),
                COUNT(DISTINCT patient_id)
            FROM patients
        """).fetchone()

    assert result[0] == result[1]


# TEST 8: Valid appointment outcomes

def test_valid_appointment_status():

    with sqlite3.connect(DB_PATH) as conn:

        data = pd.read_sql_query("""
            SELECT DISTINCT appointment_status
            FROM appointments
        """, conn)

    valid_statuses = {
        "Completed",
        "No Show",
        "Cancelled"
    }

    assert set(
        data["appointment_status"]
    ).issubset(valid_statuses)


# TEST 9: Patient and appointment relationships

def test_patient_relationships():

    with sqlite3.connect(DB_PATH) as conn:

        result = conn.execute("""
            SELECT COUNT(*)
            FROM appointments a
            LEFT JOIN patients p
                ON a.patient_id = p.patient_id
            WHERE p.patient_id IS NULL
        """).fetchone()

    assert result[0] == 0


# TEST 10: Valid service costs

def test_service_costs():

    with sqlite3.connect(DB_PATH) as conn:

        result = conn.execute("""
            SELECT COUNT(*)
            FROM appointments
            WHERE service_cost < 0
                OR service_cost IS NULL
        """).fetchone()

    assert result[0] == 0


# TEST 11: Prediction dataset loads

def test_prediction_dataset(prediction_data):

    assert not prediction_data.empty

    assert "no_show" in prediction_data.columns


# TEST 12: Binary prediction target

def test_prediction_target(prediction_data):

    assert set(
        prediction_data["no_show"].unique()
    ) == {0, 1}


# TEST 13: Cancelled appointments excluded

def test_cancelled_appointments_excluded(
    prediction_data
):

    assert "Cancelled" not in (
        prediction_data["appointment_status"].values
    )


# TEST 14: Machine learning model trains

def test_model_training(trained_model):

    model, metrics, importance, matrix = (
        trained_model
    )

    assert model is not None

    assert metrics["model_name"] in [
        "Logistic Regression",
        "Random Forest",
        "Gradient Boosting"
    ]


# TEST 15: Valid evaluation metrics

def test_model_metrics(trained_model):

    model, metrics, importance, matrix = (
        trained_model
    )

    for metric in [
        "accuracy",
        "precision",
        "recall",
        "f1_score",
        "roc_auc",
        "average_precision"
    ]:

        assert 0 <= metrics[metric] <= 1


# TEST 16: Valid prediction threshold

def test_prediction_threshold(trained_model):

    model, metrics, importance, matrix = (
        trained_model
    )

    assert 0 < metrics["threshold"] < 1


# TEST 17: Confusion matrix dimensions

def test_confusion_matrix(trained_model):

    model, metrics, importance, matrix = (
        trained_model
    )

    assert matrix.shape == (2, 2)

    assert matrix.sum() == metrics["testing_records"]


# TEST 18: Feature importance

def test_feature_importance(trained_model):

    model, metrics, importance, matrix = (
        trained_model
    )

    assert len(importance) == 7

    assert "feature" in importance.columns

    assert "importance" in importance.columns

    assert np.isfinite(
        importance["importance"]
    ).all()


# TEST 19: Prediction score validity

def test_prediction_score(
    trained_model,
    prediction_data
):

    model, metrics, importance, matrix = (
        trained_model
    )

    features = [
        "lead_time_days",
        "appointment_hour",
        "scheduling_delay_days",
        "service_type",
        "reminder_sent",
        "appointment_format",
        "transportation_access"
    ]

    sample = prediction_data[features].head(20)

    probabilities = model.predict_proba(sample)

    assert probabilities.shape == (20, 2)

    assert np.isfinite(probabilities).all()

    assert np.all(probabilities >= 0)

    assert np.all(probabilities <= 1)

    assert np.allclose(
        probabilities.sum(axis=1),
        1
    )


# TEST 20: Dataset separation totals

def test_dataset_distribution(
    trained_model,
    prediction_data
):

    model, metrics, importance, matrix = (
        trained_model
    )

    total = (
        metrics["training_records"]
        + metrics["validation_records"]
        + metrics["testing_records"]
    )

    assert total == len(prediction_data)
