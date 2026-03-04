# Smart Railway Resource Planning System

A comprehensive Streamlit web application that helps railway planners optimize resource allocation by predicting passenger demand, visualizing operational metrics, and providing intelligent recommendations for train and coach allocation.

## Project Structure
```
smart_railway_system/
├── app.py                          # Main Streamlit application
├── requirements.txt                # Python dependencies
├── data/
│   └── generate_sample_data.py     # Script to create synthetic railway data
├── modules/
│   ├── data_loader.py              # Data loading and preprocessing
│   ├── demand_predictor.py         # Demand forecasting models
│   └── resource_recommender.py     # Resource allocation logic
└── config.py                       # Configuration and constants
```

## Setup Instructions

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the application**:
   ```bash
   streamlit run app.py
   ```

## Features

- **Dashboard**: Real-time KPIs and trend analysis
- **Demand Analysis**: Hourly, weekly, and route-specific patterns
- **Resource Recommendations**: Coach optimization and train scheduling
- **Prediction Engine**: Demand forecasting and resource planning
- **Data Overview**: Statistical summary and quality check
