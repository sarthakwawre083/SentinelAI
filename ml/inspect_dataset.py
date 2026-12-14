
import pandas as pd

# Dataset location
file_path = "data/Wednesday-workingHours.pcap_ISCX.csv"

# Load dataset
df = pd.read_csv(file_path, low_memory=False)

# Display basic information
print("\n========== DATASET INFORMATION ==========")
print("Dataset shape:", df.shape)

print("\n========== FIRST 5 ROWS ==========")
print(df.head())

print("\n========== COLUMN NAMES ==========")
print(df.columns.tolist())

print("\n========== DATA TYPES ==========")
print(df.dtypes)

print("\n========== MISSING VALUES ==========")
print(df.isnull().sum().sum())

print("\n========== ATTACK LABELS ==========")
print(df.iloc[:, -1].value_counts())
