import os
import sys
from notion_client import Client
from dotenv import load_dotenv
import logging

# Setup basic logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_notion_connection():
    print("--- Testing Notion API Connection ---")
    
    # Load environment variables
    load_dotenv()
    
    notion_token = os.getenv("NOTION_API_KEY")
    database_id = os.getenv("NOTION_DATABASE_ID")
    
    if not notion_token:
        print("❌ Error: NOTION_TOKEN not found in environment variables.")
        return
    
    if not database_id:
        print("❌ Error: NOTION_DATABASE_ID not found in environment variables.")
        return
        
    print(f"API Key found: {notion_token[:4]}...{notion_token[-4:]}")
    
    try:
        notion = Client(auth=notion_token)
        
        # 1. Test Authentication (List Users)
        print("\nAttempting to list users (Authentication Check)...")
        users = notion.users.list()
        print("✅ Authentication Successful!")
        print(f"Found {len(users['results'])} users.")
        
        # 2. Test Database Access
        print(f"\nAttempting to retrieve Database ID: {database_id}...")
        db = notion.databases.retrieve(database_id=database_id)
        print("✅ Database Access Successful!")
        
        title = "Untitled"
        if db.get("title"):
             title = "".join([t["plain_text"] for t in db["title"]])
        print(f"Database Title: {title}")
        
        # 3. Validate Schema
        print("\n--- Validating Schema ---")
        
        properties = db.get('properties', {})
        
        # Check if it's a Linked Database (Data Source)
        if not properties and 'data_sources' in db and db['data_sources']:
            data_source_id = db['data_sources'][0]['id']
            print(f"Detected Data Source ID: {data_source_id}")
            print(f"Attempting to retrieve Source Database metadata directly...")
            
            try:
                # Try to retrieve the source database directly using the NEW data_sources endpoint
                # We use notion.request because the SDK might not have this endpoint yet
                print(f"Requesting metadata from: data_sources/{data_source_id}")
                source_db = notion.request(path=f"data_sources/{data_source_id}", method="GET")
                
                print("✅ Source Database Access Successful!")
                properties = source_db.get('properties', {})
                print(f"Retrieved {len(properties)} properties from Source Database.")
            except Exception as e:
                print(f"❌ Source Database Access Failed (ID: {data_source_id}).")
                print(f"Error: {str(e)}")
                print("\n!!! CRITICAL PERMISSION ISSUE !!!")
                print(f"The ID you provided ({database_id}) is a 'Linked View'.")
                print(f"The actual data lives in Source Database ID: {data_source_id}")
                print("Your Integration has access to the View, but NOT the Source Database.")
                print("ACTION REQUIRED: Go to the ORIGINAL database in Notion and add the connection there.")
                # return  <-- Removed return to allow fallback


        if not properties:
             print("⚠️ No properties found in metadata. Trying to query one entry...")
             try:
                # Determine path based on whether we found a data source
                if 'data_sources' in db and db['data_sources']:
                     ds_id = db['data_sources'][0]['id']
                     path = f"data_sources/{ds_id}/query"
                     print(f"Querying Data Source: {path}")
                else:
                     path = f"databases/{database_id}/query"
                     print(f"Querying Database: {path}")

                response = notion.request(
                    path=path,
                    method="POST",
                    body={"page_size": 1}
                )
                if response['results']:
                    page = response['results'][0]
                    properties = page['properties']
                    print("✅ Successfully retrieved properties from a page entry.")
                else:
                    print("⚠️ Database is empty. Cannot validate schema from page entries.")
             except Exception as e:
                 print(f"❌ Query Failed: {e}")

        
        expected_schema = {
            "Family Name": "title",
            "Category": "select", # Or rich_text, we will see
            "Current Location": "rich_text",
            "New Location": "rich_text",
            "File Size": "rich_text",
            "Project of Origin": "rich_text",
            "Review Status": "select",
            "Comments": "rich_text",
            "Thumbnail": "files",
            "Project Session GUID": "rich_text"
        }
        
        print("\n--- Property Check ---")
        missing_props = []
        type_mismatches = []
        
        for prop_name, expected_type in expected_schema.items():
            if prop_name not in properties:
                missing_props.append(prop_name)
            else:
                actual_type = properties[prop_name]['type']
                print(f"Property '{prop_name}': Found type '{actual_type}'")
                if actual_type != expected_type:
                    type_mismatches.append(f"{prop_name} (Expected: {expected_type}, Found: {actual_type})")
        
        if missing_props:
            print(f"\n❌ Missing Properties: {', '.join(missing_props)}")
        
        if type_mismatches:
            print(f"\n⚠️ Type Mismatches (Update your code to match these):")
            for mismatch in type_mismatches:
                print(f"  - {mismatch}")
                
        if not missing_props and not type_mismatches:
            print("\n✅ Schema Validation Passed! The database structure matches the script expectations.")

    except Exception as e:
        print(f"\n❌ Database Access Failed.")
        print(f"Error: {str(e)}")
        print("Tip: Make sure you have shared the database with your integration.")

if __name__ == "__main__":
    test_notion_connection()
