import logging
import sys
import time
from typing import List, Dict
from src.notion_integration import NotionIntegration
from src.ai_renamer import AIRenamer
from src.logger import setup_logging

BATCH_SIZE = 20

def chunk_list(lst, n):
    """Yield successive n-sized chunks from lst."""
    for i in range(0, len(lst), n):
        yield lst[i:i + n]

def main():
    logger, log_file = setup_logging()
    logger.info(f"Starting AI Renaming Process... (Log: {log_file})")
    
    # Initialize integrations
    notion = NotionIntegration()
    ai = AIRenamer()
    
    if not ai.client:
        logger.error("AI Client not initialized. Exiting.")
        return

    # Fetch families needing names
    logger.info("Fetching families without proposed names from Notion...")
    families = notion.get_families_without_proposed_name()
    logger.info(f"Found {len(families)} families to process.")
    
    # Process in batches
    batches = list(chunk_list(families, BATCH_SIZE))
    
    for i, batch in enumerate(batches):
        logger.info(f"Processing batch {i+1}/{len(batches)}...")
        
        batch_input = []
        for family in batch:
            try:
                page_id = family['id']
                properties = family['properties']
                
                # Get current family name
                name_prop = properties.get('Family Name', {}).get('title', [])
                if not name_prop:
                    logger.warning(f"Page {page_id} has no Family Name. Skipping.")
                    continue
                current_name = name_prop[0]['text']['content']
                
                # Get Category
                cat_prop = properties.get('Category', {}).get('select')
                category = cat_prop['name'] if cat_prop else "Uncategorized"
                
                batch_input.append({
                    "id": page_id,
                    "name": current_name,
                    "category": category
                })
            except Exception as e:
                logger.error(f"Error preparing family {family.get('id')}: {e}")

        if not batch_input:
            continue

        # Call AI
        results = ai.propose_names_batch(batch_input)
        
        # Update Notion
        for page_id, proposed_name in results.items():
            if proposed_name:
                logger.info(f"Updating {page_id} -> {proposed_name}")
                notion.update_proposed_name(page_id, proposed_name)
            else:
                logger.warning(f"No name generated for {page_id}")
        
        # Sleep briefly to avoid rate limits if needed, though batching helps
        time.sleep(1)

    logger.info("AI Renaming Process Completed.")

if __name__ == "__main__":
    main()