import cv2
import pytesseract
from deepface import DeepFace
import os

def check_setup():
    print("--- Vali-ID System Check ---")
    
    # 1. Check OpenCV
    print(f"✅ OpenCV Version: {cv2.__version__}")
    
    # 2. Check Tesseract (OCR)
    try:
        # Point to your Tesseract path if it's not in your Windows PATH
        # pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
        ocr_version = pytesseract.get_tesseract_version()
        print(f"✅ Tesseract OCR: Found (Version {ocr_version})")
    except Exception as e:
        print("❌ Tesseract OCR: NOT FOUND. Ensure Tesseract is installed on Windows.")

    # 3. Check FaceNet (DeepFace)
    try:
        # This will trigger the download of FaceNet weights if they aren't there
        print("⏳ Checking FaceNet weights (this may take a moment)...")
        model = DeepFace.build_model("FaceNet")
        print("✅ FaceNet Model: Loaded and Ready.")
    except Exception as e:
        print(f"❌ FaceNet Error: {str(e)}")

if __name__ == "__main__":
    check_setup()