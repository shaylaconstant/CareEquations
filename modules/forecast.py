import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from modules.analytics import get_monthly_trends


def show_forecast():

    st.header("Service Demand Forecast")

    st.caption(
        "Explore future service demand using "
        "historical appointment data and machine learning."
    )

    trends = get_monthly_trends().copy()

    trends["month"] = pd.to_datetime(trends["month"])
    trends["period"] = np.arange(len(trends))

    X = trends[["period"]]
    y = trends["total_appointments"]

    # Evaluate using the last three months
    test_model = LinearRegression()

    test_model.fit(X.iloc[:-3], y.iloc[:-3])

    test_predictions = test_model.predict(X.iloc[-3:])

    mae = mean_absolute_error(
        y.iloc[-3:], test_predictions
    )

    # Train the final forecasting model
    model = LinearRegression()
    model.fit(X, y)

    st.subheader("Forecast Configuration")

    months = st.slider(
        "Months to Forecast",
        min_value=1,
        max_value=12,
        value=6
    )

    growth = st.slider(
        "Additional Demand Adjustment (%)",
        min_value=-20,
        max_value=50,
        value=0
    )

    future_periods = pd.DataFrame({
        "period": np.arange(
            len(trends),
            len(trends) + months
        )
    })

    predictions = model.predict(future_periods)

    predictions = np.maximum(
        predictions * (1 + growth / 100),
        0
    )

    future_dates = pd.date_range(
        start=trends["month"].max()
        + pd.offsets.MonthBegin(1),
        periods=months,
        freq="MS"
    )

    forecast = pd.DataFrame({
        "Month": future_dates,
        "Projected Appointments": predictions.round().astype(int)
    })

    st.divider()

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Total Projected Demand",
        f"{forecast['Projected Appointments'].sum():,}"
    )

    c2.metric(
        "Average Monthly Demand",
        f"{forecast['Projected Appointments'].mean():,.0f}"
    )

    c3.metric(
        "Historical Test Error (MAE)",
        f"{mae:,.0f} appointments"
    )

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=trends["month"],
        y=trends["total_appointments"],
        mode="lines+markers",
        name="Historical Demand",
        line=dict(color="#64748B", width=3)
    ))

    fig.add_trace(go.Scatter(
        x=forecast["Month"],
        y=forecast["Projected Appointments"],
        mode="lines+markers",
        name="Projected Demand",
        line=dict(
            color="#0D9488",
            width=3,
            dash="dash"
        )
    ))

    fig.update_layout(
        title="Historical and Projected Service Demand",
        xaxis_title="Month",
        yaxis_title="Appointments",
        hovermode="x unified"
    )

    st.plotly_chart(fig, width="stretch")

    st.subheader("Monthly Forecast")

    st.dataframe(
        forecast,
        width="stretch",
        hide_index=True
    )

    st.download_button(
        "Download Forecast Report",
        data=forecast.to_csv(index=False),
        file_name="careequations_forecast.csv",
        mime="text/csv"
    )

    st.info(
        "Forecasting method: Linear Regression. "
        "Model performance is evaluated using the "
        "last three months of historical data."
    )

    st.caption(
        "Experimental forecast based on 12 months "
        "of synthetic data. This model is not validated "
        "for real healthcare planning and does not "
        "account for seasonality or external factors."
    )

