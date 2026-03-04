"""
Configuration and constants for the railway system.
"""

# App Configuration
APP_TITLE = "Smart Railway Resource Planning System"
APP_ICON = "🚂"

# Data Configuration
DEFAULT_DATA_PATH = "data/railway_data.csv"
SAMPLE_DATA_RECORDS = 5000

# Visualization Configuration
PLOT_HEIGHT = 500
PLOT_COLOR_PALETTE = "viridis"

# Thresholds and Parameters
OCCUPANCY_ALERT_THRESHOLD = 0.85
TARGET_OCCUPANCY_RATE = 0.75
SEAT_PER_COACH = 60

# Routes (for demo)
DEFAULT_ROUTES = [
    "Mumbai-Delhi",
    "Delhi-Bangalore",
    "Mumbai-Bangalore",
    "Chennai-Hyderabad",
    "Kolkata-Delhi",
    "Mumbai-Chennai",
    "Delhi-Hyderabad",
]

# Metrics Colors
COLOR_GOOD = "#2ecc71"      # Green
COLOR_WARNING = "#f39c12"   # Orange
COLOR_CRITICAL = "#e74c3c"  # Red
