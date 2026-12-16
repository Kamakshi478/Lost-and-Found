import json
import os
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
USERS_FILE = os.path.join(BASE_DIR, "users.json")
VALID_DEPARTMENTS = ["CSE", "ISE", "ECE", "EEE", "MECH", "CIVIL", "AIML"]

def load_users():
    if not os.path.exists(USERS_FILE):
        return []
    with open(USERS_FILE, "r") as f:
        return json.load(f)

def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=4)

def validate_student(student_id, name, email, department, password):
    # 1. Type checking
    if not all(isinstance(x, str) for x in [student_id, name, email, department, password]):
        return False, "Invalid input data type."

    # Empty check
    if not all([student_id, name, email, department, password]):
        return False, "All fields are required."

    # 2. Alphanumeric validation (Student ID)
    if not student_id.isalnum():
        return False, "Student ID must contain only letters and numbers."

    # 3. Gmail verification
    if not email.lower().endswith("@gmail.com"):
        return False, "Only @gmail.com email addresses are allowed."

    # 4. Department verification
    if department.upper() not in VALID_DEPARTMENTS:
        return False, f"Invalid department. Choose from: {', '.join(VALID_DEPARTMENTS)}"

    # 5. Password verification (min 6 chars, at least 1 letter & 1 number)
    if len(password) < 6 or not re.search(r"[A-Za-z]", password) or not re.search(r"[0-9]", password):
        return False, "Password must be at least 6 characters with both letters and numbers."

    return True, "Valid"

def register_student(student_id, name, email, department, password):
    is_valid, msg = validate_student(student_id, name, email, department, password)
    if not is_valid:
        return False, msg

    users = load_users()
    email = email.lower()
    if any(u["email"] == email for u in users):
        return False, "EXISTS"

    users.append({
        "student_id": student_id,
        "name": name,
        "email": email,
        "department": department.upper(),
        "password": password
    })
    save_users(users)
    return True, "Registration successful! Please login."

def login_student(email, password):
    users = load_users()
    email = email.lower()
    for user in users:
        if user["email"] == email and user["password"] == password:
            return user
    return None

def reset_password(email, student_id, new_password):
    if len(new_password) < 6 or not re.search(r"[A-Za-z]", new_password) or not re.search(r"[0-9]", new_password):
        return False, "New password must be 6+ characters with letters and numbers."

    users = load_users()
    email = email.lower()
    for user in users:
        if user["email"] == email and user["student_id"] == student_id:
            user["password"] = new_password
            save_users(users)
            return True, "Password updated! Please login."

    return False, "No student found matching that Gmail and Student ID."
