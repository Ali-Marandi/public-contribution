import os
import json
import requests

class AIArchitect:
    def __init__(self, api_key):
        self.api_key = api_key
        self.api_url = "https://api.openai.com/v1/chat/completions"

    def generate_pattern(self, prompt):
        """
        Generates a 7x53 grid pattern based on a text prompt using AI.
        Returns a 2D list of 0s and 1s.
        """
        system_prompt = """
        You are a pixel art architect. Your task is to generate a 7x53 grid (7 rows, 53 columns) 
        representing a GitHub contribution graph. 
        The user will provide a theme or object. 
        You must return ONLY a JSON object with a key 'grid' containing a 2D array of 0s and 1s.
        0 means no commit, 1 means commit.
        The grid must represent the object visually in a pixel art style.
        """
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        data = {
            "model": "gpt-4",
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Generate a pixel art grid for: {prompt}"}
            ],
            "response_format": {"type": "json_object"}
        }

        try:
            response = requests.post(self.api_url, headers=headers, json=data)
            response.raise_for_status()
            result = response.json()
            content = json.loads(result['choices'][0]['message']['content'])
            return content.get('grid')
        except Exception as e:
            print(f"AI Generation Error: {e}")
            return None
