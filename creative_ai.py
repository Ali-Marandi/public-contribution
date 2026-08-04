import os
import requests
from PIL import Image
from io import BytesIO

class CreativeAISuite:
    def __init__(self, api_key):
        self.api_key = api_key
        self.api_url = "https://api.openai.com/v1/images/generations"

    def generate_artistic_pattern(self, prompt):
        """
        Generates an artistic image using DALL-E 3 and converts it to a 7x53 grid.
        """
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        data = {
            "model": "dall-e-3",
            "prompt": f"Pixel art style, high contrast, suitable for a 7x53 grid: {prompt}",
            "n": 1,
            "size": "1024x1024"
        }

        try:
            response = requests.post(self.api_url, headers=headers, json=data)
            response.raise_for_status()
            image_url = response.json()[\'data\'][0][\'url\']
            
            # Download and process the image
            img_response = requests.get(image_url)
            img = Image.open(BytesIO(img_response.content)).convert(\'L\')
            
            # Use the existing ImageToContribution logic
            from image_processor import ImageToContribution
            processor = ImageToContribution()
            
            # Save temporary image for processing
            temp_path = "temp_ai_art.png"
            img.save(temp_path)
            
            grid = processor.process_image(temp_path)
            os.remove(temp_path)
            
            return grid
        except Exception as e:
            print(f"Creative AI Error: {e}")
            return None
