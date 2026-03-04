"""
Generate synthetic railway operational data for demonstration.
Creates a realistic dataset spanning 3-6 months with patterns:
- Peak hour traffic (6-9 AM, 5-8 PM)
- Weekend surge patterns
- Holiday variations
- Seasonal trends
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def generate_railway_data(
    num_records=5000,
    start_date='2024-01-01',
    end_date='2024-06-30',
    routes=None,
    seed=42
):
    """
    Generate synthetic railway dataset.
    
    Parameters:
    - num_records: Number of journey records to generate
    - start_date: Dataset start date
    - end_date: Dataset end date
    - routes: List of railway routes (default: major Indian routes)
    - seed: Random seed for reproducibility
    
    Returns:
    - DataFrame with railway operational data
    """
    
    if routes is None:
        routes = [
            "Mumbai-Delhi",
            "Delhi-Bangalore",
            "Mumbai-Bangalore",
            "Chennai-Hyderabad",
            "Kolkata-Delhi",
            "Mumbai-Chennai",
            "Delhi-Hyderabad",
        ]
    
    np.random.seed(seed)
    random.seed(seed)
    
    # Generate date range
    date_range = pd.date_range(start_date, end_date, freq='H')
    
    data = []
    
    for _ in range(num_records):
        departure_dt = random.choice(date_range)
        route = random.choice(routes)
        
        # Determine time-based patterns
        hour = departure_dt.hour
        day_of_week = departure_dt.day_name()
        is_weekend = day_of_week in ['Saturday', 'Sunday']
        
        # Holiday list (example)
        holidays = ['2024-01-26', '2024-03-08', '2024-04-17', '2024-05-23']
        is_holiday = departure_dt.strftime('%Y-%m-%d') in holidays
        
        # Base demand (affected by time, day, season)
        base_demand = 400
        
        # Peak hour multiplier (6-9 AM, 5-8 PM)
        if hour in [6, 7, 8, 17, 18, 19]:
            time_multiplier = np.random.uniform(1.3, 1.6)
        # Night hours (less demand)
        elif hour in [0, 1, 2, 3, 4, 5]:
            time_multiplier = np.random.uniform(0.3, 0.5)
        else:
            time_multiplier = np.random.uniform(0.8, 1.2)
        
        # Weekend surge
        if is_weekend:
            time_multiplier *= 1.2
        
        # Holiday surge
        if is_holiday:
            time_multiplier *= 1.4
        
        passenger_count = int(base_demand * time_multiplier + np.random.normal(0, 30))
        passenger_count = max(50, min(700, passenger_count))  # Clip between reasonable bounds
        
        # Seat capacity and coaches
        num_coaches = random.randint(8, 16)
        seat_capacity = num_coaches * 60 + random.randint(0, 100)
        
        occupancy_rate = min(1.0, passenger_count / seat_capacity)
        
        # Platform assignment (typically 1-10)
        platform_number = random.randint(1, 10)
        
        # Delay (most trains on time, some with minor delays)
        if random.random() < 0.15:  # 15% have delays
            delay_minutes = np.random.exponential(scale=20) + 2
        else:
            delay_minutes = 0
        
        # Season
        month = departure_dt.month
        if month in [12, 1, 2]:
            season = "winter"
        elif month in [3, 4, 5]:
            season = "summer"
        else:
            season = "monsoon"
        
        # Arrival time (2-8 hours journey, typically 8-10 hours)
        journey_duration = random.randint(480, 600)  # minutes
        arrival_dt = departure_dt + timedelta(minutes=journey_duration)
        
        data.append({
            'train_id': f"TR{random.randint(1000, 9999)}",
            'route': route,
            'departure_time': departure_dt,
            'arrival_time': arrival_dt,
            'passenger_count': passenger_count,
            'seat_capacity': seat_capacity,
            'num_coaches': num_coaches,
            'platform_number': platform_number,
            'occupancy_rate': round(occupancy_rate, 2),
            'day_of_week': day_of_week,
            'is_weekend': is_weekend,
            'is_holiday': is_holiday,
            'delay_minutes': round(delay_minutes, 1),
            'season': season,
        })
    
    df = pd.DataFrame(data)
    return df.sort_values('departure_time').reset_index(drop=True)


if __name__ == "__main__":
    # Generate and save data
    df = generate_railway_data(num_records=5000)
    df.to_csv('railway_data.csv', index=False)
    print(f"Generated {len(df)} records")
    print(df.head())
