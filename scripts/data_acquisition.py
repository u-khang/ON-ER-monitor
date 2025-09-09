#!/usr/bin/env python3
"""
er wait time data acquisition script
downloads and processes emergency room wait time data from ontario healthcare sources
"""

import pandas as pd
import requests
import os
from datetime import datetime, timedelta
import logging

# setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ERDataAcquisition:
    def __init__(self, data_dir="../data"):
        self.data_dir = data_dir
        self.raw_data_dir = os.path.join(data_dir, "raw")
        self.processed_data_dir = os.path.join(data_dir, "processed")
        
        # create dirs if they don't exist
        os.makedirs(self.raw_data_dir, exist_ok=True)
        os.makedirs(self.processed_data_dir, exist_ok=True)
    
    def download_sample_data(self):
        """
        create sample data for demo purposes
        in a real project, this would download from actual data sources
        """
        logger.info("creating sample er wait time data...")
        
        # sample ontario hospitals
        hospitals = [
            "Toronto General Hospital", "Sunnybrook Health Sciences Centre",
            "Mount Sinai Hospital", "St. Michael's Hospital", "North York General Hospital",
            "Scarborough Health Network - General", "Trillium Health Partners - Mississauga",
            "Hamilton Health Sciences - General", "London Health Sciences Centre",
            "Ottawa Hospital - General Campus", "Kingston General Hospital",
            "Windsor Regional Hospital", "Thunder Bay Regional Health Sciences Centre",
            "Sudbury Regional Hospital", "Health Sciences North"
        ]
        
        # gen sample data for past 12 months
        start_date = datetime.now() - timedelta(days=365)
        dates = pd.date_range(start=start_date, end=datetime.now(), freq='D')
        
        data = []
        for hospital in hospitals:
            for date in dates:
                # sim realistic wait times (in minutes)
                base_wait = 120  # base wait time
                seasonal_factor = 1 + 0.3 * np.sin(2 * np.pi * date.timetuple().tm_yday / 365)
                day_of_week_factor = 1.2 if date.weekday() < 5 else 0.8  # weekends are better
                random_factor = np.random.normal(1, 0.3)
                
                wait_time = max(30, base_wait * seasonal_factor * day_of_week_factor * random_factor)
                
                data.append({
                    'hospital_name': hospital,
                    'date': date,
                    'wait_time_minutes': round(wait_time, 1),
                    'region': self._get_region(hospital),
                    'hospital_type': self._get_hospital_type(hospital),
                    'patient_volume': np.random.randint(50, 200)
                })
        
        df = pd.DataFrame(data)
        
        # save raw data
        raw_file = os.path.join(self.raw_data_dir, f"er_wait_times_raw_{datetime.now().strftime('%Y%m%d')}.csv")
        df.to_csv(raw_file, index=False)
        logger.info(f"raw data saved to: {raw_file}")
        
        return df
    
    def _get_region(self, hospital_name):
        """assign region based on hospital name"""
        if any(city in hospital_name for city in ["Toronto", "North York", "Scarborough", "Mississauga"]):
            return "Greater Toronto Area"
        elif "Hamilton" in hospital_name:
            return "Hamilton-Niagara"
        elif "London" in hospital_name:
            return "Southwestern Ontario"
        elif "Ottawa" in hospital_name:
            return "Eastern Ontario"
        elif "Kingston" in hospital_name:
            return "Eastern Ontario"
        elif "Windsor" in hospital_name:
            return "Southwestern Ontario"
        elif "Thunder Bay" in hospital_name:
            return "Northern Ontario"
        elif "Sudbury" in hospital_name:
            return "Northern Ontario"
        else:
            return "Other"
    
    def _get_hospital_type(self, hospital_name):
        """assign hospital type based on name"""
        if any(keyword in hospital_name for keyword in ["General", "Health Sciences", "Regional"]):
            return "General Hospital"
        elif "Health Sciences" in hospital_name:
            return "Teaching Hospital"
        else:
            return "Community Hospital"
    
    def clean_data(self, df):
        """
        clean and preprocess the data
        """
        logger.info("cleaning and preprocessing data...")
        
        # convert date column
        df['date'] = pd.to_datetime(df['date'])
        
        # handle any missing values
        df = df.dropna(subset=['wait_time_minutes'])
        
        # remove outliers (wait times > 8 hours or < 5 minutes)
        df = df[(df['wait_time_minutes'] >= 5) & (df['wait_time_minutes'] <= 480)]
        
        # add derived columns
        df['year'] = df['date'].dt.year
        df['month'] = df['date'].dt.month
        df['day_of_week'] = df['date'].dt.day_name()
        df['is_weekend'] = df['date'].dt.weekday >= 5
        
        # categorize wait times
        def categorize_wait_time(minutes):
            if minutes < 60:
                return "Under 1 hour"
            elif minutes < 120:
                return "1-2 hours"
            elif minutes < 240:
                return "2-4 hours"
            else:
                return "Over 4 hours"
        
        df['wait_time_category'] = df['wait_time_minutes'].apply(categorize_wait_time)
        
        # save processed data
        processed_file = os.path.join(self.processed_data_dir, f"er_wait_times_processed_{datetime.now().strftime('%Y%m%d')}.csv")
        df.to_csv(processed_file, index=False)
        logger.info(f"processed data saved to: {processed_file}")
        
        return df
    
    def get_data_summary(self, df):
        """gen summary stats"""
        logger.info("generating data summary...")
        
        summary = {
            'total_records': len(df),
            'date_range': f"{df['date'].min().strftime('%Y-%m-%d')} to {df['date'].max().strftime('%Y-%m-%d')}",
            'hospitals_count': df['hospital_name'].nunique(),
            'regions_count': df['region'].nunique(),
            'avg_wait_time': round(df['wait_time_minutes'].mean(), 1),
            'median_wait_time': round(df['wait_time_minutes'].median(), 1),
            'min_wait_time': round(df['wait_time_minutes'].min(), 1),
            'max_wait_time': round(df['wait_time_minutes'].max(), 1)
        }
        
        print("\n" + "="*50)
        print("DATA SUMMARY")
        print("="*50)
        for key, value in summary.items():
            print(f"{key.replace('_', ' ').title()}: {value}")
        print("="*50)
        
        return summary

def main():
    """main function to run data acquisition"""
    logger.info("starting er wait time data acquisition...")
    
    # init data acquisition
    data_acq = ERDataAcquisition()
    
    # download sample data (replace with actual data source in production)
    df_raw = data_acq.download_sample_data()
    
    # clean and process data
    df_processed = data_acq.clean_data(df_raw)
    
    # gen summary
    summary = data_acq.get_data_summary(df_processed)
    
    logger.info("data acquisition completed successfully!")
    return df_processed

if __name__ == "__main__":
    import numpy as np
    main()
