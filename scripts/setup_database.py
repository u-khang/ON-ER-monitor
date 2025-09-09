#!/usr/bin/env python3
"""
database setup script for er wait time analysis
creates sqlite database and loads processed data for analysis
"""

import sqlite3
import pandas as pd
import os
from datetime import datetime
import logging

# setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class DatabaseManager:
    def __init__(self, db_path="../database/er_wait_times.db"):
        self.db_path = db_path
        self.db_dir = os.path.dirname(db_path)
        
        # create db dir if it doesn't exist
        os.makedirs(self.db_dir, exist_ok=True)
    
    def create_database(self):
        """create sqlite database with appropriate tables"""
        logger.info(f"creating database at: {self.db_path}")
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # create hospitals table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS hospitals (
                hospital_id INTEGER PRIMARY KEY AUTOINCREMENT,
                hospital_name TEXT UNIQUE NOT NULL,
                region TEXT NOT NULL,
                hospital_type TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # create wait_times table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS wait_times (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                hospital_id INTEGER NOT NULL,
                date DATE NOT NULL,
                wait_time_minutes REAL NOT NULL,
                patient_volume INTEGER,
                year INTEGER,
                month INTEGER,
                day_of_week TEXT,
                is_weekend BOOLEAN,
                wait_time_category TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (hospital_id) REFERENCES hospitals (hospital_id)
            )
        ''')
        
        # create indexes for better query performance
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_wait_times_date ON wait_times(date)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_wait_times_hospital ON wait_times(hospital_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_wait_times_region ON hospitals(region)')
        
        conn.commit()
        conn.close()
        logger.info("database created successfully!")
    
    def load_data_from_csv(self, csv_path):
        """load data from processed csv file into database"""
        logger.info(f"loading data from: {csv_path}")
        
        # read processed data
        df = pd.read_csv(csv_path)
        df['date'] = pd.to_datetime(df['date'])
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # insert hospitals data
        hospitals_df = df[['hospital_name', 'region', 'hospital_type']].drop_duplicates()
        
        for _, row in hospitals_df.iterrows():
            cursor.execute('''
                INSERT OR IGNORE INTO hospitals (hospital_name, region, hospital_type)
                VALUES (?, ?, ?)
            ''', (row['hospital_name'], row['region'], row['hospital_type']))
        
        # get hospital ids
        hospital_ids = {}
        cursor.execute('SELECT hospital_id, hospital_name FROM hospitals')
        for hospital_id, hospital_name in cursor.fetchall():
            hospital_ids[hospital_name] = hospital_id
        
        # insert wait times data
        for _, row in df.iterrows():
            hospital_id = hospital_ids[row['hospital_name']]
            cursor.execute('''
                INSERT INTO wait_times (
                    hospital_id, date, wait_time_minutes, patient_volume,
                    year, month, day_of_week, is_weekend, wait_time_category
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                hospital_id, row['date'].date(), row['wait_time_minutes'],
                row['patient_volume'], row['year'], row['month'],
                row['day_of_week'], row['is_weekend'], row['wait_time_category']
            ))
        
        conn.commit()
        conn.close()
        logger.info("data loaded successfully!")
    
    def get_connection(self):
        """get database connection"""
        return sqlite3.connect(self.db_path)
    
    def run_sample_queries(self):
        """run sample queries to verify data integrity"""
        logger.info("running sample queries...")
        
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # query 1: avg wait times by hospital
        print("\n" + "="*60)
        print("AVERAGE WAIT TIMES BY HOSPITAL")
        print("="*60)
        cursor.execute('''
            SELECT h.hospital_name, h.region, 
                   ROUND(AVG(w.wait_time_minutes), 1) as avg_wait_time,
                   COUNT(*) as record_count
            FROM hospitals h
            JOIN wait_times w ON h.hospital_id = w.hospital_id
            GROUP BY h.hospital_id, h.hospital_name, h.region
            ORDER BY avg_wait_time DESC
            LIMIT 10
        ''')
        
        for row in cursor.fetchall():
            print(f"{row[0]:<40} | {row[1]:<20} | {row[2]:>8} min | {row[3]:>6} records")
        
        # query 2: monthly trends
        print("\n" + "="*60)
        print("MONTHLY AVERAGE WAIT TIMES")
        print("="*60)
        cursor.execute('''
            SELECT month, 
                   ROUND(AVG(wait_time_minutes), 1) as avg_wait_time,
                   COUNT(*) as record_count
            FROM wait_times
            GROUP BY month
            ORDER BY month
        ''')
        
        month_names = ['', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                      'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        
        for row in cursor.fetchall():
            print(f"{month_names[row[0]]:<3} | {row[1]:>8} min | {row[2]:>6} records")
        
        # query 3: regional comparison
        print("\n" + "="*60)
        print("REGIONAL AVERAGE WAIT TIMES")
        print("="*60)
        cursor.execute('''
            SELECT h.region,
                   ROUND(AVG(w.wait_time_minutes), 1) as avg_wait_time,
                   COUNT(DISTINCT h.hospital_name) as hospital_count,
                   COUNT(*) as record_count
            FROM hospitals h
            JOIN wait_times w ON h.hospital_id = w.hospital_id
            GROUP BY h.region
            ORDER BY avg_wait_time DESC
        ''')
        
        for row in cursor.fetchall():
            print(f"{row[0]:<25} | {row[1]:>8} min | {row[2]:>3} hospitals | {row[3]:>6} records")
        
        conn.close()
        print("="*60)
    
    def get_database_stats(self):
        """get database statistics"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # get record counts
        cursor.execute('SELECT COUNT(*) FROM hospitals')
        hospital_count = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM wait_times')
        wait_time_count = cursor.fetchone()[0]
        
        cursor.execute('SELECT MIN(date), MAX(date) FROM wait_times')
        date_range = cursor.fetchone()
        
        conn.close()
        
        stats = {
            'hospitals': hospital_count,
            'wait_time_records': wait_time_count,
            'date_range': f"{date_range[0]} to {date_range[1]}"
        }
        
        print("\n" + "="*50)
        print("DATABASE STATISTICS")
        print("="*50)
        for key, value in stats.items():
            print(f"{key.replace('_', ' ').title()}: {value}")
        print("="*50)
        
        return stats

def main():
    """main function to set up database"""
    logger.info("starting database setup...")
    
    # init database manager
    db_manager = DatabaseManager()
    
    # create database
    db_manager.create_database()
    
    # find the most recent processed data file
    processed_dir = "../data/processed"
    if os.path.exists(processed_dir):
        csv_files = [f for f in os.listdir(processed_dir) if f.endswith('.csv')]
        if csv_files:
            latest_csv = max(csv_files, key=lambda x: os.path.getctime(os.path.join(processed_dir, x)))
            csv_path = os.path.join(processed_dir, latest_csv)
            
            # load data
            db_manager.load_data_from_csv(csv_path)
            
            # show database stats
            db_manager.get_database_stats()
            
            # run sample queries
            db_manager.run_sample_queries()
        else:
            logger.warning("no processed csv files found. please run data_acquisition.py first.")
    else:
        logger.warning("processed data directory not found. please run data_acquisition.py first.")
    
    logger.info("database setup completed!")

if __name__ == "__main__":
    main()
