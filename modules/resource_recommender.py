"""
Resource allocation recommendations based on demand analysis.
"""

import pandas as pd
import numpy as np

class ResourceRecommender:
    """
    Recommends optimal resource allocation (coaches, trains) based on demand.
    """
    
    SEAT_PER_COACH = 60  # Standard coaches have ~60 seats
    OCCUPANCY_THRESHOLD = 0.85  # Alert if occupancy > 85%
    
    def __init__(self):
        self.recommendations = []
    
    def analyze_occupancy_issues(self, df):
        """
        Identify routes/times with overcrowding.
        """
        high_occupancy = df[df['occupancy_rate'] > self.OCCUPANCY_THRESHOLD]
        
        issues = high_occupancy.groupby('route').agg({
            'occupancy_rate': 'mean',
            'passenger_count': 'mean',
            'seat_capacity': 'mean',
            'num_coaches': 'mean',
            'train_id': 'count'
        }).round(2)
        
        issues.columns = [
            'Avg Occupancy', 'Avg Passengers', 'Avg Capacity',
            'Avg Coaches', 'High Occupancy Trains'
        ]
        
        return issues.sort_values('Avg Occupancy', ascending=False)
    
    def recommend_coach_allocation(self, df, target_occupancy=0.75):
        """
        Recommend optimal number of coaches for each route.
        """
        route_analysis = df.groupby('route').agg({
            'passenger_count': 'max',  # Peak passengers
            'num_coaches': 'mean',  # Current average
        }).round(0)
        
        recommendations = []
        
        for route, row in route_analysis.iterrows():
            peak_passengers = row['passenger_count']
            current_coaches = int(row['num_coaches'])
            
            # Calculate recommended coaches
            recommended_coaches = int(np.ceil(
                peak_passengers / (self.SEAT_PER_COACH * target_occupancy)
            ))
            
            coach_difference = recommended_coaches - current_coaches
            
            recommendations.append({
                'Route': route,
                'Current Coaches': current_coaches,
                'Recommended Coaches': recommended_coaches,
                'Change': coach_difference,
                'Peak Passengers': int(peak_passengers),
                'Action': 'Add' if coach_difference > 0 else 'Reduce' if coach_difference < 0 else 'Maintain',
            })
        
        return pd.DataFrame(recommendations).sort_values('Change', ascending=False)
    
    def recommend_additional_trains(self, df, occupancy_threshold=0.90):
        """
        Recommend additional trains for high-demand routes.
        """
        # Find routes with persistent overcrowding
        high_demand = df[df['occupancy_rate'] > occupancy_threshold].groupby('route').agg({
            'train_id': 'count',
            'passenger_count': 'mean',
            'occupancy_rate': 'mean',
        }).round(2)
        
        high_demand.columns = ['High Occupancy Events', 'Avg Passengers', 'Avg Occupancy']
        
        # Recommend trains based on frequency of overcrowding
        high_demand['Recommend Additional Train'] = (
            high_demand['High Occupancy Events'] > high_demand['High Occupancy Events'].quantile(0.75)
        )
        
        return high_demand.sort_values('Avg Occupancy', ascending=False)
    
    def platform_optimization(self, df):
        """
        Analyze platform utilization and suggest improvements.
        """
        platform_usage = df.groupby('platform_number').agg({
            'train_id': 'count',
            'passenger_count': 'mean',
            'occupancy_rate': 'mean',
        }).round(2)
        
        platform_usage.columns = ['Trains Using', 'Avg Passengers', 'Avg Occupancy']
        
        # Identify underutilized and overutilized platforms
        platform_usage['Utilization Status'] = platform_usage['Trains Using'].apply(
            lambda x: 'Underutilized' if x < platform_usage['Trains Using'].quantile(0.25)
            else 'Overutilized' if x > platform_usage['Trains Using'].quantile(0.75)
            else 'Balanced'
        )
        
        return platform_usage.sort_values('Avg Occupancy', ascending=False)
    
    def get_recommendations_summary(self, df):
        """
        Provide a comprehensive summary of recommendations.
        """
        summary = {
            'occupancy_issues': self.analyze_occupancy_issues(df),
            'coach_recommendations': self.recommend_coach_allocation(df),
            'train_recommendations': self.recommend_additional_trains(df),
            'platform_optimization': self.platform_optimization(df),
        }
        
        return summary
    
    def calculate_resource_impact(self, df, coach_change=0, train_addition=0):
        """
        Estimate impact of resource changes (simulation).
        """
        total_passengers = df['passenger_count'].sum()
        total_current_capacity = df['seat_capacity'].sum()
        current_occupancy = total_passengers / total_current_capacity
        
        # Simulate impact
        new_capacity = total_current_capacity + (
            coach_change * self.SEAT_PER_COACH * len(df['train_id'].unique())
        )
        
        new_occupancy = total_passengers / new_capacity if new_capacity > 0 else 1.0
        
        return {
            'current_occupancy': round(current_occupancy, 3),
            'new_occupancy': round(new_occupancy, 3),
            'occupancy_reduction': round(current_occupancy - new_occupancy, 3),
            'additional_capacity': coach_change * self.SEAT_PER_COACH * len(df['train_id'].unique()),
        }
