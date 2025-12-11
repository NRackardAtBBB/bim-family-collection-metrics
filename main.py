import sys
from src.config import Config
from src.scanner import FileScanner
from src.guardian import GuardianDB
from src.notion_integration import NotionIntegration
from src.logger import setup_logging

def main():
    # 0. Setup Logging
    logger, log_file = setup_logging()
    logger.info(f"Starting BIM Family Metrics Script... (Log file: {log_file})")
    
    # 1. Validate Configuration
    try:
        Config.validate()
    except ValueError as e:
        logger.error(f"Configuration Error: {e}")
        logger.error("Please check your .env file.")
        sys.exit(1)

    # 2. Initialize Modules
    scanner = FileScanner(Config.OLD_DIRECTORIES, Config.NEW_DIRECTORIES)
    guardian = GuardianDB()
    notion = NotionIntegration()

    # 3. Scan Files
    matches = scanner.scan_and_match()
    
    if not matches:
        logger.info("No matches found. Exiting.")
        sys.exit(0)

    # 4. Fetch Existing Notion Records
    existing_records = notion.get_existing_records()

    # 5. Process Matches
    try:
        guardian.connect()
        
        for match in matches:
            logger.info(f"Processing: {match.family_name}...")
            
            # Check if record exists
            if match.old_path in existing_records:
                existing_record = existing_records[match.old_path]
                
                # Check if update is needed (New Location changed)
                if existing_record["new_location"] != match.new_path:
                    logger.info(f"Updating location for {match.family_name}...")
                    update_data = {
                        "family_name": match.family_name,
                        "new_location": match.new_path,
                        "category": match.category,
                        "review_status": "Pending" if match.match_type == "Exact" else "Warning",
                        "comments": match.comments
                    }
                    notion.update_family_entry(existing_record["page_id"], update_data)
                else:
                    logger.info(f"Skipping {match.family_name} (Already up to date).")
            
            else:
                # New Record - Query Metadata
                logger.info(f"New file found: {match.family_name}. Querying metadata...")
                metadata = guardian.get_family_metadata(match.old_path, match.family_name)
                
                # Extract Project of Origin from Path (Folder after H:\)
                # Example: H:\3000_700 North Miami Avenue\3000_Drawings... -> 3000_700 North Miami Avenue
                project_origin_from_path = "Unknown"
                try:
                    parts = match.old_path.split('\\')
                    # Find index of drive letter (e.g., H:)
                    for i, part in enumerate(parts):
                        if ':' in part: # Found drive letter
                            if i + 1 < len(parts):
                                project_origin_from_path = parts[i+1]
                            break
                except Exception:
                    pass

                # Prepare Data for Notion
                entry_data = {
                    "family_name": match.family_name,
                    "category": match.category,
                    "current_location": match.old_path,
                    "new_location": match.new_path,
                    "file_size": match.file_size,
                    "project_origin": project_origin_from_path, # Use path-derived project
                    "user_loaded": metadata["user_loaded"],
                    "date_loaded": metadata["date_loaded"],
                    "review_status": "Pending" if match.match_type == "Exact" else "Warning",
                    "comments": match.comments
                }
                
                # Push to Notion
                notion.create_family_entry(entry_data)
            
    except Exception as e:
        logger.error(f"An unexpected error occurred: {e}")
    finally:
        guardian.close()
        logger.info("Script finished.")

if __name__ == "__main__":
    main()
