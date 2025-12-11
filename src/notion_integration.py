import logging
from notion_client import Client
from .config import Config
from typing import Dict, Any
from datetime import datetime

class NotionIntegration:
    def __init__(self):
        self.client = Client(auth=Config.NOTION_API_KEY)
        self.database_id = Config.NOTION_DATABASE_ID
        self.logger = logging.getLogger("bim_metrics")
        self.data_source_id = None
        self._resolve_data_source()

    def _resolve_data_source(self):
        """
        Checks if the provided Database ID is a Linked View and resolves the actual Data Source ID.
        """
        try:
            db = self.client.databases.retrieve(database_id=self.database_id)
            if 'data_sources' in db and db['data_sources']:
                self.data_source_id = db['data_sources'][0]['id']
                self.logger.info(f"Resolved Data Source ID: {self.data_source_id}")
            else:
                self.logger.info("No Data Source found. Using standard Database ID.")
        except Exception as e:
            self.logger.error(f"Failed to resolve database/data source: {e}")

    def create_family_entry(self, data: Dict[str, Any]):
        """
        Creates a page in the Notion database.
        Expected data keys:
        - family_name
        - category
        - current_location
        - new_location
        - file_size
        - project_origin
        - user_loaded
        - date_loaded (datetime object or ISO string)
        - review_status
        - comments
        """
        
        properties = {
            "Family Name": {
                "title": [{"text": {"content": data.get("family_name", "Unknown")}}]
            },
            "Category": {
                "select": {"name": data.get("category", "Uncategorized")}
            },
            "Current Location": {
                "rich_text": [{"text": {"content": data.get("current_location", "")}}]
            },
            "New Location": {
                "rich_text": [{"text": {"content": data.get("new_location", "")}}]
            },
            "File Size": {
                "rich_text": [{"text": {"content": data.get("file_size", "")}}]
            },
            "Project of Origin": {
                "rich_text": [{"text": {"content": data.get("project_origin") or "Unknown"}}]
            },
            "User Loaded": {
                "rich_text": [{"text": {"content": data.get("user_loaded") or "Unknown"}}]
            },
            "Review Status": {
                "status": {"name": data.get("review_status", "Pending")}
            },
            "Comments": {
                "rich_text": [{"text": {"content": data.get("comments", "")}}]
            }
        }

        # Handle Date Loaded separately to ensure correct format
        date_loaded = data.get("date_loaded")
        if date_loaded:
            if isinstance(date_loaded, datetime):
                iso_date = date_loaded.isoformat()
            else:
                iso_date = str(date_loaded)
            
            properties["Date Loaded"] = {
                "date": {"start": iso_date}
            }

        try:
            # Determine parent based on whether we have a data source ID
            if self.data_source_id:
                parent = {"type": "data_source_id", "data_source_id": self.data_source_id}
            else:
                parent = {"database_id": self.database_id}

            self.client.pages.create(
                parent=parent,
                properties=properties
            )
            self.logger.info(f"Successfully added to Notion: {data.get('family_name')}")
        except Exception as e:
            # Handle Invalid Status Option Error
            if "Invalid status option" in str(e):
                 self.logger.warning(f"Invalid status '{data.get('review_status')}' for {data.get('family_name')}. Retrying with default 'Not started'.")
                 # Try to set a safe default. "Not started" is standard, but might be named differently.
                 # If this fails, it will go to the outer error log.
                 properties["Review Status"] = {"status": {"name": "Not started"}} 
                 try:
                    self.client.pages.create(parent=parent, properties=properties)
                    self.logger.info(f"Successfully added to Notion (with default status): {data.get('family_name')}")
                    return
                 except Exception as e2:
                    self.logger.error(f"Retry with default status failed: {e2}")

            self.logger.error(f"Error creating Notion entry for {data.get('family_name')}: {e}")

    def get_existing_records(self) -> Dict[str, Dict[str, str]]:
        """
        Fetches all existing records from Notion to check for duplicates/updates.
        Returns a dict: { current_location: { 'page_id': str, 'new_location': str } }
        """
        self.logger.info("Fetching existing records from Notion...")
        existing_records = {}
        has_more = True
        start_cursor = None

        while has_more:
            try:
                if self.data_source_id:
                    # Use raw request for data source query
                    body = {"page_size": 100}
                    if start_cursor:
                        body["start_cursor"] = start_cursor
                        
                    response = self.client.request(
                        path=f"data_sources/{self.data_source_id}/query",
                        method="POST",
                        body=body
                    )
                else:
                    # Fallback to manual request since client.databases.query is missing
                    body = {"page_size": 100}
                    if start_cursor:
                        body["start_cursor"] = start_cursor
                        
                    response = self.client.request(
                        path=f"databases/{self.database_id}/query",
                        method="POST",
                        body=body
                    )
                
                for page in response.get("results", []):
                    props = page.get("properties", {})
                    
                    # Extract Current Location
                    current_loc_prop = props.get("Current Location", {}).get("rich_text", [])
                    current_loc = current_loc_prop[0]["text"]["content"] if current_loc_prop else ""
                    
                    # Extract New Location
                    new_loc_prop = props.get("New Location", {}).get("rich_text", [])
                    new_loc = new_loc_prop[0]["text"]["content"] if new_loc_prop else ""
                    
                    if current_loc:
                        existing_records[current_loc] = {
                            "page_id": page["id"],
                            "new_location": new_loc
                        }
                
                has_more = response.get("has_more", False)
                start_cursor = response.get("next_cursor")
                
            except Exception as e:
                self.logger.error(f"Error fetching Notion records: {e}")
                break
                
        self.logger.info(f"Found {len(existing_records)} existing records in Notion.")
        return existing_records

    def update_family_entry(self, page_id: str, data: Dict[str, Any]):
        """
        Updates an existing page in the Notion database.
        """
        properties = {
            "New Location": {
                "rich_text": [{"text": {"content": data.get("new_location", "")}}]
            },
            "Category": {
                "select": {"name": data.get("category", "Uncategorized")}
            },
            "Review Status": {
                "status": {"name": data.get("review_status", "Pending")}
            },
            "Comments": {
                "rich_text": [{"text": {"content": data.get("comments", "")}}]
            }
        }
        
        # Only update metadata if it's missing or if we want to force update.
        # For now, let's assume we update everything we calculated.
        
        try:
            self.client.pages.update(
                page_id=page_id,
                properties=properties
            )
            self.logger.info(f"Successfully updated Notion entry: {data.get('family_name')}")
        except Exception as e:
            self.logger.error(f"Error updating Notion entry for {data.get('family_name')}: {e}")

    def get_families_without_proposed_name(self):
        """
        Retrieves all pages from the database where 'Proposed Name' is empty.
        """
        results = []
        has_more = True
        start_cursor = None
        
        try:
            while has_more:
                filter_criteria = {
                    "property": "Proposed Name",
                    "rich_text": {
                        "is_empty": True
                    }
                }

                if self.data_source_id:
                    response = self.client.data_sources.query(
                        data_source_id=self.data_source_id,
                        filter=filter_criteria,
                        start_cursor=start_cursor
                    )
                else:
                    # Fallback to manual request since client.databases.query is missing in this version
                    body = {"filter": filter_criteria}
                    if start_cursor:
                        body["start_cursor"] = start_cursor
                        
                    response = self.client.request(
                        path=f"databases/{self.database_id}/query",
                        method="POST",
                        body=body
                    )

                results.extend(response.get("results", []))
                has_more = response.get("has_more", False)
                start_cursor = response.get("next_cursor")
                
            return results
        except Exception as e:
            self.logger.error(f"Failed to query families without proposed name: {e}")
            return []

    def update_proposed_name(self, page_id: str, proposed_name: str):
        """
        Updates the 'Proposed Name' property for a specific page.
        """
        try:
            self.client.pages.update(
                page_id=page_id,
                properties={
                    "Proposed Name": {
                        "rich_text": [{"text": {"content": proposed_name}}]
                    }
                }
            )
            self.logger.info(f"Updated proposed name for page {page_id} to {proposed_name}")
        except Exception as e:
            self.logger.error(f"Failed to update proposed name for page {page_id}: {e}")

