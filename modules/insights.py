import streamlit as st

from modules.analytics import (
    get_overview,
    get_service_performance,
    get_transportation_impact
)


def show_insights():

    st.header("Intelligent Decision Support")

    st.caption(
        "Automated analysis of organizational performance, "
        "service accessibility and operational opportunities."
    )

    overview = get_overview().iloc[0]

    services = get_service_performance()
    transport = get_transportation_impact()

    total = int(overview["total_appointments"])
    completed = int(overview["completed"])
    no_shows = int(overview["no_shows"])
    attendance = float(overview["attendance_rate"])

    no_show_rate = no_shows / total * 100

    lowest_service = services.loc[
        services["attendance_rate"].idxmin()
    ]

    highest_service = services.loc[
        services["attendance_rate"].idxmax()
    ]

    highest_barrier = transport.loc[
        transport["no_show_rate"].idxmax()
    ]

    lowest_barrier = transport.loc[
        transport["no_show_rate"].idxmin()
    ]

    gap = (
        highest_barrier["no_show_rate"]
        - lowest_barrier["no_show_rate"]
    )

    st.subheader("Executive Intelligence Summary")

    st.write(
        f"CareEquations analyzed {total:,} appointment "
        f"records and identified an overall attendance "
        f"rate of {attendance:.1f}%. "
        f"A total of {completed:,} appointments were "
        f"completed, while {no_shows:,} were missed."
    )

    st.divider()

    st.subheader("Operational Findings")

    with st.container(border=True):

        st.markdown("### 01 | Appointment Engagement")

        st.metric(
            "Overall No-Show Rate",
            f"{no_show_rate:.1f}%"
        )

        st.write(
            f"The organization recorded {no_shows:,} "
            "missed appointments."
        )

        st.markdown("**Recommended action**")

        st.write(
            "Evaluate appointment reminders, scheduling "
            "flexibility and barriers to service engagement."
        )

    with st.container(border=True):

        st.markdown("### 02 | Service Performance")

        st.write(
            f"**Highest attendance:** "
            f"{highest_service['service_type']} "
            f"({highest_service['attendance_rate']:.1f}%)"
        )

        st.write(
            f"**Lowest attendance:** "
            f"{lowest_service['service_type']} "
            f"({lowest_service['attendance_rate']:.1f}%)"
        )

        st.markdown("**Recommended action**")

        st.write(
            "Investigate differences in scheduling, "
            "service accessibility and engagement practices "
            "across programs."
        )

    with st.container(border=True):

        st.markdown("### 03 | Transportation & Accessibility")

        st.write(
            f"The transportation category with the highest "
            f"observed no-show rate is "
            f"**{highest_barrier['transportation_access']}**."
        )

        st.metric(
            "No-Show Rate Difference",
            f"{gap:.1f} percentage points"
        )

        st.markdown("**Recommended action**")

        st.write(
            "Explore transportation assistance, telehealth "
            "availability and flexible appointment options. "
            "Further investigation is needed to determine "
            "whether transportation contributes to missed visits."
        )

    st.divider()

    st.subheader("Intervention Impact Simulator")

    reduction = st.slider(
        "Target Relative Reduction in Missed Appointments (%)",
        min_value=0,
        max_value=50,
        value=20
    )

    reimbursement = st.number_input(
        "Estimated Reimbursement per Completed Visit ($)",
        min_value=0,
        max_value=1000,
        value=150,
        step=10
    )

    recovered = round(no_shows * reduction / 100)

    new_attendance = (
        (completed + recovered) / total * 100
    )

    revenue = recovered * reimbursement

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Potential Recovered Visits",
        f"{recovered:,}"
    )

    c2.metric(
        "Projected Attendance",
        f"{new_attendance:.1f}%",
        f"{new_attendance - attendance:.1f} pp"
    )

    c3.metric(
        "Potential Additional Revenue",
        f"${revenue:,.0f}"
    )

    report = f"""
CareEquations - Executive Intelligence Report

Appointments analyzed: {total:,}
Attendance rate: {attendance:.1f}%
Missed appointments: {no_shows:,}
No-show rate: {no_show_rate:.1f}%

Highest attendance service:
{highest_service['service_type']}

Lowest attendance service:
{lowest_service['service_type']}

Transportation category with highest no-show rate:
{highest_barrier['transportation_access']}

Intervention Scenario

Target no-show reduction: {reduction}%
Potential recovered visits: {recovered:,}
Projected attendance: {new_attendance:.1f}%
Potential additional revenue: ${revenue:,.0f}

Methodology:
Rule-based analysis of synthetic appointment data.
Findings describe simulated associations, not causation.
Recovered visits are assumed to be completed and reimbursed.
Not intended for clinical or real-world financial decisions.
"""

    st.download_button(
        "Download Executive Intelligence Report",
        data=report,
        file_name="careequations_insights.txt",
        mime="text/plain"
    )

    st.info(
        "Analysis engine: Automated rule-based analytics. "
        "No external AI model is connected in this version."
    )

    st.caption(
        "All findings are based on synthetic data. "
        "Recommendations require human review and "
        "are not clinical guidance."
    )
