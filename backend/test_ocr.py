import os
import json
from preprocess.image_processor import ImageProcessor
from ocr.paddle_engine import OCREngine
from normalize.ocr_normalizer import OCRNormalizer

def test_pipeline(image_path: str, lang: str = 'en'):
    print(f"--- Starting Pipeline for: {image_path} ---")
    
    # 1. Preprocessing
    print("1. Preprocessing image...")
    try:
        preprocessed_path = ImageProcessor.preprocess_image(image_path)
        print(f"   Preprocessed image: {preprocessed_path}")
    except Exception as e:
        print(f"   Error during preprocessing: {e}")
        return

    # 2. OCR Extraction
    print(f"2. Extracting text (lang={lang})...")
    try:
        engine = OCREngine(lang=lang)
        raw_data = engine.extract_text(preprocessed_path)
        print(f"   Extracted {len(raw_data)} text blocks.")
    except Exception as e:
        print(f"   Error during OCR: {e}")
        return

    # 3. Normalization
    print("3. Normalizing output...")
    try:
        normalized_data = OCRNormalizer.normalize(raw_data)
        print(f"   Normalized {len(normalized_data)} blocks.")
    except Exception as e:
        print(f"   Error during normalization: {e}")
        return

    # 4. Save results
    output_json = f"{os.path.splitext(image_path)[0]}_results.json"
    with open(output_json, 'w', encoding='utf-8') as f:
        json.dump(normalized_data, f, indent=2, ensure_ascii=False)
    
    print(f"--- Pipeline Finished. Results saved to: {output_json} ---")

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        img_path = sys.argv[1]
        language = sys.argv[2] if len(sys.argv) > 2 else 'en'
        test_pipeline(img_path, language)
    else:
        print("Usage: python test_ocr.py <image_path> [lang]")
