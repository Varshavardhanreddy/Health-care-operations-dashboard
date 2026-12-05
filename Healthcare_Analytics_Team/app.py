
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Healthcare Operations Analytics",
    page_icon="🏥",
    layout="wide"
)

# --------------------------------------------------
# TITLE
# --------------------------------------------------

st.title("🏥 Healthcare Operations Analytics Dashboard")
st.markdown(
    "An interactive dashboard to analyze patient admissions, "
    "waiting times, demographics and hospital operations."
)

st.divider()

# --------------------------------------------------
# LOAD DATASET
# --------------------------------------------------

import os
FILE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "healthcare_analytics_patient_flow_data.csv")
@st.cache_data
def load_data():
    data = pd.read_csv(FILE_PATH)

    # Clean column names
    data.columns = data.columns.str.strip()

    # Correct gender spelling
    if "Patient Gender" in data.columns:
        data["Patient Gender"] = (
            data["Patient Gender"]
            .replace({"Femaleemale": "Female"})
        )

    # Convert numeric columns
    numeric_columns = [
        "Patient Age",
        "Patient Waittime",
        "Patient Satisfaction Score"
    ]

    for col in numeric_columns:
        if col in data.columns:
            data[col] = pd.to_numeric(data[col], errors="coerce")

    # Convert admission date
    if "Patient Admission Date" in data.columns:
        data["Patient Admission Date"] = pd.to_datetime(
            data["Patient Admission Date"],
            format="mixed",
            dayfirst=True,
            errors="coerce"
        )

    # Create department filter column without losing missing records
    if "Department Referral" in data.columns:
        data["Department Filter"] = (
            data["Department Referral"]
            .fillna("Not recorded")
            .astype(str)
        )

    return data


try:
    df = load_data()
except FileNotFoundError:
    st.error(
        "Dataset not found! Place "
        "'healthcare_analytics_patient_flow_data.csv' "
        "in the same folder as app.py."
    )
    st.stop()
except Exception as e:
    st.error(f"Error loading dataset: {e}")
    st.stop()

# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.header("🔍 Dashboard Filters")

filtered_df = df.copy()

# Gender filter
if "Patient Gender" in df.columns:
    genders = sorted(df["Patient Gender"].dropna().unique())

    selected_gender = st.sidebar.multiselect(
        "Select Gender",
        genders,
        default=genders
    )

    filtered_df = filtered_df[
        filtered_df["Patient Gender"].isin(selected_gender)
    ]

# Department filter
if "Department Filter" in df.columns:
    departments = sorted(
        filtered_df["Department Filter"].dropna().unique()
    )

    selected_department = st.sidebar.multiselect(
        "Select Department",
        departments,
        default=departments
    )

    filtered_df = filtered_df[
        filtered_df["Department Filter"].isin(selected_department)
    ]

# Admission status filter
if "Patient Admission Flag" in df.columns:
    statuses = sorted(
        filtered_df["Patient Admission Flag"]
        .dropna()
        .astype(str)
        .unique()
    )

    selected_status = st.sidebar.multiselect(
        "Admission Status",
        statuses,
        default=statuses
    )

    filtered_df = filtered_df[
        filtered_df["Patient Admission Flag"]
        .astype(str)
        .isin(selected_status)
    ]

# Date filter
if "Patient Admission Date" in df.columns:
    valid_dates = filtered_df["Patient Admission Date"].dropna()

    if not valid_dates.empty:
        min_date = valid_dates.min().date()
        max_date = valid_dates.max().date()

        date_range = st.sidebar.date_input(
            "Select Admission Date Range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date
        )

        if isinstance(date_range, tuple) and len(date_range) == 2:
            start_date, end_date = date_range

            filtered_df = filtered_df[
                filtered_df["Patient Admission Date"].dt.date.between(
                    start_date, end_date
                )
            ]

# --------------------------------------------------
# KEY PERFORMANCE INDICATORS
# --------------------------------------------------

st.subheader("📊 Key Performance Indicators")

total_patients = len(filtered_df)

avg_waiting_time = (
    filtered_df["Patient Waittime"].mean()
    if "Patient Waittime" in filtered_df.columns
    else np.nan
)

max_waiting_time = (
    filtered_df["Patient Waittime"].max()
    if "Patient Waittime" in filtered_df.columns
    else np.nan
)

avg_age = (
    filtered_df["Patient Age"].mean()
    if "Patient Age" in filtered_df.columns
    else np.nan
)

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Patient Records", f"{total_patients:,}")

col2.metric(
    "Average Waiting Time",
    f"{avg_waiting_time:.2f} min"
    if pd.notna(avg_waiting_time) else "N/A"
)

col3.metric(
    "Maximum Waiting Time",
    f"{max_waiting_time:.0f} min"
    if pd.notna(max_waiting_time) else "N/A"
)

col4.metric(
    "Average Patient Age",
    f"{avg_age:.1f} years"
    if pd.notna(avg_age) else "N/A"
)

st.divider()

# --------------------------------------------------
# PATIENT DEMOGRAPHICS
# --------------------------------------------------

st.subheader("👥 Patient Demographics")

col1, col2 = st.columns(2)

with col1:
    if "Patient Gender" in filtered_df.columns:
        gender_data = (
            filtered_df["Patient Gender"]
            .value_counts()
            .reset_index()
        )
        gender_data.columns = ["Gender", "Count"]

        fig = px.pie(
            gender_data,
            names="Gender",
            values="Count",
            title="Patient Distribution by Gender",
            hole=0.4
        )

        st.plotly_chart(fig, use_container_width=True)

with col2:
    if "Patient Age" in filtered_df.columns:
        fig = px.histogram(
            filtered_df,
            x="Patient Age",
            nbins=20,
            title="Patient Age Distribution",
            labels={"Patient Age": "Age"}
        )

        st.plotly_chart(fig, use_container_width=True)

# --------------------------------------------------
# ADMISSION ANALYSIS
# --------------------------------------------------

st.divider()
st.subheader("🏥 Patient Admission Analysis")

col1, col2 = st.columns(2)

with col1:
    if "Patient Admission Flag" in filtered_df.columns:
        admission_data = (
            filtered_df["Patient Admission Flag"]
            .astype(str)
            .value_counts()
            .reset_index()
        )

        admission_data.columns = ["Admission Status", "Count"]

        fig = px.bar(
            admission_data,
            x="Admission Status",
            y="Count",
            title="Patient Admission Status",
            text="Count"
        )

        st.plotly_chart(fig, use_container_width=True)

with col2:
    if "Department Filter" in filtered_df.columns:
        department_data = (
            filtered_df["Department Filter"]
            .value_counts()
            .reset_index()
        )

        department_data.columns = ["Department", "Count"]

        fig = px.bar(
            department_data,
            x="Department",
            y="Count",
            title="Patient Referrals by Department",
            text="Count"
        )

        fig.update_layout(xaxis_tickangle=-35)

        st.plotly_chart(fig, use_container_width=True)

# --------------------------------------------------
# WAITING TIME ANALYSIS
# --------------------------------------------------

st.divider()
st.subheader("⏱️ Patient Waiting Time Analysis")

col1, col2 = st.columns(2)

with col1:
    if "Patient Waittime" in filtered_df.columns:
        fig = px.histogram(
            filtered_df,
            x="Patient Waittime",
            nbins=20,
            title="Distribution of Patient Waiting Time",
            labels={"Patient Waittime": "Waiting Time (minutes)"}
        )

        st.plotly_chart(fig, use_container_width=True)

with col2:
    if (
        "Patient Waittime" in filtered_df.columns
        and "Patient Gender" in filtered_df.columns
    ):
        fig = px.box(
            filtered_df,
            x="Patient Gender",
            y="Patient Waittime",
            title="Waiting Time by Gender",
            labels={"Patient Waittime": "Waiting Time (minutes)"}
        )

        st.plotly_chart(fig, use_container_width=True)

# --------------------------------------------------
# SATISFACTION ANALYSIS
# --------------------------------------------------

st.divider()
st.subheader("⭐ Patient Satisfaction Analysis")

if (
    "Patient Satisfaction Score" in filtered_df.columns
    and "Patient Waittime" in filtered_df.columns
):
    satisfaction_df = filtered_df.dropna(
        subset=["Patient Satisfaction Score", "Patient Waittime"]
    )

    if not satisfaction_df.empty:
        fig = px.scatter(
            satisfaction_df,
            x="Patient Waittime",
            y="Patient Satisfaction Score",
            title="Waiting Time vs Patient Satisfaction",
            labels={
                "Patient Waittime": "Waiting Time (minutes)",
                "Patient Satisfaction Score": "Satisfaction Score"
            },
            hover_data=["Patient Age"]
            if "Patient Age" in satisfaction_df.columns
            else None
        )

        st.plotly_chart(fig, use_container_width=True)

        st.caption(
            "This chart shows the relationship between waiting time "
            "and recorded satisfaction scores. Missing scores are excluded."
        )
    else:
        st.info("No satisfaction records are available for the selected filters.")

# --------------------------------------------------
# MONTHLY PATIENT VISITS
# --------------------------------------------------

st.divider()
st.subheader("📅 Patient Visit Trends")

if "Patient Admission Date" in filtered_df.columns:
    monthly_df = filtered_df.dropna(
        subset=["Patient Admission Date"]
    ).copy()

    if not monthly_df.empty:
        monthly_df["Month"] = (
            monthly_df["Patient Admission Date"]
            .dt.to_period("M")
            .astype(str)
        )

        monthly_data = (
            monthly_df.groupby("Month")
            .size()
            .reset_index(name="Patient Visits")
        )

        fig = px.line(
            monthly_data,
            x="Month",
            y="Patient Visits",
            markers=True,
            title="Monthly Patient Visits"
        )

        st.plotly_chart(fig, use_container_width=True)

# --------------------------------------------------
# DATA TABLE
# --------------------------------------------------

st.divider()
st.subheader("📋 Patient Records")

st.write("Filtered patient records based on your selected filters.")

st.dataframe(
    filtered_df,
    use_container_width=True,
    hide_index=True
)

# --------------------------------------------------
# DOWNLOAD DATA
# --------------------------------------------------

csv_data = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="⬇️ Download Filtered Patient Data",
    data=csv_data,
    file_name="healthcare_filtered_data.csv",
    mime="text/csv"
)

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Healthcare Operations Analytics | DAV Mini Project | "
    "Developed using Python, Streamlit, Pandas and Plotly"
)
