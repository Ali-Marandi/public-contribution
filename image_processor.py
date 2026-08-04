import cv2
import numpy as np
from PIL import Image

class ImageToContribution:
    def __init__(self, grid_rows=7, grid_cols=53):
        self.grid_rows = grid_rows
        self.grid_cols = grid_cols
        # GitHub Contribution Colors (Approximate Hex to Intensity)
        # 0: #161b22 (Empty)
        # 1: #0e4429 (Low)
        # 2: #006d32 (Medium)
        # 3: #26a641 (High)
        # 4: #39d353 (Very High)
        self.levels = 5

    def process_image(self, image_path):
        """
        Converts an image to a grid of contribution levels (0-4).
        """
        try:
            # Load image
            img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
            if img is None:
                return None

            # Resize to grid dimensions
            # We use INTER_AREA for downsampling to preserve detail
            resized = cv2.resize(img, (self.grid_cols, self.grid_rows), interpolation=cv2.INTER_AREA)

            # Normalize to 0-4 range
            # Invert if the image is dark-on-light (optional, but usually light-on-dark is better for grid)
            # For now, let's assume higher intensity = more commits
            normalized = cv2.normalize(resized, None, 0, self.levels - 1, cv2.NORM_MINMAX)
            
            # Convert to integer levels
            grid = normalized.astype(int)
            
            return grid
        except Exception as e:
            print(f"Error processing image: {e}")
            return None

    def get_selected_dates(self, grid, start_date):
        """
        Returns a list of (date_str, level) for non-zero cells.
        """
        selected = []
        for col in range(self.grid_cols):
            for row in range(self.grid_rows):
                level = grid[row, col]
                if level > 0:
                    current_date = start_date + datetime.timedelta(days=col * 7 + row)
                    selected.append((current_date.strftime("%Y-%m-%d"), level))
        return selected

if __name__ == "__main__":
    # Test script
    processor = ImageToContribution()
    # Mock processing
    # grid = processor.process_image("path_to_image.jpg")
