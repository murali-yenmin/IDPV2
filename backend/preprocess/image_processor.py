import cv2
import numpy as np
import os

class ImageProcessor:
    @staticmethod
    def preprocess_image(image_path: str, output_path: str = None) -> str:
        """
        Preprocesses an image to improve OCR accuracy.
        - Grayscale conversion
        - Noise removal
        - Deskewing
        - Thresholding
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found at {image_path}")

        # Read image
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError(f"Failed to load image at {image_path}")

        # 1. Grayscale conversion
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # 2. Noise removal (Median blur or Gaussian blur)
        denoised = cv2.medianBlur(gray, 3)

        # 3. Deskewing (Optional but recommended)
        deskewed = ImageProcessor._deskew(denoised)

        # 4. Thresholding (Otsu's binarization)
        _, thresh = cv2.threshold(deskewed, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

        # Save to temporary file if output_path is not provided
        if output_path is None:
            base, ext = os.path.splitext(image_path)
            output_path = f"{base}_preprocessed{ext}"

        cv2.imwrite(output_path, thresh)
        return output_path

    @staticmethod
    def _deskew(image):
        """
        Estimates the skew of the image and rotates it back.
        """
        coords = np.column_stack(np.where(image > 0))
        angle = cv2.minAreaRect(coords)[-1]

        # The angle from minAreaRect is in the range [-90, 0)
        if angle < -45:
            angle = -(90 + angle)
        else:
            angle = -angle

        (h, w) = image.shape[:2]
        center = (w // 2, h // 2)
        M = cv2.getRotationMatrix2D(center, angle, 1.0)
        rotated = cv2.warpAffine(image, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

        return rotated

if __name__ == "__main__":
    # Test block
    import sys
    if len(sys.argv) > 1:
        test_path = sys.argv[1]
        try:
            processed_path = ImageProcessor.preprocess_image(test_path)
            print(f"Processed image saved to: {processed_path}")
        except Exception as e:
            print(f"Error: {e}")
