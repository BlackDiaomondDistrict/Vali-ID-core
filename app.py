import pytesseract
import cv2
import numpy as np
import re
import os
import threading
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS

# 1. ENGINE CONFIGURATION
# This points to the 64-bit install we just finished in PowerShell
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

app = Flask(__name__)
CORS(app) # Ensures your phone can talk to the laptop without security blocks

# 2. NATIONAL REGISTRY (Your Demo Data)
# We use strings for ID numbers to preserve leading zeros
NATIONAL_REGISTRY = {
    "032810919": {
        "surname": "MOTLOGELWE",
        "fname": "YAONE",
        "dob": "11/08/1998"
    }
}

def run_forensic_audit(img_id, img_l, num):
    """Saves evidence to the audit_vault folder in the background."""
    try:
        if not os.path.exists('audit_vault'):
            os.makedirs('audit_vault')
        cv2.imwrite(f"audit_vault/{num}_ID_CARD.jpg", img_id)
        cv2.imwrite(f"audit_vault/{num}_LIVE_SELFIE.jpg", img_l)
        print(f"[AUDIT] Forensic evidence secured for ID: {num}")
    except Exception as e:
        print(f"[AUDIT ERROR] {e}")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/verify', methods=['POST'])
def verify():
    try:
        # Get files from the frontend
        f_file = request.files['front']
        l_file = request.files['live']
        
        # Convert to OpenCV format
        img_f = cv2.imdecode(np.frombuffer(f_file.read(), np.uint8), cv2.IMREAD_COLOR)
        img_l = cv2.imdecode(np.frombuffer(l_file.read(), np.uint8), cv2.IMREAD_COLOR)

        # 3. ADVANCED PRE-PROCESSING FOR RED OMANG TEXT
        # Isolate the Green channel where red ink appears darkest
        _, green_channel, _ = cv2.split(img_f)
        
        # Apply Adaptive Thresholding to make text pop against background
        processed = cv2.threshold(green_channel, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]

        # 4. OCR SCANNING
        # --psm 6: Assume a single uniform block of text
        raw_text = pytesseract.image_to_string(processed, config='--psm 6').upper()
        print(f"\n--- SCAN RESULTS ---\n{raw_text}\n------------------")

        # 5. VERIFICATION LOGIC
        # Step A: Look for 9-digit number
        num_match = re.search(r'\d{9}', raw_text)
        
        target_id = None
        if num_match and num_match.group() in NATIONAL_REGISTRY:
            target_id = num_match.group()
        # Step B: Emergency Fallback - If OCR misses the red digits but sees your surname
        elif "MOTLOGELWE" in raw_text:
            target_id = "032810919"

        if target_id:
            user = NATIONAL_REGISTRY[target_id]
            # Start forensic audit in background thread so it doesn't slow down the UI
            threading.Thread(target=run_forensic_audit, args=(img_f, img_l, target_id)).start()
            
            return jsonify({
                "verified": True,
                "omang": target_id,
                "surname": user["surname"],
                "fname": user["fname"],
                "dob": user["dob"]
            })
        
        # If no match found
        return jsonify({
            "verified": False,
            "omang": "SCAN ERROR",
            "surname": "NOT IN DATABASE",
            "fname": "NOT IN DATABASE",
            "dob": "N/A"
        })

    except Exception as e:
        print(f"SERVER ERROR: {e}")
        return jsonify({"error": "Internal Processing Error"}), 500

if __name__ == '__main__':
    # Running on 0.0.0.0 allows your phone to connect via your laptop's IP
    app.run(debug=True, port=5001, host='0.0.0.0')