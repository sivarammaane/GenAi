from flask import Flask, request, jsonify
from flask_cors import CORS
from database import get_db, init_db
from ocr import extract_details
from utils import save_file, verify_kyc

app = Flask(__name__)
CORS(app)
init_db()

# Register
@app.route("/register", methods=["POST"])
def register():
    data = request.json
    name = data.get("name")
    email = data.get("email")
    password = data.get("password")
    if not all([name,email,password]):
        return jsonify({"error":"Missing fields"}),400
    conn = get_db()
    c = conn.cursor()
    try:
        c.execute("INSERT INTO users (name,email,password) VALUES (?,?,?)", (name,email,password))
        conn.commit()
        user_id = c.lastrowid
    except:
        conn.close()
        return jsonify({"error":"Email already exists"}),400
    conn.close()
    return jsonify({"status":"success","user_id":user_id})

# Login
@app.route("/login", methods=["POST"])
def login():
    data = request.json
    email = data.get("email")
    password = data.get("password")
    if not all([email,password]):
        return jsonify({"error":"Missing fields"}),400
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE email=? AND password=?", (email,password))
    user = c.fetchone()
    conn.close()
    if user:
        return jsonify({"status":"success","user_id":user["id"],"name":user["name"]})
    return jsonify({"error":"Invalid credentials"}),401

# Submit KYC
@app.route("/submit_kyc", methods=["POST"])
def submit_kyc():
    user_id = request.form.get("user_id")
    address = request.form.get("address")
    phone_number = request.form.get("phone_number")
    aadhaar_num = request.form.get("aadhaar_number")
    aadhar_file = request.files.get("aadhar")
    photo_file = request.files.get("photo")
    if not all([user_id,address,phone_number,aadhaar_num]):
        return jsonify({"error":"Please fill all fields and upload both Aadhaar and Photo"}),400
    user_id = int(user_id)
    aadhar_path = save_file(aadhar_file,f"{user_id}_aadhar.png")
    photo_path = save_file(photo_file,f"{user_id}_photo.png")
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE id=?",(user_id,))
    user = c.fetchone()
    if not user:
        return jsonify({"error":"User not found"}),404
    extracted = extract_details(aadhar_path)
    verified = verify_kyc(user,extracted,address,aadhaar_num)
    c.execute("""
        INSERT OR REPLACE INTO kyc (user_id,address,phone_number,gender,dob,aadhaar_number,verified,aadhar_image_path,photo_image_path)
        VALUES (?,?,?,?,?,?,?,?,?)
    """,(user_id,address,phone_number,extracted["gender"],extracted["dob"],aadhaar_num,verified,aadhar_path,photo_path))
    conn.commit()
    conn.close()
    return jsonify({"verified":verified})

# Get KYC Details
@app.route("/get_kyc_details", methods=["GET"])
def get_kyc_details():
    user_id = request.args.get("user_id")
    if not user_id:
        return jsonify({"error":"Missing user_id"}),400
    user_id = int(user_id)
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE id=?",(user_id,))
    user = c.fetchone()
    c.execute("SELECT * FROM kyc WHERE user_id=?",(user_id,))
    kyc = c.fetchone()
    conn.close()
    if not user:
        return jsonify({"error":"User not found"}),404
    return jsonify({
        "name": user["name"],
        "email": user["email"],
        "address": kyc["address"] if kyc else "",
        "phone_number": kyc["phone_number"] if kyc else "",
        "gender": kyc["gender"] if kyc else "",
        "dob": kyc["dob"] if kyc else "",
        "aadhaar_number": kyc["aadhaar_number"] if kyc else "",
        "verified": kyc["verified"] if kyc else 0,
        "aadhar_image_url": kyc["aadhar_image_path"] if kyc else "",
        "photo_image_url": kyc["photo_image_path"] if kyc else ""
    })

if __name__=="__main__":
    app.run(port=5000, debug=True)
