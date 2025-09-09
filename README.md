# Ontario ER Monitor
Use real-world healthcare data to compare emergency room wait times across selected Ontario hospitals and uncover trends or disparities.

## Project Structure
```
├── data/                   # Raw and processed data files
│   ├── raw/               # Original data downloads
│   └── processed/         # Cleaned and processed data
├── notebooks/             # Jupyter notebooks for analysis
├── scripts/               # Python scripts for data processing
├── database/              # SQLite database files
├── visualizations/        # Generated charts and plots
├── reports/               # Final reports and presentations
└── requirements.txt       # Python dependencies
```

## Setup Instructions

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Data Acquisition
Run the data acquisition script to download ER wait time data:
```bash
python scripts/data_acquisition.py
```

### 3. Database Setup
Load data into SQLite database:
```bash
python scripts/setup_database.py
```

### 4. Exploratory Analysis
Open and run the Jupyter notebook:
```bash
jupyter notebook notebooks/er_wait_times_analysis.ipynb
```

### 5. Interactive Dashboard
Launch the Streamlit dashboard:
```bash
streamlit run scripts/dashboard.py
```

## Data Sources
- Health Quality Ontario (HQO)
- Canadian Institute for Health Information (CIHI)
- Ontario Ministry of Health

## Tools Used
- **Python**: pandas, numpy, matplotlib, seaborn, plotly
- **Database**: SQLite
- **Visualization**: Streamlit, Plotly
- **Analysis**: Jupyter Notebooks

## Key Metrics
- Average wait times by hospital
- Wait time trends over time
- Regional comparisons
- Seasonal patterns
- Performance rankings

## Analysis Workflow
1. **Data Acquisition** → Download and validate data
2. **Data Storage** → Load into SQLite database
3. **Data Cleaning** → Handle missing values and standardize formats
4. **Exploratory Analysis** → Discover patterns and insights
5. **Visualization** → Create interactive dashboards
6. **Reporting** → Generate insights and recommendations
