import os
from notion_client import Client
from dotenv import load_dotenv
import json

# Load environment variables
load_dotenv()

NOTION_API_KEY = os.getenv("NOTION_API_KEY")
NOTION_DATABASE_ID = os.getenv("NOTION_DATABASE_ID")

if not NOTION_API_KEY or not NOTION_DATABASE_ID:
    print("Error: NOTION_API_KEY or NOTION_DATABASE_ID not found in environment variables.")
    exit(1)

client = Client(auth=NOTION_API_KEY)

try:
    print(f"Retrieving database: {NOTION_DATABASE_ID}...")
    database = client.databases.retrieve(database_id=NOTION_DATABASE_ID)
    
    # Check for data_sources (New API Model 2025-09-03)
    if 'data_sources' in database and database['data_sources']:
        print("\nDatabase uses new Data Source model.")
        data_source_summary = database['data_sources'][0]
        data_source_id = data_source_summary['id']
        print(f"Found Data Source ID: {data_source_id}")
        
        print(f"Retrieving Data Source: {data_source_id}...")
        data_source = client.data_sources.retrieve(data_source_id=data_source_id)
        
        if 'properties' in data_source:
            print("\nProperties found in Data Source:")
            print(json.dumps(data_source['properties'], indent=2))
        else:
            print("\nNo properties found in Data Source.")
            
    elif 'properties' in database:
        # Old API Model
        print("\nProperties found in Database object (Legacy Model):")
        print(json.dumps(database['properties'], indent=2))
    else:
        print("\nNo properties or data_sources found.")
        print("Full response:")
        print(json.dumps(database, indent=2))

except Exception as e:
    print(f"An error occurred: {e}")
