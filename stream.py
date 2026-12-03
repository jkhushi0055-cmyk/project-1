import json
import random
import string
from pathlib import Path

import streamlit as st

DATA_FILE = Path("data.json")
MAX_AMOUNT = 10000

st.set_page_config(page_title="Bank Management", page_icon="🏦", layout="centered")


# ---------- Data layer (same data.json format as your original code) ----------
def load_data():
    try:
        return json.loads(DATA_FILE.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save_data(data):
    DATA_FILE.write_text(json.dumps(data, indent=2))


def generate_account_no(existing):
    while True:
        chars = (
            random.choices(string.digits, k=3)
            + random.choices(string.ascii_letters, k=2)
            + random.choices("!@#$%^&*()", k=2)
        )
        random.shuffle(chars)
        acc = "".join(chars)
        if all(u["accountNO"] != acc for u in existing):
            return acc


def find_user(data, account_no, pin):
    """Return the matching user dict, or None."""
    account_no = account_no.strip()
    if not pin.isdigit():
        return None
    for u in data:
        if str(u["accountNO"]) == account_no and u["pin"] == int(pin):
            return u
    return None


def login_fields(key):
    """Account number + PIN inputs. Returns (account_no, pin)."""
    c1, c2 = st.columns(2)
    acc = c1.text_input("Account number", key=f"{key}_acc")
    pin = c2.text_input("4-digit PIN", type="password", max_chars=4, key=f"{key}_pin")
    return acc, pin


# ---------- Pages ----------
def page_create():
    st.subheader("Create account")
    with st.form("create_form", clear_on_submit=False):
        name = st.text_input("Full name")
        c1, c2 = st.columns(2)
        age = c1.number_input("Age", min_value=0, max_value=120, value=18, step=1)
        contact = c2.text_input("Contact number")
        email = st.text_input("Email")
        pin = st.text_input("Choose a 4-digit PIN", type="password", max_chars=4)
        submitted = st.form_submit_button("Create account", type="primary")

    if not submitted:
        return

    if not name.strip():
        st.error("Enter your name.")
    elif age < 18:
        st.error("You must be 18 or older to open an account.")
    elif not contact.isdigit():
        st.error("Contact number must contain digits only.")
    elif "@" not in email:
        st.error("Enter a valid email address.")
    elif not (pin.isdigit() and len(pin) == 4):
        st.error("PIN must be exactly 4 digits.")
    else:
        data = load_data()
        info = {
            "name": name.strip(),
            "age": int(age),
            "contact": int(contact),
            "email": email.strip(),
            "pin": int(pin),
            "accountNO": generate_account_no(data),
            "balance": 0,
        }
        data.append(info)
        save_data(data)
        st.success("Account created successfully.")
        st.info(f"Your account number is  `{info['accountNO']}`  — save it, you need it to log in.")


def page_deposit():
    st.subheader("Deposit money")
    acc, pin = login_fields("dep")
    amount = st.number_input(f"Amount (max {MAX_AMOUNT})", min_value=0, step=100, key="dep_amt")

    if st.button("Deposit", type="primary"):
        data = load_data()
        user = find_user(data, acc, pin)
        if user is None:
            st.error("Account number or PIN is incorrect.")
        elif amount <= 0 or amount > MAX_AMOUNT:
            st.error(f"Enter an amount between 1 and {MAX_AMOUNT}.")
        else:
            user["balance"] += int(amount)
            save_data(data)
            st.success(f"Deposited {int(amount)}. New balance: {user['balance']}")


def page_withdraw():
    st.subheader("Withdraw money")
    acc, pin = login_fields("wd")
    amount = st.number_input(f"Amount (max {MAX_AMOUNT})", min_value=0, step=100, key="wd_amt")

    if st.button("Withdraw", type="primary"):
        data = load_data()
        user = find_user(data, acc, pin)
        if user is None:
            st.error("Account number or PIN is incorrect.")
        elif amount <= 0 or amount > MAX_AMOUNT:
            st.error(f"Enter an amount between 1 and {MAX_AMOUNT}.")
        elif amount > user["balance"]:
            st.error(f"Insufficient balance. You have {user['balance']}.")
        else:
            user["balance"] -= int(amount)
            save_data(data)
            st.success(f"Withdrew {int(amount)}. New balance: {user['balance']}")


def page_details():
    st.subheader("Account details")
    acc, pin = login_fields("det")

    if st.button("Show details", type="primary"):
        user = find_user(load_data(), acc, pin)
        if user is None:
            st.error("Account number or PIN is incorrect.")
            return
        st.metric("Balance", user["balance"])
        st.table(
            {
                "Name": user["name"],
                "Age": user["age"],
                "Contact": user["contact"],
                "Email": user["email"],
                "Account number": user["accountNO"],
            }.items()
        )


def page_update():
    st.subheader("Update details")
    st.caption("You can't change the account number or balance.")
    acc, pin = login_fields("upd")

    # Step 1: verify and remember who is logged in for this page
    if st.button("Find my account"):
        if find_user(load_data(), acc, pin) is None:
            st.session_state.pop("upd_ok", None)
            st.error("Account number or PIN is incorrect.")
        else:
            st.session_state["upd_ok"] = (acc.strip(), pin)

    creds = st.session_state.get("upd_ok")
    if not creds:
        return

    data = load_data()
    user = find_user(data, *creds)
    if user is None:
        st.session_state.pop("upd_ok", None)
        return

    # Step 2: edit form, pre-filled with current values
    with st.form("update_form"):
        name = st.text_input("Name", value=user["name"])
        c1, c2 = st.columns(2)
        age = c1.number_input("Age", min_value=0, max_value=120, value=int(user["age"]))
        contact = c2.text_input("Contact", value=str(user["contact"]))
        email = st.text_input("Email", value=user["email"])
        new_pin = st.text_input("PIN", value=str(user["pin"]), type="password", max_chars=4)
        save = st.form_submit_button("Save changes", type="primary")

    if save:
        if not name.strip():
            st.error("Name can't be empty.")
        elif not contact.isdigit():
            st.error("Contact number must contain digits only.")
        elif "@" not in email:
            st.error("Enter a valid email address.")
        elif not (new_pin.isdigit() and len(new_pin) == 4):
            st.error("PIN must be exactly 4 digits.")
        else:
            user.update(
                name=name.strip(),
                age=int(age),
                contact=int(contact),
                email=email.strip(),
                pin=int(new_pin),
            )
            save_data(data)
            st.session_state["upd_ok"] = (creds[0], new_pin)
            st.success("Details updated successfully.")


def page_delete():
    st.subheader("Delete account")
    st.warning("This permanently removes your account and balance.")
    acc, pin = login_fields("del")
    confirm = st.checkbox("I understand and want to delete my account")

    if st.button("Delete account", type="primary"):
        data = load_data()
        user = find_user(data, acc, pin)
        if user is None:
            st.error("Account number or PIN is incorrect.")
        elif not confirm:
            st.error("Tick the confirmation box first.")
        else:
            data.remove(user)
            save_data(data)
            st.success("Account deleted.")


# ---------- Layout ----------
st.title("🏦 Bank Management System")

PAGES = {
    "Create account": page_create,
    "Deposit money": page_deposit,
    "Withdraw money": page_withdraw,
    "Account details": page_details,
    "Update details": page_update,
    "Delete account": page_delete,
}

choice = st.sidebar.radio("Menu", list(PAGES))
PAGES[choice]()