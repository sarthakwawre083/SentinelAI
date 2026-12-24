from pathlib import Path

import joblib
import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "Wednesday-workingHours.pcap_ISCX.csv"
MODEL_PATH = BASE_DIR / "models" / "sentinel_random_forest.joblib"


df = pd.read_csv(DATA_PATH, low_memory=False)
df.columns = (
    df.columns.str.strip()
    .str.replace(" ", "_", regex=False)
    .str.replace(r"[^A-Za-z0-9_]", "", regex=True)
)
df = df.replace([np.inf, -np.inf], np.nan).drop_duplicates()

y = df["Label"].astype(str).str.strip().map(
    lambda label: 0 if label == "BENIGN" else 1
)
X = df.drop(columns=["Label"]).apply(pd.to_numeric, errors="coerce")
X = X.replace([np.inf, -np.inf], np.nan).fillna(X.median(numeric_only=True))

if len(X) > 120000:
    rng = np.random.default_rng(42)
    indices = rng.choice(len(X), size=120000, replace=False)
    X = X.iloc[indices]
    y = y.iloc[indices]

values = X.to_numpy(dtype=float)
labels = y.to_numpy(dtype=int)
model = {
    "type": "gaussian_naive_bayes",
    "feature_names": list(X.columns),
    "classes": np.array([0, 1]),
    "means": {},
    "variances": {},
    "priors": {},
}

for label in model["classes"]:
    rows = values[labels == label]
    model["means"][label] = rows.mean(axis=0)
    model["variances"][label] = rows.var(axis=0) + 1e-6
    model["priors"][label] = len(rows) / len(values)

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

predictions = model["classes"][np.argmax(np.vstack(scores).T, axis=1)]
accuracy = float(np.mean(predictions == labels))
tp = int(((labels == 1) & (predictions == 1)).sum())
tn = int(((labels == 0) & (predictions == 0)).sum())
fp = int(((labels == 0) & (predictions == 1)).sum())
fn = int(((labels == 1) & (predictions == 0)).sum())
precision = tp / (tp + fp) if tp + fp else 0.0
recall = tp / (tp + fn) if tp + fn else 0.0

print("\nAccuracy:", accuracy)
print("Precision:", precision)
print("Recall:", recall)
print("Confusion Matrix:\n", np.array([[tn, fp], [fn, tp]]))

MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
joblib.dump(model, MODEL_PATH)
print("\nModel saved successfully!")
print("Location:", MODEL_PATH)
