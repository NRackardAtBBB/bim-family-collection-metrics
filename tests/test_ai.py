import logging
import sys
import os

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.ai_renamer import AIRenamer

# Configure logging to show info in console
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s: %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)

def test_ai_connection():
    print("Testing AI Connection...")
    
    # Check API Key
    api_key = os.getenv('ANTHROPIC_API_KEY')
    if not api_key:
        print("WARNING: ANTHROPIC_API_KEY not found in environment variables.")
        # Try loading from .env explicitly if needed, but Config should handle it.
    
    renamer = AIRenamer()
    
    if not renamer.client:
        print("ERROR: Failed to initialize Anthropic client. Check your API key.")
        return

    print(f"Model configured: {renamer.model}")

    # Test Data
    test_batch = [
        {
            "id": "test_id_1",
            "name": "Door-Single-3070",
            "category": "Doors"
        },
        {
            "id": "test_id_2",
            "name": "Herman Miller Aeron",
            "category": "Furniture"
        }
    ]

    print(f"\nSending batch of {len(test_batch)} items...")
    try:
        results = renamer.propose_names_batch(test_batch)
        
        print("\n--- Results ---")
        for family_id, new_name in results.items():
            print(f"{family_id}: {new_name}")
            
        if len(results) == len(test_batch):
            print("\nSUCCESS: Received proposals for all items.")
        else:
            print(f"\nWARNING: Received {len(results)} proposals for {len(test_batch)} items.")
            
    except Exception as e:
        print(f"\nERROR during API call: {e}")

if __name__ == "__main__":
    test_ai_connection()