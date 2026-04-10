import json
import os
import pandas as pd
from datetime import datetime

JSON_FILE = 'profiles.json'
CSV_FILE = 'profiles.csv'

def save_to_json(data):
    """
    Appends the profile data to a JSON file.
    """
    profiles = []
    if os.path.exists(JSON_FILE):
        try:
            with open(JSON_FILE, 'r') as f:
                profiles = json.load(f)
        except (json.JSONDecodeError, IOError):
            profiles = []
    
    profiles.append(data)
    
    with open(JSON_FILE, 'w') as f:
        json.dump(profiles, f, indent=4)

def save_to_csv(data):
    """
    Appends the profile data to a CSV file using pandas.
    """
    # Flatten data for CSV if needed (though our structure is flat except for skills)
    df_data = data.copy()
    if isinstance(df_data.get('skills'), list):
        df_data['skills'] = ', '.join(df_data['skills'])
    
    df = pd.DataFrame([df_data])
    
    # Append to CSV: use header=True if file doesn't exist, else False
    header = not os.path.exists(CSV_FILE)
    
    df.to_csv(CSV_FILE, mode='a', index=False, header=header)

def save_profile(profile_data):
    """
    Main entry point for saving profile data.
    Adds a timestamp and calls JSON/CSV storage functions.
    """
    profile_data['timestamp'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    save_to_json(profile_data)
    save_to_csv(profile_data)
    
    return profile_data
