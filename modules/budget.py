import streamlit as st
import pandas as pd
import plotly.express as px

from modules.analytics import get_overview


def show_budget():

    st.header("Financial & Budget Intelligence")

    st.caption(
        "Evaluate financial scenarios and explore "
        "the operational impact of budget decisions."
    )

    overview = get_overview().iloc[0]

    total_appointments = int(
        overview["total_appointments"]
    )

    completed = int(overview["completed"])
    no_shows = int(overview["no_shows"])

    st.subheader("Financial Configuration")

    left, right = st.columns(2)

    with left:

        annual_budget = st.number_input(
            "Current Annual Budget ($)",
            min_value=100000,
            max_value=100000000,
            value=12000000,
            step=100000
        )

        budget_change = st.slider(
            "Proposed Budget Change (%)",
            min_value=-30,
            max_value=30,
            value=0
        )

        staff_count = st.number_input(
            "Number of Providers",
            min_value=1,
            max_value=500,
            value=100
        )

    with right:

        average_salary = st.number_input(
            "Average Provider Salary ($)",
            min_value=30000,
            max_value=250000,
            value=75000,
            step=5000
        )

        operating_cost = st.number_input(
            "Annual Non-Staff Operating Costs ($)",
            min_value=0,
            max_value=50000000,
            value=2000000,
            step=100000
        )

        reimbursement = st.number_input(
            "Average Reimbursement per Visit ($)",
            min_value=0,
            max_value=1000,
            value=150,
            step=10
        )

    proposed_budget = annual_budget * (
        1 + budget_change / 100
    )

    staffing_cost = staff_count * average_salary

    total_expenses = staffing_cost + operating_cost

    remaining_budget = proposed_budget - total_expenses

    estimated_revenue = completed * reimbursement

    missed_revenue = no_shows * reimbursement

    st.divider()

    st.subheader("Financial Performance")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Proposed Budget",
        f"${proposed_budget:,.0f}"
    )

    c2.metric(
        "Total Expenses",
        f"${total_expenses:,.0f}"
    )

    c3.metric(
        "Remaining Budget",
        f"${remaining_budget:,.0f}"
    )

    c4.metric(
        "Estimated Visit Revenue",
        f"${estimated_revenue:,.0f}"
    )

    expenses = pd.DataFrame({
        "Category": [
            "Staffing",
            "Other Operating Costs"
        ],
        "Amount": [
            staffing_cost,
            operating_cost
        ]
    })

    fig = px.pie(
        expenses,
        names="Category",
        values="Amount",
        hole=0.5,
        title="Operating Expense Distribution",
        color_discrete_sequence=[
            "#0D9488", "#64748B"
        ]
    )

    st.plotly_chart(fig, width="stretch")

    st.subheader("Missed Appointment Financial Impact")

    st.metric(
        "Potential Uncollected Visit Revenue",
        f"${missed_revenue:,.0f}"
    )

    reduction = st.slider(
        "Relative Reduction in No-Shows (%)",
        min_value=0,
        max_value=100,
        value=20
    )

    recovered_visits = round(
        no_shows * reduction / 100
    )

    potential_revenue = (
        recovered_visits * reimbursement
    )

    c1, c2 = st.columns(2)

    c1.metric(
        "Potential Recovered Appointments",
        f"{recovered_visits:,}"
    )

    c2.metric(
        "Potential Additional Revenue",
        f"${potential_revenue:,.0f}"
    )

    st.subheader("Financial Decision Insights")

    if remaining_budget < 0:

        st.error(
            f"Projected expenses exceed the proposed "
            f"budget by ${abs(remaining_budget):,.0f}."
        )

    else:

        st.success(
            f"The proposed budget has "
            f"${remaining_budget:,.0f} remaining "
            f"after estimated expenses."
        )

    st.caption(
        "All financial values are hypothetical. "
        "Revenue estimates assume recovered visits "
        "are completed and fully reimbursed. "
        "Staff benefits, taxes, reimbursement denials "
        "and additional expenses are not modeled. "
        "Visit revenue is shown separately and is "
        "not added to the annual budget."
    )
