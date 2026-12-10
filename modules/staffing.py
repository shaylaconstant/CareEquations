import streamlit as st
import pandas as pd
import plotly.express as px

from modules.analytics import get_overview


def show_staffing():

    st.header("Workforce & Staffing Simulator")

    st.caption(
        "Explore how staffing decisions affect "
        "organizational capacity and operating costs."
    )

    overview = get_overview().iloc[0]

    annual_appointments = int(
        overview["total_appointments"]
    )

    st.subheader("Scenario Configuration")

    left, right = st.columns(2)

    with left:

        current_staff = st.number_input(
            "Current Number of Providers",
            min_value=1,
            max_value=500,
            value=100
        )

        proposed_staff = st.slider(
            "Proposed Number of Providers",
            min_value=1,
            max_value=200,
            value=100
        )

    with right:

        annual_salary = st.number_input(
            "Average Annual Provider Salary ($)",
            min_value=30000,
            max_value=250000,
            value=75000,
            step=5000
        )

        demand_growth = st.slider(
            "Expected Service Demand Growth (%)",
            min_value=-20,
            max_value=50,
            value=10
        )

    projected_demand = round(
        annual_appointments * (1 + demand_growth / 100)
    )

    current_workload = annual_appointments / current_staff
    projected_workload = projected_demand / proposed_staff

    current_cost = current_staff * annual_salary
    projected_cost = proposed_staff * annual_salary

    cost_difference = projected_cost - current_cost

    st.divider()

    st.subheader("Projected Impact")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Projected Annual Demand",
        f"{projected_demand:,}",
        f"{projected_demand - annual_appointments:,}"
    )

    c2.metric(
        "Appointments per Provider",
        f"{projected_workload:.0f}",
        f"{projected_workload - current_workload:.0f}",
        delta_color="inverse"
    )

    c3.metric(
        "Annual Staffing Cost",
        f"${projected_cost:,.0f}"
    )

    c4.metric(
        "Change in Annual Cost",
        f"${cost_difference:,.0f}"
    )

    comparison = pd.DataFrame({
        "Scenario": ["Current", "Proposed"],
        "Appointments per Provider": [
            current_workload,
            projected_workload
        ]
    })

    fig = px.bar(
        comparison,
        x="Scenario",
        y="Appointments per Provider",
        color="Scenario",
        title="Provider Workload Comparison",
        color_discrete_sequence=[
            "#64748B", "#0D9488"
        ]
    )

    st.plotly_chart(fig, width="stretch")

    st.subheader("Decision Insights")

    if projected_workload > current_workload:
        st.warning(
            "This scenario increases the average "
            "appointment workload per provider."
        )

    elif projected_workload < current_workload:
        st.success(
            "This scenario reduces the average "
            "appointment workload per provider."
        )

    else:
        st.info(
            "This scenario maintains the current "
            "average provider workload."
        )

    st.caption(
        "This simulation uses synthetic data and simplified "
        "staffing assumptions. It does not account for "
        "clinical complexity, benefits, provider specialties "
        "or individual productivity."
    )
