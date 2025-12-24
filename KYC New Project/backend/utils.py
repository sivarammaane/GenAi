import os

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def save_file(file, filename):
    path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(path)
    return path

def verify_kyc(user, extracted, address_input, aadhaar_input):
    print(extracted)
    name_ok = extracted["name"].lower().replace("name: ", "") == user["name"].lower()
    print(name_ok)
    #dob_ok = extracted.get("dob", "") == user["dob"]

    address_ok = address_input.lower() in extracted.get("raw_text","").lower().replace("\n", " ")

    aadhaar_ok = aadhaar_input.replace("", "") == extracted.get("aadhaar_number", "").replace(" ", "")
    verified = 1 if (name_ok and address_ok and aadhaar_ok) else 0
    return verified
