"""
Data loading, validation, and preprocessing utilities.
"""

import pandas as pd
import numpy as np
from datetime import datetime

def load_data(file_path):
    """
    Load railway data from CSV or Excel file.
    
    Parameters:
    - file_path: Path to the data file
    
    Returns:
    - Processed DataFrame
    """
    if file_path.endswith('.csv'):
        df = pd.read_csv(file_path)
    elif file_path.endswith(('.xlsx', '.xls')):
        df = pd.read_excel(file_path)
    else:
        raise ValueError("Unsupported file format. Use CSV or Excel.")
    
    return preprocess_data(df)


def preprocess_data(df):
    """
    Clean and prepare data for analysis.
    """
    # Convert datetime columns
    df['departure_time'] = pd.to_datetime(df['departure_time'])
    df['arrival_time'] = pd.to_datetime(df['arrival_time'])
    
    # Ensure numeric columns
    numeric_cols = ['passenger_count', 'seat_capacity', 'num_coaches', 
                    'platform_number', 'occupancy_rate', 'delay_minutes']
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    
    # Handle missing values
    df = df.dropna(subset=['train_id', 'route', 'departure_time', 'passenger_count'])
    df['delay_minutes'] = df['delay_minutes'].fillna(0)
    df['is_holiday'] = df['is_holiday'].fillna(False)
    df['is_weekend'] = df['is_weekend'].fillna(False)
    
    # Recalculate occupancy rate if missing
    if df['occupancy_rate'].isna().any():
        df['occupancy_rate'] = df['passenger_count'] / df['seat_capacity']
    
    return df


def get_data_summary(df):
    """Return summary statistics about the dataset."""
    return {
        'total_records': len(df),
        'date_range': f"{df['departure_time'].min()} to {df['departure_time'].max()}",
        'total_routes': df['route'].nunique(),
        'total_trains': df['train_id'].nunique(),
        'avg_passengers': df['passenger_count'].mean(),
        'avg_occupancy': df['occupancy_rate'].mean(),
    }
