import streamlit as st
import requests
import datetime

BACKEND_URL = "http://127.0.0.1:5000"

# ---------- Session State ----------
if "page" not in st.session_state: st.session_state.page = "register"
if "user_id" not in st.session_state: st.session_state.user_id = None
if "name" not in st.session_state: st.session_state.name = ""

# ---------- Helper ----------
def get_json_safe(res):
    try:
        return res.json()
    except:
        return None

# ---------- Register ----------
def register():
    st.subheader("Register")
    name = st.text_input("Full Name")
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")
    confirm_password = st.text_input("Confirm Password", type="password")
    if st.button("Register"):
        if not all([name,email,password,confirm_password]):
            st.warning("Please fill all fields")
        elif password != confirm_password:
            st.warning("Passwords do not match")
        else:
            res = requests.post(f"{BACKEND_URL}/register",
                json={"name": name, "email": email, "password": password})
            data = get_json_safe(res)
            if res.status_code == 200 and data:
                st.success(f"Registered successfully! User ID: {data['user_id']}")
            else:
                st.error(data.get("error","Registration failed") if data else res.text)
    if st.button("Go to Login"):
        st.session_state.page = "login"
        st.rerun()

# ---------- Login ----------
def login():
    st.subheader("Login")
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")
    if st.button("Login"):
        if not all([email,password]):
            st.warning("Please fill all fields")
        else:
            res = requests.post(f"{BACKEND_URL}/login",
                json={"email": email, "password": password})
            data = get_json_safe(res)
            if res.status_code == 200 and data:
                st.session_state.page = "kyc_home"
                st.session_state.user_id = data["user_id"]
                st.session_state.name = data["name"]
                st.rerun()
            else:
                st.error(data.get("error","Login failed") if data else res.text)
    if st.button("Go to Register"):
        st.session_state.page = "register"
        st.rerun()

# ---------- KYC Home ----------
def kyc_home():
    if "aadhar_file" not in st.session_state:
        st.session_state.aadhar_file = None
    if "photo_file" not in st.session_state:
        st.session_state.photo_file = None
    st.subheader(f"KYC Home - Welcome {st.session_state.name}")
    address = st.text_input("Address")
    phone_number = st.text_input("Phone Number")
    aadhaar_number = st.text_input("Aadhaar Number")


    st.session_state.aadhar_file = st.file_uploader("Upload Aadhaar Image", type=["png","jpg","jpeg"])
    st.session_state.photo_file = st.file_uploader("Upload Photo", type=["png","jpg","jpeg"])
    if st.button("Verify KYC"):
        if not all([address, phone_number, aadhaar_number, st.session_state.aadhar_file, st.session_state.photo_file]):
            st.warning("UI: Please fill all fields and upload both Aadhaar and Photo")
        else:
            files = {"aadhar":st.session_state.aadhar_file,"photo":st.session_state.photo_file}
            data = {"user_id":st.session_state.user_id,
                    "address":address,
                    "phone_number":phone_number,
                    "aadhaar_number":aadhaar_number}
            res = requests.post(f"{BACKEND_URL}/submit_kyc", data=data, files=files)
            response_data = get_json_safe(res)
            if res.status_code == 200 and response_data:
                if response_data.get("verified"):
                    st.success("KYC Verified Successfully!")
                    st.session_state.page="kyc_details"
                    st.rerun()
                else:
                    st.error("KYC verification failed! Check details/Aadhaar")
            else:
                st.error(response_data.get("error","KYC submission failed") if response_data else res.text)

# ---------- KYC Details ----------
def kyc_details():
    st.subheader("KYC Details")

    # Fetch KYC details
    res = requests.get(f"{BACKEND_URL}/get_kyc_details", params={"user_id": st.session_state.user_id})
    data = get_json_safe(res)

    if res.status_code == 200 and data:
        # ---------- Personal Info ----------
        st.markdown("### Personal Information")
        col1, col2 = st.columns(2)
        with col1:
            st.text_input("Full Name", value=data.get("name", ""), disabled=True)
            st.text_input("Email", value=data.get("email", ""), disabled=True)
            st.text_input("Phone Number", value=data.get("phone_number", ""))
            st.text_input("Aadhaar Number", value=data.get("aadhaar_number", ""))
        with col2:
            gender_options = ["Male", "Female", "Other"]
            current_gender = data.get("gender", "Male")
            gender_index = gender_options.index(current_gender) if current_gender in gender_options else 0
            st.selectbox("Gender", options=gender_options, index=gender_index)

            # Date of Birth
            print(data)
            dob_str = data.get("dob", "")
            try:
                dob = datetime.datetime.strptime(dob_str, "%d/%m/%Y").date()
            except:
                dob = datetime.date(2000, 1, 1)
            st.date_input("Date of Birth", value=dob)

            st.text_area("Address", value=data.get("address", ""))

        # ---------- Verification Status ----------
        st.markdown("### Verification Status")
        if data.get("verified"):
            st.success("✅ Verified")
        else:
            st.warning("⚠ Not Verified")

        # ---------- Navigation ----------
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            st.button("Update Details", on_click=lambda: st.info("Feature coming soon!"))
        with col_btn2:
            if st.button("Next"):
                st.session_state.page = "kyc_success"
                st.rerun()
    else:
        st.error("Could not fetch KYC details")

# ---------- KYC Success ----------
def kyc_success():
    st.subheader("KYC Success")
    st.success("Your KYC process is completed successfully!")
    if st.button("Logout"):
        st.session_state.page="login"
        st.session_state.user_id=None
        st.rerun()

# ---------- Main ----------
def main():
    if st.session_state.page=="register": register()
    elif st.session_state.page=="login": login()
    elif st.session_state.page=="kyc_home": kyc_home()
    elif st.session_state.page=="kyc_details": kyc_details()
    elif st.session_state.page=="kyc_success": kyc_success()

if __name__=="__main__":
    st.set_page_config(page_title="KYC Application")
    main()
