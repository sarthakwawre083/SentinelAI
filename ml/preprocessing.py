
import pandas as pd
import numpy as np


def load_dataset(file_path):
    """Load the cybersecurity dataset."""
    df = pd.read_csv(file_path, low_memory=False)

    print("Dataset loaded successfully!")
    print("Original shape:", df.shape)

    return df


def clean_column_names(df):
    """Remove unwanted spaces from column names."""
    df = df.copy()

    df.columns = (
        df.columns
        .str.strip()
        .str.replace(" ", "_")
        .str.replace(r"[^A-Za-z0-9_]", "", regex=True)
    )

    return df


def clean_dataset(df):
    """Perform basic dataset cleaning."""
    df = clean_column_names(df)

    # Convert infinite values into missing values
    df.replace([np.inf, -np.inf], np.nan, inplace=True)

    # Remove duplicate rows
    df.drop_duplicates(inplace=True)

    print("Cleaning completed!")
    print("Cleaned shape:", df.shape)
    print("Missing values:", df.isnull().sum().sum())

    return df


if __name__ == "__main__":

    file_path = "data/Wednesday-workingHours.pcap_ISCX.csv"

    df = load_dataset(file_path)

    df = clean_dataset(df)

    print("\nFirst 5 cleaned records:")
    print(df.head())
