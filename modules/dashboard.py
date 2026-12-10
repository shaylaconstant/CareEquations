import streamlit as st
import plotly.express as px

from modules.analytics import (
    get_overview,
    get_monthly_trends,
    get_service_performance,
    get_transportation_impact
)

# CareEquations brand colors
FOREST = "#284D40"
SAGE = "#A8BFA3"
EUCALYPTUS = "#628C7C"
LAVENDER = "#9C83BE"
SOFT_LAVENDER = "#D5C9E8"
IVORY = "#F7F8F4"
CHARCOAL = "#26352E"


def style_chart(fig, height=400):

    fig.update_layout(
        template="careequations",
        height=height,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(
            family="Arial",
            size=13,
            color=CHARCOAL
        ),
        title_font=dict(
            size=17,
            color=FOREST
        ),
        margin=dict(
            l=25,
            r=25,
            t=65,
            b=30
        ),
        hoverlabel=dict(
            bgcolor=FOREST,
            font_color="#FFFFFF"
        ),
        legend_title_text=""
    )

    fig.update_xaxes(
        showgrid=False,
        zeroline=False
    )

    fig.update_yaxes(
        gridcolor="#E3EBE0",
        zeroline=False
    )

    return fig


def show_dashboard():

    st.header("Executive Overview")

    st.caption(
        "Organizational performance and service utilization | 2025"
    )

    overview = get_overview().iloc[0]

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Patients Served",
        f"{int(overview['patients_served']):,}"
    )

    col2.metric(
        "Total Appointments",
        f"{int(overview['total_appointments']):,}"
    )

    col3.metric(
        "Attendance Rate",
        f"{overview['attendance_rate']:.1f}%"
    )

    col4.metric(
        "Missed Appointments",
        f"{int(overview['no_shows']):,}"
    )

    st.divider()

    st.subheader("Service Utilization")

    st.caption(
        "Monitor appointment activity and engagement "
        "across the organization."
    )

    # Monthly appointment trends
    trends = get_monthly_trends().rename(
        columns={
            "total_appointments": "Total Appointments",
            "completed": "Completed",
            "no_shows": "Missed Appointments"
        }
    )

    fig = px.line(
        trends,
        x="month",
        y=[
            "Total Appointments",
            "Completed",
            "Missed Appointments"
        ],
        title="Monthly Appointment Trends",
        markers=True,
        color_discrete_sequence=[
            FOREST,
            EUCALYPTUS,
            LAVENDER
        ],
        labels={
            "month": "Month",
            "value": "Appointments",
            "variable": "Category"
        }
    )

    fig.update_traces(
        line=dict(width=3),
        marker=dict(size=7)
    )

    fig = style_chart(fig, height=430)

    fig.update_layout(
        legend=dict(
            orientation="h",
            y=-0.2,
            x=0
        ),
        margin=dict(
            l=25, r=25, t=65, b=85
        )
    )

    st.plotly_chart(
        fig,
        width="stretch",
        theme=None
    )

    st.divider()

    st.subheader("Care Access & Engagement")

    st.caption(
        "Explore service attendance and potential "
        "barriers to accessing behavioral healthcare."
    )

    left, right = st.columns(2)

    # Service performance
    with left:

        services = get_service_performance()

        services = services.sort_values(
            "attendance_rate"
        )

        fig = px.bar(
            services,
            x="attendance_rate",
            y="service_type",
            orientation="h",
            title="Attendance by Service",
            color="attendance_rate",
            color_continuous_scale=[
                SAGE,
                EUCALYPTUS,
                FOREST
            ],
            text="attendance_rate",
            labels={
                "attendance_rate": "Attendance (%)",
                "service_type": "Service"
            }
        )

        fig.update_traces(
            texttemplate="%{text:.1f}%",
            textposition="auto",
            marker_line_width=0
        )

        fig = style_chart(fig, height=400)

        fig.update_layout(
            coloraxis_showscale=False
        )

        fig.update_xaxes(
            range=[0, 100]
        )

        st.plotly_chart(
            fig,
            width="stretch",
            theme=None
        )

    # Transportation barriers
    with right:

        transport = get_transportation_impact()

        fig = px.bar(
            transport,
            x="transportation_access",
            y="no_show_rate",
            title="Transportation & Missed Appointments",
            color="no_show_rate",
            color_continuous_scale=[
                SOFT_LAVENDER,
                LAVENDER,
                "#665080"
            ],
            text="no_show_rate",
            labels={
                "transportation_access":
                    "Transportation Access",
                "no_show_rate":
                    "No-Show Rate (%)"
            }
        )

        fig.update_traces(
            texttemplate="%{text:.1f}%",
            textposition="auto",
            marker_line_width=0
        )

        fig = style_chart(fig, height=400)

        fig.update_layout(
            coloraxis_showscale=False
        )

        st.plotly_chart(
            fig,
            width="stretch",
            theme=None
        )

    st.divider()

    st.subheader("Appointment Outcomes")

    st.caption(
        "Distribution of completed, missed, "
        "and cancelled appointments."
    )

    outcomes = {
        "Completed": int(overview["completed"]),
        "No Show": int(overview["no_shows"]),
        "Cancelled": int(overview["cancelled"])
    }

    chart_col, summary_col = st.columns([2, 1])

    with chart_col:

        fig = px.pie(
            names=list(outcomes.keys()),
            values=list(outcomes.values()),
            hole=0.65,
            color=list(outcomes.keys()),
            color_discrete_map={
                "Completed": EUCALYPTUS,
                "No Show": LAVENDER,
                "Cancelled": SAGE
            }
        )

        fig.update_traces(
            textinfo="percent",
            marker=dict(
                line=dict(
                    color="#FFFFFF",
                    width=3
                )
            )
        )

        fig = style_chart(fig, height=380)

        fig.add_annotation(
            text=(
                f"<b>{int(overview['total_appointments']):,}</b>"
                "<br>Total Visits"
            ),
            x=0.5,
            y=0.5,
            font=dict(
                size=18,
                color=FOREST
            ),
            showarrow=False
        )

        st.plotly_chart(
            fig,
            width="stretch",
            theme=None
        )

    with summary_col:

        st.metric(
            "Completed Appointments",
            f"{outcomes['Completed']:,}"
        )

        st.metric(
            "Missed Appointments",
            f"{outcomes['No Show']:,}"
        )

        st.metric(
            "Cancelled Appointments",
            f"{outcomes['Cancelled']:,}"
        )

    st.divider()

    st.info(
        "CareEquations uses synthetic data for research "
        "and demonstration purposes. Simulated relationships "
        "do not establish real-world causation."
    )
