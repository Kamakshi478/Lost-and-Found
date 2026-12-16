import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ITEMS_FILE = os.path.join(BASE_DIR, "items.json")

def load_items():
    if not os.path.exists(ITEMS_FILE):
        return []
    with open(ITEMS_FILE, "r") as f:
        return json.load(f)

def save_items(items):
    with open(ITEMS_FILE, "w") as f:
        json.dump(items, f, indent=4)

def add_item(status, item_name, location, description, phone, posted_by):
    if not (phone.isdigit() and len(phone) == 10):
        return False, "Please enter a valid 10-digit mobile number."

    items = load_items()
    items.insert(0, {
        "status": status,
        "item_name": item_name,
        "location": location,
        "description": description,
        "phone": phone,
        "posted_by": posted_by
    })
    save_items(items)
    return True, "Item posted successfully!"

def delete_item(index):
    items = load_items()
    if 0 <= index < len(items):
        items.pop(index)
        save_items(items)
