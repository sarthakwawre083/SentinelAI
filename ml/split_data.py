
import pandas as pd

from sklearn.model_selection import train_test_split

# Load prepared dataset
file_path = "data/Wednesday-workingHours.pcap_ISCX.csv"

df = pd.read_csv(file_path, low_memory=False)

# Clean column names
df.columns = (
    df.columns
    .str.strip()
    .str.replace(" ", "_")
    .str.replace(r"[^A-Za-z0-9_]", "", regex=True)
)

# Replace infinite values
df = df.replace([float("inf"), float("-inf")], float("nan"))

# Remove duplicate records
df = df.drop_duplicates()

# Separate features and labels
X = df.drop(columns=["Label"])
y = df["Label"].str.strip()

# Binary classification
y = y.apply(lambda label: 0 if label == "BENIGN" else 1)

# Split dataset into training and testing
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# Display results
print("Dataset splitting completed!")

print("\nTraining features:", X_train.shape)
print("Testing features:", X_test.shape)

print("\nTraining labels:")
print(y_train.value_counts())

print("\nTesting labels:")
print(y_test.value_counts())
