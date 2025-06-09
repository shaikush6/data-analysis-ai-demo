import pandas as pd
import os

def load_csv(file_path):
    """Loads data from a CSV file into a pandas DataFrame."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Data file not found at: {file_path}")

    df = pd.read_csv(file_path, header=0)
    print(f"Loaded CSV with columns: {list(df.columns)}")
    print(f"Data shape: {df.shape}")
    return df

def load_json(file_path):
    """Loads data from a JSON file into a pandas DataFrame."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Data file not found at: {file_path}")

    df = pd.read_json(file_path)
    return df

# Add more loaders as needed (e.g., load_excel)
