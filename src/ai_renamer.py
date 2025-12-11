import logging
import json
import os
from typing import List, Dict, Any
from anthropic import Anthropic
from .config import Config

class AIRenamer:
    def __init__(self):
        self.logger = logging.getLogger("bim_metrics")
        if not Config.ANTHROPIC_API_KEY:
            self.logger.warning("ANTHROPIC_API_KEY is not set. AI renaming will fail.")
            self.client = None
        else:
            self.client = Anthropic(api_key=Config.ANTHROPIC_API_KEY)
        
        # Using Claude 4.5 Haiku
        self.model = "claude-haiku-4-5"
        self.prompt_file = os.path.join(os.path.dirname(__file__), "PROMPT.MD")
        self.system_prompt = self._load_prompt()

    def _load_prompt(self) -> str:
        try:
            if os.path.exists(self.prompt_file):
                with open(self.prompt_file, 'r', encoding='utf-8') as f:
                    return f.read()
            else:
                self.logger.warning(f"PROMPT.MD not found at {self.prompt_file}")
                return "You are an expert BIM Manager."
        except Exception as e:
            self.logger.error(f"Failed to load PROMPT.MD: {e}")
            return "You are an expert BIM Manager."

    def propose_names_batch(self, families: List[Dict[str, str]]) -> Dict[str, str]:
        """
        Generates proposed names for a batch of families.
        families: List of dicts with 'id', 'name', 'category'
        Returns: Dict mapping family_id to proposed_name
        """
        if not self.client:
            return {}

        # Construct the user message with the batch
        # We only send necessary fields to save tokens
        batch_input = [
            {"id": f["id"], "name": f["name"], "category": f.get("category", "Uncategorized")} 
            for f in families
        ]
        items_str = json.dumps(batch_input, indent=2)
        
        batch_instruction = """
        
        # BATCH INSTRUCTION
        You are processing a batch of families. 
        The input is a JSON list of objects, each containing 'id', 'name', and 'category'.
        
        CRITICAL: Use the provided 'category' field to help determine the correct BBB Category based on the mapping table above.
        
        Ignore the "OUTPUT FORMAT" and "INPUT" sections above.
        Instead, output a valid JSON object where keys are the 'id' from the input and values are the proposed 'new_name'.
        
        Example Output:
        {
            "page_id_1": "BBB_Door-Single-3070",
            "page_id_2": "BBB_Furniture-Chair-Office"
        }
        
        Return ONLY the JSON object. No markdown formatting, no explanations.
        """

        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=4096,
                temperature=0,
                system=self.system_prompt + batch_instruction,
                messages=[
                    {
                        "role": "user",
                        "content": f"Here is the batch of families to rename:\n{items_str}"
                    }
                ]
            )
            
            content = message.content[0].text.strip()
            
            # Clean up potential markdown code blocks
            if content.startswith("```json"):
                content = content[7:]
            if content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]
            
            content = content.strip()
            
            results = json.loads(content)
            return results

        except Exception as e:
            self.logger.error(f"Failed to generate batch names: {e}")
            return {}
