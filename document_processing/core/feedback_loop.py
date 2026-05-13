import json
import os
from typing import List, Dict

class FeedbackLoop:    
    def __init__(self, feedback_file: str = "data/feedback/edits.json"):
        self.feedback_file = feedback_file
        self._ensure_file_exists()

    def _ensure_file_exists(self):
        os.makedirs(os.path.dirname(self.feedback_file), exist_ok=True)
        if not os.path.exists(self.feedback_file):
            with open(self.feedback_file, 'w') as f:
                json.dump([], f)

    def capture_edit(self, original: str, edited: str, rationale: str = ""):
        with open(self.feedback_file, 'r') as f:
            edits = json.load(f)
        
        edits.append({
            "original": original,
            "edited": edited,
            "rationale": rationale
        })
        
        with open(self.feedback_file, 'w') as f:
            json.dump(edits, f, indent=4)

    def get_relevant_feedback(self, task: str) -> List[Dict]:
        with open(self.feedback_file, 'r') as f:
            edits = json.load(f)
        
        return edits[-3:] if edits else []
