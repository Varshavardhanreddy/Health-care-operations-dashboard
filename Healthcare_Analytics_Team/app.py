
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
# ==========================================
# MACHINE LEARNING MODELS & COMPARISON TABLE
# ==========================================
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.tree import DecisionTreeRegressor, DecisionTreeClassifier
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score, accuracy_score, f1_score
import numpy as np

st.divider()
st.header("🤖 Machine Learning Models & Performance Comparison")
st.markdown("Comparative evaluation of supervised ML algorithms trained on an 80:20 train-test split of hospital operational records.")

@st.cache_resource
def train_and_compare_models(df):
    ml_df = df.copy()
    dept_col = [c for c in ml_df.columns if "department" in c.lower()][0]
    adm_col = [c for c in ml_df.columns if ml_df[c].astype(str).str.contains("Not Admission", case=False, na=False).any()][0]

    req_cols = ["Patient Age", "Patient Gender", dept_col, adm_col, "Patient Waittime"]
    ml_df = ml_df[req_cols].dropna()
    ml_df_encoded = pd.get_dummies(ml_df, columns=["Patient Gender", dept_col], drop_first=False)

    # --- TASK 1: REGRESSION (Predict Patient Waittime) ---
    X_reg = ml_df_encoded.drop(columns=["Patient Waittime", adm_col])
    y_reg = ml_df_encoded["Patient Waittime"]
    X_tr_r, X_te_r, y_tr_r, y_te_r = train_test_split(X_reg, y_reg, test_size=0.2, random_state=42)

    reg_models = {
        "Linear Regression": LinearRegression(),
        "Decision Tree Regressor": DecisionTreeRegressor(max_depth=8, random_state=42),
        "Random Forest Regressor": RandomForestRegressor(n_estimators=100, max_depth=8, random_state=42),
    }

    reg_results = []
    trained_regs = {}
    for name, model in reg_models.items():
        model.fit(X_tr_r, y_tr_r)
        preds = model.predict(X_te_r)
        mae = mean_absolute_error(y_te_r, preds)
        rmse = np.sqrt(mean_squared_error(y_te_r, preds))
        r2 = r2_score(y_te_r, preds)
        reg_results.append({
            "Model Name": name,
            "Task": "Wait-Time Prediction (Regression)",
            "MAE (mins) ↓": round(mae, 2),
            "RMSE (mins) ↓": round(rmse, 2),
            "R² Score ↑": round(r2, 4),
        })
        trained_regs[name] = model

    reg_comp_df = pd.DataFrame(reg_results).sort_values(by="MAE (mins) ↓", ascending=True)
    best_reg_name = reg_comp_df.iloc[0]["Model Name"]

    # --- TASK 2: CLASSIFICATION (Predict Admission vs Not Admission) ---
    X_clf = ml_df_encoded.drop(columns=[adm_col])
    y_clf = ml_df[adm_col].astype(str).str.strip().str.lower().apply(
        lambda x: 0 if ("not" in x or x in ["no", "0", "false", "nan", ""]) else 1
    )
    X_tr_c, X_te_c, y_tr_c, y_te_c = train_test_split(X_clf, y_clf, test_size=0.2, random_state=42)

    clf_models = {
        "Logistic Regression": LogisticRegression(max_iter=1000),
        "Decision Tree Classifier": DecisionTreeClassifier(max_depth=8, random_state=42),
        "Random Forest Classifier": RandomForestClassifier(n_estimators=100, max_depth=8, random_state=42),
    }

    clf_results = []
    trained_clfs = {}
    for name, model in clf_models.items():
        model.fit(X_tr_c, y_tr_c)
        preds = model.predict(X_te_c)
        acc = accuracy_score(y_te_c, preds) * 100
        f1 = f1_score(y_te_c, preds, zero_division=0) * 100
        clf_results.append({
            "Model Name": name,
            "Task": "Admission Status (Classification)",
            "Test Accuracy (%) ↑": round(acc, 2),
            "F1-Score (%) ↑": round(f1, 2),
        })
        trained_clfs[name] = model

    clf_comp_df = pd.DataFrame(clf_results).sort_values(by="Test Accuracy (%) ↑", ascending=False)
    best_clf_name = clf_comp_df.iloc[0]["Model Name"]

    return (
        reg_comp_df, clf_comp_df,
        trained_regs[best_reg_name], trained_clfs[best_clf_name],
        best_reg_name, best_clf_name,
        X_reg.columns.tolist(), X_clf.columns.tolist(), dept_col
    )

(
    reg_table, clf_table,
    best_reg_model, best_clf_model,
    best_reg_label, best_clf_label,
    reg_cols, clf_cols, dept_col_name
) = train_and_compare_models(df)

# --- DISPLAY COMPARISON TABLES SIDE BY SIDE ---
t_col1, t_col2 = st.columns(2)

with t_col1:
    st.subheader("1. Wait-Time Regression Models")
    st.dataframe(reg_table, use_container_width=True, hide_index=True)
    st.caption(f"✅ Best Regression Model: **{best_reg_label}** (Lowest MAE)")

with t_col2:
    st.subheader("2. Admission Classification Models")
    st.dataframe(clf_table, use_container_width=True, hide_index=True)
    st.caption(f"✅ Best Classification Model: **{best_clf_label}** (Highest Accuracy)")

# --- INTERACTIVE SIMULATOR USING THE WINNING MODELS ---
st.subheader("🎯 Live Patient Triage Predictor (Using Best Models)")
s1, s2, s3 = st.columns(3)
with s1:
    sim_age = st.slider("Patient Age", 1, 100, 40)
with s2:
    sim_gender = st.selectbox("Patient Gender", sorted(df["Patient Gender"].dropna().unique()))
with s3:
    sim_dept = st.selectbox("Department", sorted(df[dept_col_name].dropna().unique()))

input_row = {
    "Patient Age": sim_age,
    f"Patient Gender_{sim_gender}": 1,
    f"{dept_col_name}_{sim_dept}": 1
}

X_sim_r = pd.DataFrame([input_row]).reindex(columns=reg_cols, fill_value=0)
pred_wait = best_reg_model.predict(X_sim_r)[0]

input_row["Patient Waittime"] = pred_wait
X_sim_c = pd.DataFrame([input_row]).reindex(columns=clf_cols, fill_value=0)
pred_prob = best_clf_model.predict_proba(X_sim_c)[0][1] * 100
pred_label = "Admission Required" if pred_prob >= 50 else "Outpatient (Not Admission)"

st.success(
    f"**Predicted Wait Time ({best_reg_label}):** `{pred_wait:.1f} mins`  |  "
    f"**Predicted Outcome ({best_clf_label}):** `{pred_label}` (`{pred_prob:.1f}%` probability)"
)
