
import streamlit as st
import pandas as pd
import plotly.express as px

from modules.prediction import (
    train_prediction_model,
    load_prediction_data
)


# CareEquations color palette
FOREST = "#24483D"
SAGE = "#779A87"
LAVENDER = "#B9A6D3"
CREAM = "#F5F6F0"
ROSE = "#C98989"
TEXT = "#263B32"


@st.cache_resource
def get_trained_model():
    return train_prediction_model()


@st.cache_data
def get_simulation_data():
    return load_prediction_data()


def style_chart(fig):

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Manrope, Arial, sans-serif",
            size=13,
            color=TEXT
        ),
        margin=dict(l=20, r=20, t=60, b=20),
        title_font=dict(size=18, color=FOREST)
    )

    return fig


def show_risk_dashboard():

    st.header("Appointment Risk Analytics")

    st.caption(
        "Predictive intelligence for improving "
        "behavioral health service accessibility."
    )

    with st.spinner("Preparing predictive intelligence..."):

        model, metrics, importance, matrix = (
            get_trained_model()
        )

        data = get_simulation_data()

    st.info(
        "Research and demonstration environment. "
        "All predictions are based on synthetic data "
        "and are not intended for clinical decisions."
    )

    # Model performance
    st.subheader("Predictive Performance")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Selected Model",
        metrics["model_name"]
    )

    col2.metric(
        "Recall",
        f"{metrics['recall']:.1%}"
    )

    col3.metric(
        "ROC-AUC",
        f"{metrics['roc_auc']:.1%}"
    )

    col4.metric(
        "Records Analyzed",
        f"{len(data):,}"
    )

    st.divider()

    # Model comparison
    st.subheader("Model Intelligence")

    comparison = metrics["model_comparison"].copy()

    comparison["ROC-AUC (%)"] = (
        comparison["roc_auc"] * 100
    )

    comparison["Average Precision (%)"] = (
        comparison["average_precision"] * 100
    )

    fig = px.bar(
        comparison,
        x="model",
        y=[
            "ROC-AUC (%)",
            "Average Precision (%)"
        ],
        barmode="group",
        title="Machine Learning Model Comparison",
        color_discrete_sequence=[SAGE, LAVENDER],
        labels={
            "model": "Machine Learning Model",
            "value": "Performance (%)",
            "variable": "Evaluation Metric"
        }
    )

    fig.update_yaxes(range=[0, 100])

    st.plotly_chart(
        style_chart(fig),
        width="stretch"
    )

    st.caption(
        "Models are compared using validation data. "
        "The final model is selected using average precision."
    )

    st.divider()

    # Detailed model evaluation
    st.subheader("Model Evaluation")

    a, b, c, d = st.columns(4)

    a.metric(
        "Accuracy",
        f"{metrics['accuracy']:.1%}"
    )

    b.metric(
        "Precision",
        f"{metrics['precision']:.1%}"
    )

    c.metric(
        "F1 Score",
        f"{metrics['f1_score']:.1%}"
    )

    d.metric(
        "Average Precision",
        f"{metrics['average_precision']:.1%}"
    )

    st.caption(
        f"Baseline accuracy: "
        f"{metrics['baseline_accuracy']:.1%} | "
        f"Baseline average precision: "
        f"{metrics['baseline_average_precision']:.1%} | "
        f"Classification threshold: "
        f"{metrics['threshold']:.2f}"
    )

    left, right = st.columns(2)

    # Feature importance
    with left:

        feature_data = importance.copy()

        feature_data["feature"] = (
            feature_data["feature"]
            .str.replace("_", " ")
            .str.title()
        )

        fig = px.bar(
            feature_data.sort_values("importance"),
            x="importance",
            y="feature",
            orientation="h",
            title="Predictive Factors",
            color_discrete_sequence=[SAGE],
            labels={
                "importance": "Permutation Importance",
                "feature": "Factor"
            }
        )

        st.plotly_chart(
            style_chart(fig),
            width="stretch"
        )

    # Confusion matrix
    with right:

        fig = px.imshow(
            matrix,
            text_auto=True,
            x=["Completed", "No Show"],
            y=["Completed", "No Show"],
            color_continuous_scale=[
                CREAM,
                SAGE,
                FOREST
            ],
            title="Prediction Confusion Matrix",
            labels={
                "x": "Predicted Outcome",
                "y": "Actual Outcome",
                "color": "Appointments"
            }
        )

        st.plotly_chart(
            style_chart(fig),
            width="stretch"
        )

    st.warning(
        "The model produces false positives and false "
        "negatives. Feature importance does not establish "
        "causation. Predictions must not be used to deny, "
        "delay, or restrict access to services."
    )

    st.divider()

    # Interactive prediction simulator
    st.subheader("Appointment Risk Simulator")

    st.caption(
        "Explore how fictional appointment circumstances "
        "influence the model's estimated no-show score."
    )

    left, right = st.columns(2)

    with left:

        service_type = st.selectbox(
            "Service Type",
            data["service_type"]
            .dropna()
            .unique()
            .tolist()
        )

        transportation = st.selectbox(
            "Transportation Access",
            data["transportation_access"]
            .dropna()
            .unique()
            .tolist()
        )

        appointment_format = st.selectbox(
            "Appointment Format",
            data["appointment_format"]
            .dropna()
            .unique()
            .tolist()
        )

        reminder_sent = st.selectbox(
            "Appointment Reminder",
            data["reminder_sent"]
            .dropna()
            .unique()
            .tolist()
        )

    with right:

        lead_time = st.slider(
            "Appointment Lead Time (Days)",
            min_value=int(data["lead_time_days"].min()),
            max_value=int(data["lead_time_days"].max()),
            value=int(data["lead_time_days"].median())
        )

        appointment_hour = st.slider(
            "Appointment Hour",
            min_value=int(data["appointment_hour"].min()),
            max_value=int(data["appointment_hour"].max()),
            value=int(data["appointment_hour"].median())
        )

        scheduling_delay = st.slider(
            "Scheduling Delay (Days)",
            min_value=int(
                data["scheduling_delay_days"].min()
            ),
            max_value=int(
                data["scheduling_delay_days"].max()
            ),
            value=int(
                data["scheduling_delay_days"].median()
            )
        )

    if st.button(
        "Analyze Appointment Scenario",
        type="primary",
        width="stretch"
    ):

        scenario = pd.DataFrame([{
            "lead_time_days": lead_time,
            "appointment_hour": appointment_hour,
            "scheduling_delay_days": scheduling_delay,
            "service_type": service_type,
            "reminder_sent": reminder_sent,
            "appointment_format": appointment_format,
            "transportation_access": transportation
        }])

        probability = float(
            model.predict_proba(scenario)[0, 1]
        )

        threshold = metrics["threshold"]

        st.divider()

        st.subheader("Scenario Analysis")

        st.metric(
            "Estimated No-Show Score",
            f"{probability:.1%}"
        )

        st.progress(probability)

        if probability >= threshold:

            st.warning(
                "This scenario exceeds the model's "
                "classification threshold."
            )

        else:

            st.success(
                "This scenario is below the model's "
                "classification threshold."
            )

        st.caption(
            f"Model threshold: {threshold:.0%}. "
            "This score is not a validated individual "
            "patient probability."
        )

        st.subheader("Supportive Outreach Options")

        st.markdown(
            """
            - Confirm appointment availability.
            - Ask about transportation barriers.
            - Offer appointment reminders.
            - Explore flexible scheduling.
            - Discuss telehealth when appropriate.
            """
        )

        st.caption(
            "These are general support options, not "
            "automated treatment recommendations."
        )

    st.divider()

    # Research transparency
    with st.expander("Model Methodology and Limitations"):

        st.markdown(
            """
            **Machine Learning Methodology**

            CareEquations compares Logistic Regression,
            Random Forest, and Gradient Boosting.

            **Data Separation**

            Patients are separated into training,
            validation, and testing groups to reduce
            patient-level data leakage.

            **Model Selection**

            Average precision is used to select the model.
            The classification threshold is optimized
            using validation F1 score.

            **Ethical Considerations**

            The system is designed to explore operational
            barriers and supportive outreach rather than
            label or penalize patients.

            **Limitations**

            All records are synthetic. Model performance
            does not establish real-world effectiveness.
            Scores have not been clinically validated
            or independently calibrated.
            Cancelled appointments are excluded from
            this prediction model.
            """
        )

    st.caption(
        "CareEquations | Predictive Intelligence | "
        "Synthetic Data Research Environment"
    )
