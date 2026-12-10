
import sqlite3
import numpy as np
import pandas as pd
from pathlib import Path

from sklearn.base import clone
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import (
    RandomForestClassifier,
    GradientBoostingClassifier
)
from sklearn.model_selection import GroupShuffleSplit
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    confusion_matrix
)
from sklearn.inspection import permutation_importance


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "careequations.db"

RANDOM_STATE = 42


def load_prediction_data():

    with sqlite3.connect(DB_PATH) as conn:

        data = pd.read_sql_query("""
            SELECT
                a.patient_id,
                a.service_type,
                a.lead_time_days,
                a.reminder_sent,
                a.appointment_format,
                a.appointment_hour,
                a.scheduling_delay_days,
                a.appointment_status,
                p.transportation_access
            FROM appointments a
            JOIN patients p
                ON a.patient_id = p.patient_id
            WHERE a.appointment_status
                IN ('Completed', 'No Show')
        """, conn)

    data["no_show"] = (
        data["appointment_status"] == "No Show"
    ).astype(int)

    return data


def train_prediction_model():

    data = load_prediction_data()

    numerical_features = [
        "lead_time_days",
        "appointment_hour",
        "scheduling_delay_days"
    ]

    categorical_features = [
        "service_type",
        "reminder_sent",
        "appointment_format",
        "transportation_access"
    ]

    features = numerical_features + categorical_features

    X = data[features]
    y = data["no_show"]
    groups = data["patient_id"]

    # Separate final testing patients
    outer_split = GroupShuffleSplit(
        n_splits=1,
        test_size=0.20,
        random_state=RANDOM_STATE
    )

    development_index, test_index = next(
        outer_split.split(X, y, groups)
    )

    X_dev = X.iloc[development_index]
    y_dev = y.iloc[development_index]
    groups_dev = groups.iloc[development_index]

    X_test = X.iloc[test_index]
    y_test = y.iloc[test_index]

    # Separate training and validation patients
    inner_split = GroupShuffleSplit(
        n_splits=1,
        test_size=0.25,
        random_state=RANDOM_STATE
    )

    train_index, validation_index = next(
        inner_split.split(
            X_dev,
            y_dev,
            groups_dev
        )
    )

    X_train = X_dev.iloc[train_index]
    y_train = y_dev.iloc[train_index]

    X_validation = X_dev.iloc[validation_index]
    y_validation = y_dev.iloc[validation_index]

    train_patients = set(
        groups_dev.iloc[train_index]
    )

    validation_patients = set(
        groups_dev.iloc[validation_index]
    )

    test_patients = set(
        groups.iloc[test_index]
    )

    # Verify that no patient appears in multiple sets
    assert train_patients.isdisjoint(
        validation_patients
    )

    assert train_patients.isdisjoint(
        test_patients
    )

    assert validation_patients.isdisjoint(
        test_patients
    )

    numerical_pipeline = Pipeline([
        ("imputer", SimpleImputer(
            strategy="median"
        )),
        ("scaler", StandardScaler())
    ])

    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(
            strategy="most_frequent"
        )),
        ("encoder", OneHotEncoder(
            handle_unknown="ignore",
            sparse_output=False
        ))
    ])

    preprocessor = ColumnTransformer([
        (
            "numeric",
            numerical_pipeline,
            numerical_features
        ),
        (
            "categorical",
            categorical_pipeline,
            categorical_features
        )
    ])

    classifiers = {

        "Logistic Regression": LogisticRegression(
            max_iter=1000,
            class_weight="balanced",
            random_state=RANDOM_STATE
        ),

        "Random Forest": RandomForestClassifier(
            n_estimators=200,
            max_depth=8,
            min_samples_leaf=20,
            class_weight="balanced",
            random_state=RANDOM_STATE,
            n_jobs=-1
        ),

        "Gradient Boosting": GradientBoostingClassifier(
            n_estimators=100,
            learning_rate=0.05,
            max_depth=3,
            random_state=RANDOM_STATE
        )
    }

    comparison_results = []

    best_model = None
    best_model_name = None
    best_validation_score = -1

    # Compare candidate models
    for name, classifier in classifiers.items():

        print(f"\nTraining {name}...")

        model = Pipeline([
            ("preprocessor", clone(preprocessor)),
            ("classifier", classifier)
        ])

        model.fit(X_train, y_train)

        validation_probabilities = (
            model.predict_proba(X_validation)[:, 1]
        )

        validation_auc = roc_auc_score(
            y_validation,
            validation_probabilities
        )

        validation_ap = average_precision_score(
            y_validation,
            validation_probabilities
        )

        comparison_results.append({
            "model": name,
            "roc_auc": validation_auc,
            "average_precision": validation_ap
        })

        if validation_ap > best_validation_score:

            best_validation_score = validation_ap
            best_model = model
            best_model_name = name

    comparison = pd.DataFrame(
        comparison_results
    ).sort_values(
        "average_precision",
        ascending=False
    )

    # Optimize threshold using validation data only
    validation_probabilities = (
        best_model.predict_proba(X_validation)[:, 1]
    )

    best_threshold = 0.50
    best_f1 = -1

    for threshold in np.linspace(0.01, 0.99, 99):

        validation_predictions = (
            validation_probabilities >= threshold
        ).astype(int)

        score = f1_score(
            y_validation,
            validation_predictions,
            zero_division=0
        )

        if score > best_f1:

            best_f1 = score
            best_threshold = float(threshold)

    # Evaluate selected model on untouched test data
    probabilities = (
        best_model.predict_proba(X_test)[:, 1]
    )

    predictions = (
        probabilities >= best_threshold
    ).astype(int)

    metrics = {
        "model_name": best_model_name,

        "threshold": best_threshold,

        "accuracy": accuracy_score(
            y_test, predictions
        ),

        "precision": precision_score(
            y_test,
            predictions,
            zero_division=0
        ),

        "recall": recall_score(
            y_test,
            predictions,
            zero_division=0
        ),

        "f1_score": f1_score(
            y_test,
            predictions,
            zero_division=0
        ),

        "roc_auc": roc_auc_score(
            y_test,
            probabilities
        ),

        "average_precision": average_precision_score(
            y_test,
            probabilities
        ),

        "baseline_accuracy": max(
            y_test.mean(),
            1 - y_test.mean()
        ),

        "baseline_average_precision": y_test.mean(),

        "training_records": len(X_train),

        "validation_records": len(X_validation),

        "testing_records": len(X_test),

        "validation_f1": best_f1,

        "model_comparison": comparison
    }

    # Measure feature importance
    importance = permutation_importance(
        best_model,
        X_test,
        y_test,
        scoring="roc_auc",
        n_repeats=3,
        random_state=RANDOM_STATE
    )

    feature_importance = pd.DataFrame({
        "feature": features,
        "importance": importance.importances_mean
    }).sort_values(
        "importance",
        ascending=False
    )

    matrix = confusion_matrix(
        y_test,
        predictions,
        labels=[0, 1]
    )

    return (
        best_model,
        metrics,
        feature_importance,
        matrix
    )


if __name__ == "__main__":

    print("\nCareEquations Machine Learning Engine")
    print("=" * 50)

    model, metrics, importance, matrix = (
        train_prediction_model()
    )

    print("\nDataset Distribution")
    print("-" * 50)

    print(
        f"Training records: "
        f"{metrics['training_records']:,}"
    )

    print(
        f"Validation records: "
        f"{metrics['validation_records']:,}"
    )

    print(
        f"Testing records: "
        f"{metrics['testing_records']:,}"
    )

    print("\nModel Comparison")
    print("-" * 50)

    print(
        metrics["model_comparison"].to_string(
            index=False
        )
    )

    print("\nSelected Model")
    print("-" * 50)

    print(metrics["model_name"])

    print(
        f"Optimized threshold: "
        f"{metrics['threshold']:.2f}"
    )

    print("\nFinal Test Performance")
    print("-" * 50)

    for metric in [
        "accuracy",
        "precision",
        "recall",
        "f1_score",
        "roc_auc",
        "average_precision",
        "baseline_accuracy",
        "baseline_average_precision"
    ]:

        print(
            f"{metric}: {metrics[metric]:.2%}"
        )

    print("\nFeature Importance")
    print("-" * 50)

    print(importance.to_string(index=False))

    print("\nConfusion Matrix")
    print("-" * 50)

    print(matrix)

    print("\nPatient separation: PASSED")
    print("Model training completed successfully!")
    print("Synthetic data demonstration only.")
