import pytesseract
from PIL import Image
import re

def extract_details(image_path):
    try:
        img = Image.open(image_path)
        text = pytesseract.image_to_string(img).lower()

        # Gender
        gender = "Unknown"
        if "male" in text: gender = "Male"
        if "female" in text: gender = "Female"

        # Aadhaar
        aadhaar_match = re.findall(r"\b\d{4}\s\d{4}\s\d{4}\b", text)
        aadhaar_number = aadhaar_match[0] if aadhaar_match else None
        

        # DOB
        dob_match = re.findall(r"\b\d{2}/\d{2}/\d{4}\b", text)
        dob = dob_match[0] if dob_match else None

        # Name (simplified: first line)
        lines = text.split("\n")
        name = lines[0] if lines else "Unknown"

        return {"gender": gender, "aadhaar_number": aadhaar_number, "dob": dob, "name": name, "raw_text": text[:1000]}
    except:
        return {"gender":"Unknown","aadhaar_number":None,"dob":None,"name":"Unknown","raw_text":""}
