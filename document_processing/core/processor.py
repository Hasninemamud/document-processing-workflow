import os
import base64
import io
from typing import List, Dict, Any
from openai import OpenAI
from PIL import Image
from pdf2image import convert_from_path
from dotenv import load_dotenv

load_dotenv()

class DocumentProcessor:
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY") # We still use the same env var name for convenience
        self.client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=self.api_key,
        )
        # Default model for processing
        self.model = "google/gemma-2-9b-it" # Gemma-2 is great, but vision usually needs a vision model

    def _encode_image(self, img: Image.Image) -> str:
        buffered = io.BytesIO()
        img.save(buffered, format="JPEG")
        return base64.b64encode(buffered.getvalue()).decode('utf-8')

    def process_pdf(self, file_path: str) -> List[Dict[str, Any]]:
        images = convert_from_path(file_path)
        processed_pages = []
        
        for i, img in enumerate(images):
            base64_image = self._encode_image(img)
            
            prompt = """
            Analyze this legal document page. 
            1. Extract all text accurately, even if the image is noisy or messy.
            2. Identify key structured fields such as: 
               - Document Type
               - Date
               - Parties involved
               - Key Clauses/Topics
            Return the output in a JSON-like format with 'text' and 'metadata' keys.
            """
            
            response = self.client.chat.completions.create(
                model="google/gemini-flash-1.5-8b", # Using Gemini via OpenRouter for vision
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{base64_image}"
                                }
                            }
                        ]
                    }
                ]
            )
            
            processed_pages.append({
                "page_number": i + 1,
                "content": response.choices[0].message.content,
                "source": file_path
            })
            
        return processed_pages

    def process_file(self, file_path: str) -> List[Dict[str, Any]]:
        ext = os.path.splitext(file_path)[1].lower()
        if ext == '.pdf':
            return self.process_pdf(file_path)
        elif ext == '.txt':
            with open(file_path, 'r') as f:
                content = f.read()
            return [{
                "page_number": 1,
                "content": content,
                "source": file_path
            }]
        return []
