import os
from typing import List, Dict
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

class DraftGenerator:
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=self.api_key,
        )
        self.model = "google/gemma-2-27b-it" # High quality Gemma model on OpenRouter

    def generate_draft(self, task: str, context: List[str], feedback_examples: List[Dict] = None) -> str:
        evidence_str = "\n---\n".join(context)
        
        feedback_str = ""
        if feedback_examples:
            feedback_str = "\nFollowing are examples of how past drafts were improved by an operator:\n"
            for ex in feedback_examples:
                feedback_str += f"- Original: {ex['original']}\n- Edited: {ex['edited']}\n- Rationale: {ex['rationale']}\n"

        prompt = f"""
        Task: {task}
        
        Context from documents:
        {evidence_str}
        
        {feedback_str}
        
        Instruction:
        Generate a professional legal-style draft based ONLY on the context provided. 
        If information is missing, state it clearly. 
        Cite the source/page if available in the context.
        Ensure the tone matches the operator's preferences if provided in the feedback examples.
        
        Draft:
        """
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are a senior legal assistant for Pearson Specter Litt."},
                {"role": "user", "content": prompt}
            ]
        )
        return response.choices[0].message.content
