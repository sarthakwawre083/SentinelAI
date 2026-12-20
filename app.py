
import streamlit as st
import pandas as pd
import joblib
import plotly.express as px
from pathlib import Path

# ---------------- CONFIGURATION ----------------

st.set_page_config(
    page_title="SentinelAI | Threat Detection",
    page_icon="🛡️",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "models" / "sentinel_random_forest.joblib"

# ---------------- CUSTOM DESIGN ----------------

st.markdown("""
<style>
.stApp {
    background-color: #0b1120;
    color: #e2e8f0;
}
[data-testid="stMetric"] {
    background-color: #172337;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #26364d;
}
h1, h2, h3 {
    color: #38bdf8;
}
</style>
""", unsafe_allow_html=True)

# ---------------- LOAD MODEL ----------------

@st.cache_resource
def load_model():
    return joblib.load(MODEL_PATH)

st.sidebar.title("🛡️ SentinelAI")
st.sidebar.caption("AI-Powered Threat Detection")
page = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Threat Detection", "About"]
)

# ---------------- DASHBOARD ----------------

st.title("🛡️ SentinelAI")
st.caption("AI-Powered Cybersecurity Threat Detection and Monitoring Platform")

if not MODEL_PATH.exists():
    st.error("Model not found. Check your models folder.")
    st.stop()

try:
    model = load_model()
    st.sidebar.success("ML Model Loaded")
except Exception as e:
    st.error(f"Unable to load model: {e}")
    st.stop()

if page == "Dashboard":

    st.subheader("Security Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("ML Model", "Online")
    col2.metric("Algorithm", "Random Forest")
    col3.metric("Detection Engine", "Ready")

    st.divider()

    st.subheader("Threat Monitoring")

    st.info(
        "Upload network traffic data in the Threat Detection "
        "section to analyse suspicious activity."
    )

    st.subheader("System Information")

    st.write("Model: Sentinel Random Forest")
    st.write("Framework: Streamlit")
    st.write("Classification: Network Intrusion Detection")

# ---------------- THREAT DETECTION ----------------

elif page == "Threat Detection":

    st.subheader("Network Traffic Analysis")

    uploaded_file = st.file_uploader(
        "Upload network traffic CSV",
        type=["csv"]
    )

    if uploaded_file is not None:

        try:
            df = pd.read_csv(uploaded_file)

            st.write("### Dataset Preview")
            st.dataframe(df.head(10), use_container_width=True)

            if not hasattr(model, "feature_names_in_"):
                st.error(
                    "Model feature names are unavailable. "
                    "We need to connect the training preprocessing "
                    "pipeline before prediction."
                )
                st.stop()

            required_features = list(model.feature_names_in_)
            missing = [
                col for col in required_features
                if col not in df.columns
            ]

            if missing:
                st.error(
                    f"Missing {len(missing)} required model features. "
                    "Check your preprocessing and training pipeline."
                )
                st.write("Missing columns:", missing)
                st.stop()

            X = df[required_features].copy()

            if not all(
                pd.api.types.is_numeric_dtype(X[col])
                for col in X.columns
            ):
                st.error("Some model features are not numeric.")
                st.stop()

            if X.isna().any().any():
                st.error("Dataset contains missing feature values.")
                st.stop()

            if not X.map(
                lambda value: pd.notna(value) and abs(value) != float("inf")
            ).all().all():
                st.error("Dataset contains infinite or invalid values.")
                st.stop()

            if st.button("Analyse Network Traffic", type="primary"):

                predictions = model.predict(X)

                results = df.copy()
                results["Threat_Prediction"] = predictions

                st.success("Analysis completed!")

                total = len(predictions)
                benign = int((predictions == "BENIGN").sum())
                threats = total - benign

                c1, c2, c3 = st.columns(3)

                c1.metric("Total Records", total)
                c2.metric("Benign Records", benign)
                c3.metric("Potential Threats", threats)

                st.subheader("Threat Distribution")

                counts = pd.Series(predictions).value_counts()

                chart_data = pd.DataFrame({
                    "Threat Type": counts.index.astype(str),
                    "Count": counts.values
                })

                fig = px.pie(
                    chart_data,
                    names="Threat Type",
                    values="Count",
                    hole=0.45,
                    title="Network Traffic Classification"
                )

                st.plotly_chart(fig, use_container_width=True)

                st.subheader("Detection Results")

                st.dataframe(
                    results,
                    use_container_width=True
                )

                csv = results.to_csv(index=False).encode("utf-8")

                st.download_button(
                    "Download Detection Report",
                    csv,
                    "sentinelai_detection_report.csv",
                    "text/csv"
                )

        except Exception as e:
            st.error(f"Analysis failed: {e}")

# ---------------- ABOUT ----------------

elif page == "About":

    st.subheader("About SentinelAI")

    st.write("""
    SentinelAI is an AI-powered cybersecurity threat detection
    platform designed to analyse network traffic and identify
    potentially malicious activity.

    **Machine Learning:** Random Forest

    **Dataset:** CICIDS2017

    **Backend:** Python

    **Frontend:** Streamlit

    **Purpose:** Network Intrusion Detection
    """)
