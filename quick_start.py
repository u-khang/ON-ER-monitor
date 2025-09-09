#!/usr/bin/env python3
"""
quick start script for er wait time analysis project
this script sets up the project and runs the data acquisition and database setup
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(command, description):
    """run a command and handle errors"""
    print(f"\n🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully!")
        if result.stdout:
            print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error during {description}:")
        print(f"Command: {command}")
        print(f"Error: {e.stderr}")
        return False

def main():
    """main function to set up the project"""
    print("🏥 ER Wait Time Analysis Project - Quick Start")
    print("=" * 60)
    
    # check if we're in the right directory
    if not os.path.exists("requirements.txt"):
        print("❌ Please run this script from the project root directory")
        sys.exit(1)
    
    # step 1: install dependencies
    print("\n📦 Step 1: Installing Python dependencies...")
    if not run_command("pip install -r requirements.txt", "Installing dependencies"):
        print("⚠️  Some dependencies might have failed to install. Please check manually.")
    
    # step 2: run data acquisition
    print("\n📊 Step 2: Generating sample data...")
    if not run_command("python scripts/data_acquisition.py", "Data acquisition"):
        print("❌ Data acquisition failed. Please check the script.")
        sys.exit(1)
    
    # step 3: set up database
    print("\n🗄️  Step 3: Setting up database...")
    if not run_command("python scripts/setup_database.py", "Database setup"):
        print("❌ Database setup failed. Please check the script.")
        sys.exit(1)
    
    # step 4: verify setup
    print("\n✅ Step 4: Verifying setup...")
    
    # check if database exists
    if os.path.exists("database/er_wait_times.db"):
        print("✅ Database created successfully")
    else:
        print("❌ Database not found")
        sys.exit(1)
    
    # check if data files exist
    if os.path.exists("data/processed") and os.listdir("data/processed"):
        print("✅ Processed data files created")
    else:
        print("❌ Processed data files not found")
        sys.exit(1)
    
    print("\n🎉 Project setup completed successfully!")
    print("\n" + "=" * 60)
    print("🚀 NEXT STEPS:")
    print("=" * 60)
    print("1. 📊 Run the Jupyter notebook for analysis:")
    print("   jupyter notebook notebooks/er_wait_times_analysis.ipynb")
    print()
    print("2. 🖥️  Launch the interactive dashboard:")
    print("   streamlit run scripts/dashboard.py")
    print()
    print("3. 📁 Explore the project structure:")
    print("   - data/raw/ - Raw data files")
    print("   - data/processed/ - Cleaned data files")
    print("   - database/ - SQLite database")
    print("   - notebooks/ - Jupyter notebooks")
    print("   - scripts/ - Python scripts")
    print("   - visualizations/ - Generated charts")
    print()
    print("4. 📖 Read the README.md for detailed information")
    print("=" * 60)

if __name__ == "__main__":
    main()
