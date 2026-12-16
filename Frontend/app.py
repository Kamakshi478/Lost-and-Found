import os
import sys
import urllib.parse
import streamlit as st

# Connect Frontend folder to Backend folder
ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.append(ROOT_DIR)

from Backend.auth import VALID_DEPARTMENTS, login_student, register_student, reset_password
from Backend.items import add_item, delete_item, load_items

st.set_page_config(page_title="College Lost & Found", page_icon="🎓", layout="centered")

if "page" not in st.session_state:
    st.session_state.page = "login"
if "user" not in st.session_state:
    st.session_state.user = None

def go_to(page_name):
    st.session_state.page = page_name
    st.rerun()

# ==========================================
# 1. LOGIN PAGE (Default)
# ==========================================
if st.session_state.page == "login":
    st.title("🎓 College Lost & Found - Login")

    if "msg" in st.session_state:
        st.warning(st.session_state.pop("msg"))

    with st.form("login_form"):
        email = st.text_input("Gmail Address", placeholder="student@gmail.com").strip()
        password = st.text_input("Password", type="password").strip()
        submitted = st.form_submit_button("Login", use_container_width=True)

        if submitted:
            user = login_student(email, password)
            if user:
                st.session_state.user = user
                go_to("home")
            else:
                st.session_state.msg = "Invalid credentials or account not found. Please register!"
                go_to("register")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("New Student? Register", use_container_width=True):
            go_to("register")
    with col2:
        if st.button("Forgot Password?", use_container_width=True):
            go_to("forgot")

# ==========================================
# 2. FORGOT PASSWORD PAGE
# ==========================================
elif st.session_state.page == "forgot":
    st.title("🔑 Forgot Password")

    with st.form("forgot_form"):
        email = st.text_input("Registered Gmail").strip()
        student_id = st.text_input("Student ID").strip()
        new_password = st.text_input("New Alphanumeric Password", type="password").strip()
        submitted = st.form_submit_button("Update Password", use_container_width=True)

        if submitted:
            success, msg = reset_password(email, student_id, new_password)
            if success:
                st.session_state.msg = msg
                go_to("login")
            else:
                st.error(msg)

    if st.button("← Back to Login"):
        go_to("login")

# ==========================================
# 3. STUDENT REGISTER PAGE
# ==========================================
elif st.session_state.page == "register":
    st.title("📝 Student Registration")

    if "msg" in st.session_state:
        st.warning(st.session_state.pop("msg"))

    with st.form("register_form"):
        student_id = st.text_input("Student ID (Alphanumeric)", placeholder="e.g., 1RV24CS001").strip()
        name = st.text_input("Full Name").strip()
        email = st.text_input("Gmail Address", placeholder="name@gmail.com").strip()
        department = st.selectbox("Department", VALID_DEPARTMENTS)
        password = st.text_input("Password (Letters + Numbers, min 6 chars)", type="password").strip()
        submitted = st.form_submit_button("Register", use_container_width=True)

        if submitted:
            success, msg = register_student(student_id, name, email, department, password)
            if success:
                st.session_state.msg = msg
                go_to("login")
            elif msg == "EXISTS":
                st.session_state.msg = "Gmail already registered. Please login."
                go_to("login")
            else:
                st.error(msg)

    if st.button("Already have an account? Login"):
        go_to("login")

# ==========================================
# 4. HOME PAGE (With 10-Digit Phone Contact)
# ==========================================
elif st.session_state.page == "home":
    if not st.session_state.user:
        go_to("login")

    user = st.session_state.user
    top1, top2 = st.columns([4, 1])
    with top1:
        st.title("🏫 College Lost & Found")
        st.caption(f"Logged in as **{user['name']}** | Dept: **{user['department']}** | ID: **{user['student_id']}**")
    with top2:
        if st.button("Logout", use_container_width=True):
            st.session_state.user = None
            go_to("login")

    st.divider()

    with st.expander("➕ Report a Lost or Found Item", expanded=True):
        with st.form("item_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            with c1:
                status = st.selectbox("Status", ["Lost", "Found"])
                item_name = st.text_input("Item Name", placeholder="e.g., Calculator, Water Bottle").strip()
            with c2:
                location = st.text_input("Location", placeholder="e.g., Library, Canteen").strip()
                phone = st.text_input("Mobile Number (10 digits)", placeholder="e.g., 9876543210", max_chars=10).strip()
            description = st.text_area("Description").strip()
            post_btn = st.form_submit_button("Post Item", use_container_width=True)

            if post_btn:
                if not item_name or not location or not phone:
                    st.error("Item Name, Location, and Mobile Number are required.")
                else:
                    success, msg = add_item(status, item_name, location, description, phone, user["name"])
                    if success:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)

    st.subheader("📋 Lost & Found Board")
    f1, f2 = st.columns([3, 1])
    with f1:
        search = st.text_input("🔍 Search by item name or location").strip().lower()
    with f2:
        status_filter = st.selectbox("Filter", ["All", "Lost", "Found"])

    items = load_items()
    shown = 0
    for idx, item in enumerate(items):
        if status_filter != "All" and item["status"] != status_filter:
            continue
        if search and search not in item["item_name"].lower() and search not in item["location"].lower():
            continue

        shown += 1
        phone_num = item.get("phone", item.get("contact", ""))
        with st.container(border=True):
            badge = "🔴 LOST" if item["status"] == "Lost" else "🟢 FOUND"
            st.markdown(f"### {badge} — {item['item_name']}")
            st.write(f"**Location:** {item['location']}  |  **📞 Phone:** {phone_num}")
            if item["description"]:
                st.write(item["description"])

            b1, b2, b3 = st.columns(3)
            with b1:
                st.link_button("📞 Call Now", f"tel:+91{phone_num}", use_container_width=True)
            with b2:
                msg_text = urllib.parse.quote(f"Hi, I saw your '{item['item_name']}' post on College Lost & Found.")
                st.link_button("💬 WhatsApp", f"https://wa.me{phone_num}?text={msg_text}", use_container_width=True)
            with b3:
                if st.button("✅ Mark Resolved", key=f"del_{idx}", use_container_width=True):
                    delete_item(idx)
                    st.rerun()

    if shown == 0:
        st.info("No matching items found.")
