
import os
import pandas as pd
import joblib

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

# File paths
DATA_PATH = "data/split"
MODEL_PATH = "models"

os.makedirs(MODEL_PATH, exist_ok=True)

print("Loading training and testing datasets...")

# Load data
X_train = pd.read_csv(f"{DATA_PATH}/X_train.csv")
X_test = pd.read_csv(f"{DATA_PATH}/X_test.csv")

y_train = pd.read_csv(f"{DATA_PATH}/y_train.csv").iloc[:, 0]
y_test = pd.read_csv(f"{DATA_PATH}/y_test.csv").iloc[:, 0]

print("Training shape:", X_train.shape)
print("Testing shape:", X_test.shape)

# Initialize Random Forest
print("\nInitializing Random Forest...")

model = RandomForestClassifier(
    n_estimators=50,
    max_depth=20,
    min_samples_leaf=2,
    max_samples=100000,
    class_weight="balanced_subsample",
    random_state=42,
    n_jobs=-1
)

# Train model
print("\nTraining model...")

model.fit(X_train, y_train)

print("Training completed!")

# Predictions
print("\nEvaluating model...")

y_pred = model.predict(X_test)

# Evaluation metrics
accuracy = accuracy_score(y_test, y_pred)

print("\nAccuracy:", accuracy)

print("\nClassification Report:")
print(
    classification_report(
        y_test,
        y_pred,
        zero_division=0
    )
)

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

# Save model
model_file = os.path.join(
    MODEL_PATH,
    "sentinel_random_forest.joblib"
)

joblib.dump(model, model_file)

print("\nModel saved successfully!")
print("Location:", model_file)
