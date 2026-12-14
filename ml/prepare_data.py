
import pandas as pd

# Load the original dataset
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
target_column = "Label"

X = df.drop(columns=[target_column])
y = df[target_column].str.strip()

# Convert labels into binary classes
y = y.apply(lambda label: 0 if label == "BENIGN" else 1)

# Display results
print("Data preparation completed!")
print("Features shape:", X.shape)
print("Labels shape:", y.shape)

print("\nClass distribution:")
print(y.value_counts())

print("\nMissing values in features:")
print(X.isnull().sum().sum())
