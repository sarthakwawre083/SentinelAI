import os
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st
import numpy as np


BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "Wednesday-workingHours.pcap_ISCX.csv"
MODEL_PATH = BASE_DIR / "models" / "sentinel_random_forest.joblib"
TARGET_COLUMN = "Label"


st.set_page_config(
    page_title="SentinelAI",
    page_icon=":material/shield:",
    layout="wide",
)


def clean_columns(df):
    df = df.copy()
    df.columns = (
        df.columns.str.strip()
        .str.replace(" ", "_", regex=False)
        .str.replace(r"[^A-Za-z0-9_]", "", regex=True)
    )
    return df


@st.cache_data(show_spinner="Loading network traffic data...")
def load_dataset():
    df = pd.read_csv(DATA_PATH, low_memory=False)
    df = clean_columns(df)
    df = df.replace([float("inf"), float("-inf")], float("nan"))
    df = df.drop_duplicates()
    return df


@st.cache_resource(show_spinner="Loading the trained model...")
def load_model():
    if not MODEL_PATH.exists() or MODEL_PATH.stat().st_size == 0:
        return None
    try:
        return joblib.load(MODEL_PATH)
    except Exception:
        return None


def train_model(max_rows=120000):
    df = load_dataset()
    y = df[TARGET_COLUMN].astype(str).str.strip().map(
        lambda label: 0 if label == "BENIGN" else 1
    )
    X = df.drop(columns=[TARGET_COLUMN]).apply(pd.to_numeric, errors="coerce")
    X = X.replace([float("inf"), float("-inf")], float("nan"))
    medians = X.median(numeric_only=True)
    X = X.fillna(medians)

    if len(X) > max_rows:
        rng = np.random.default_rng(42)
        indices = rng.choice(len(X), size=max_rows, replace=False)
        X = X.iloc[indices]
        y = y.iloc[indices]

    model = fit_naive_bayes(X, y)
    if hasattr(model, "feature_names"):
        pass
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    load_model.clear()

    y_pred = predict(model, X)
    y_true = y.to_numpy(dtype=int)
    tp = int(((y_true == 1) & (y_pred == 1)).sum())
    tn = int(((y_true == 0) & (y_pred == 0)).sum())
    fp = int(((y_true == 0) & (y_pred == 1)).sum())
    fn = int(((y_true == 1) & (y_pred == 0)).sum())
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    metrics = {
        "accuracy": (tp + tn) / len(y_true),
        "precision": precision,
        "recall": recall,
        "f1": (2 * precision * recall / (precision + recall)) if precision + recall else 0.0,
        "confusion": np.array([[tn, fp], [fn, tp]]),
        "rows": len(X),
    }
    return model, metrics


def fit_naive_bayes(X, y):
    values = X.to_numpy(dtype=float)
    labels = y.to_numpy(dtype=int)
    classes = np.array([0, 1])
    means = {}
    variances = {}
    priors = {}
    for label in classes:
        rows = values[labels == label]
        means[label] = rows.mean(axis=0)
        variances[label] = rows.var(axis=0) + 1e-6
        priors[label] = len(rows) / len(values)
    return {
        "type": "gaussian_naive_bayes",
        "feature_names": list(X.columns),
        "classes": classes,
        "means": means,
        "variances": variances,
        "priors": priors,
    }


def predict(model, X):
    values = X.reindex(columns=model["feature_names"]).to_numpy(dtype=float)
    scores = []
    for label in model["classes"]:
        mean = model["means"][label]
        variance = model["variances"][label]
        log_likelihood = -0.5 * np.sum(
            np.log(2 * np.pi * variance)
            + ((values - mean) ** 2) / variance,
            axis=1,
        )
        scores.append(np.log(model["priors"][label]) + log_likelihood)
    scores = np.vstack(scores).T
    return model["classes"][np.argmax(scores, axis=1)]


def predict_probability(model, X):
    values = X.reindex(columns=model["feature_names"]).to_numpy(dtype=float)
    scores = []
    for label in model["classes"]:
        mean = model["means"][label]
        variance = model["variances"][label]
        log_likelihood = -0.5 * np.sum(
            np.log(2 * np.pi * variance)
            + ((values - mean) ** 2) / variance,
            axis=1,
        )
        scores.append(np.log(model["priors"][label]) + log_likelihood)
    scores = np.vstack(scores).T
    scores -= np.max(scores, axis=1, keepdims=True)
    probabilities = np.exp(scores)
    probabilities /= probabilities.sum(axis=1, keepdims=True)
    return probabilities[:, 1]


st.title("SentinelAI", icon=":material/shield:")
st.caption("Network intrusion detection dashboard")

model = load_model()

with st.sidebar:
    st.markdown("## :material/shield: SentinelAI")
    st.caption("Cybersecurity threat detection")
    st.divider()
    if model is None:
        st.error("Model is not available")
    else:
        st.success("Model ready")
    st.caption("Gaussian Naive Bayes classifier")

if model is None:
    st.warning("The saved model is missing or invalid.")
    if st.button("Train model now", type="primary", icon=":material/model_training:"):
        with st.spinner("Training the model. This may take a few minutes..."):
            model, metrics = train_model()
        st.success(
            f"Model trained on {metrics['rows']:,} records "
            f"with {metrics['accuracy']:.1%} accuracy."
        )
        st.rerun()

try:
    df = load_dataset()
except Exception as exc:
    st.error(f"Unable to load the network traffic dataset: {exc}")
    st.stop()

feature_columns = [col for col in df.columns if col != TARGET_COLUMN]

overview_tab, detection_tab, data_tab = st.tabs(
    ["Overview", "Threat detection", "Dataset"]
)

with overview_tab:
    benign_count = int((df[TARGET_COLUMN].astype(str).str.strip() == "BENIGN").sum())
    attack_count = int(len(df) - benign_count)
    labels = df[TARGET_COLUMN].astype(str).str.strip()

    with st.container(horizontal=True):
        st.metric("Traffic records", f"{len(df):,}", border=True)
        st.metric("Benign flows", f"{benign_count:,}", border=True)
        st.metric("Malicious flows", f"{attack_count:,}", border=True)
        st.metric("Features", str(len(feature_columns)), border=True)

    left, right = st.columns(2)
    with left:
        with st.container(border=True):
            st.subheader("Traffic classification")
            label_counts = labels.value_counts().head(8).rename_axis("Class").reset_index(
                name="Records"
            )
            st.bar_chart(label_counts, x="Class", y="Records", alt="Network traffic by classification")
    with right:
        with st.container(border=True):
            st.subheader("Model status")
            status = "Ready" if model is not None else "Training required"
            st.table(
                {
                    "Model": "Gaussian Naive Bayes",
                    "Status": status,
                    "Binary classes": "Benign / Malicious",
                    "Feature count": str(len(feature_columns)),
                },
                border="horizontal",
                width="content",
            )

with detection_tab:
    if model is None:
        st.info("Train or restore a valid model to enable prediction.")
    else:
        st.subheader("Analyze a network flow")
        uploaded = st.file_uploader(
            "Upload a CSV containing network-flow features",
            type=["csv"],
        )

        if uploaded is not None:
            try:
                input_df = clean_columns(pd.read_csv(uploaded, low_memory=False))
                if TARGET_COLUMN in input_df.columns:
                    input_df = input_df.drop(columns=[TARGET_COLUMN])
                input_df = input_df.reindex(columns=model["feature_names"])
                input_df = input_df.apply(pd.to_numeric, errors="coerce")
                input_df = input_df.replace([float("inf"), float("-inf")], float("nan"))
                input_df = input_df.fillna(
                    df[feature_columns].median(numeric_only=True).reindex(input_df.columns)
                )
                predictions = predict(model, input_df)
                probabilities = predict_probability(model, input_df)
                result = input_df.copy()
                result["Prediction"] = [
                    "Malicious" if value == 1 else "Benign" for value in predictions
                ]
                result["Malicious probability"] = probabilities

                malicious_count = int((predictions == 1).sum())
                benign_count = int((predictions == 0).sum())
                with st.container(horizontal=True):
                    st.metric("Flows analyzed", f"{len(result):,}", border=True)
                    st.metric("Benign", f"{benign_count:,}", border=True)
                    st.metric("Malicious", f"{malicious_count:,}", border=True)

                st.dataframe(
                    result[["Prediction", "Malicious probability"]],
                    hide_index=True,
                    alt="Predicted classifications for uploaded network flows",
                    column_config={
                        "Malicious probability": st.column_config.ProgressColumn(
                            "Malicious probability",
                            min_value=0,
                            max_value=1,
                            format="%.1%",
                        )
                    },
                )
            except Exception as exc:
                st.error(f"Prediction failed: {exc}")
        else:
            st.caption("You can also analyze a real row from the dataset:")
            row_number = st.slider(
                "Dataset row",
                min_value=0,
                max_value=min(len(df) - 1, 999),
                value=0,
            )
            row_df = df.iloc[[row_number]][feature_columns].apply(
                pd.to_numeric, errors="coerce"
            )
            row_df = row_df.replace([float("inf"), float("-inf")], float("nan"))
            row_df = row_df.fillna(df[feature_columns].median(numeric_only=True))
            if st.button("Run detection", type="primary", icon=":material/query_stats:"):
                prediction = predict(model, row_df)[0]
                probability = predict_probability(model, row_df)[0]
                if prediction == 1:
                    st.error(
                        f"Malicious traffic detected — probability {probability:.1%}"
                    )
                else:
                    st.success(
                        f"Benign traffic detected — malicious probability {probability:.1%}"
                    )

with data_tab:
    with st.container(border=True):
        st.subheader("Dataset explorer")
        st.dataframe(
            df.head(500),
            height=420,
            hide_index=True,
            alt="First 500 rows of the cleaned network traffic dataset",
        )