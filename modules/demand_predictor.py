"""
Demand forecasting and pattern analysis.
Includes simple ML models suitable for entry-level implementation.
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score

class DemandPredictor:
    """
    Predicts passenger demand based on historical patterns.
    """
    
    def __init__(self, model_type='random_forest'):
        """
        Initialize the demand predictor.
        
        Parameters:
        - model_type: 'random_forest' or 'linear'
        """
        self.model_type = model_type
        self.model = None
        self.scaler = StandardScaler()
        self.feature_names = None
        
    def prepare_features(self, df):
        """
        Extract features for demand prediction.
        """
        df_processed = df.copy()
        
        # Temporal features
        df_processed['hour'] = df_processed['departure_time'].dt.hour
        df_processed['day_of_month'] = df_processed['departure_time'].dt.day
        df_processed['month'] = df_processed['departure_time'].dt.month
        df_processed['week_of_year'] = df_processed['departure_time'].dt.isocalendar().week
        
        # Categorical to numeric
        route_mapping = {route: idx for idx, route in enumerate(df_processed['route'].unique())}
        df_processed['route_encoded'] = df_processed['route'].map(route_mapping)
        
        season_mapping = {'winter': 0, 'summer': 1, 'monsoon': 2}
        df_processed['season_encoded'] = df_processed['season'].map(season_mapping)
        
        # Boolean to numeric
        df_processed['is_weekend'] = df_processed['is_weekend'].astype(int)
        df_processed['is_holiday'] = df_processed['is_holiday'].astype(int)
        
        feature_cols = [
            'hour', 'day_of_month', 'month', 'week_of_year',
            'route_encoded', 'season_encoded', 'is_weekend', 'is_holiday',
            'seat_capacity', 'num_coaches'
        ]
        
        self.feature_names = feature_cols
        return df_processed[feature_cols], df_processed['passenger_count']
    
    def train(self, df, test_size=0.2):
        """
        Train the demand prediction model.
        
        Returns:
        - Dictionary with model performance metrics
        """
        X, y = self.prepare_features(df)
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train model
        if self.model_type == 'random_forest':
            self.model = RandomForestRegressor(
                n_estimators=100,
                max_depth=15,
                random_state=42,
                n_jobs=-1
            )
        else:
            self.model = LinearRegression()
        
        self.model.fit(X_train_scaled, y_train)
        
        # Evaluate
        y_pred = self.model.predict(X_test_scaled)
        mae = mean_absolute_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)
        
        return {
            'mae': mae,
            'r2_score': r2,
            'train_size': len(X_train),
            'test_size': len(X_test),
        }
    
    def predict(self, features_dict):
        """
        Predict passenger demand for given features.
        
        Parameters:
        - features_dict: Dictionary with feature values
        
        Returns:
        - Predicted passenger count
        """
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        
        # Create feature array in correct order
        X = np.array([[features_dict.get(f, 0) for f in self.feature_names]])
        X_scaled = self.scaler.transform(X)
        
        prediction = self.model.predict(X_scaled)[0]
        return max(0, int(prediction))
    
    def get_peak_hours(self, df, route=None):
        """
        Identify peak demand hours for a route.
        """
        filtered_df = df.copy()
        if route:
            filtered_df = filtered_df[filtered_df['route'] == route]
        
        hourly_demand = filtered_df.groupby(
            filtered_df['departure_time'].dt.hour
        )['passenger_count'].mean().sort_values(ascending=False)
        
        return hourly_demand.head(5)
    
    def get_demand_by_route(self, df):
        """
        Get average demand statistics by route.
        """
        route_stats = df.groupby('route').agg({
            'passenger_count': ['mean', 'max', 'min', 'std'],
            'occupancy_rate': 'mean',
            'train_id': 'count'
        }).round(2)
        
        route_stats.columns = [
            'Avg Passengers', 'Peak Passengers', 'Min Passengers',
            'Std Dev', 'Avg Occupancy', 'Total Trains'
        ]
        
        return route_stats.sort_values('Avg Passengers', ascending=False)
