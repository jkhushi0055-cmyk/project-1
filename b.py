import json
import random
import string
import tkinter as tk
from tkinter import ttk, messagebox

DB_FILE = "data.json"
MAX_AMOUNT = 10000


# ---------------------------------------------------------------- data layer
class Bank:
    def __init__(self):
        self.data = []
        self.load()

    def load(self):
        try:
            with open(DB_FILE, "r") as fs:
                self.data = json.load(fs)
        except (FileNotFoundError, json.JSONDecodeError):
            self.data = []

    def save(self):
        with open(DB_FILE, "w") as fs:
            json.dump(self.data, fs, indent=2)

    def generate_account(self):
        while True:
            chars = (
                random.choices(string.digits, k=3)
                + random.choices(string.ascii_letters, k=2)
                + random.choices("!@#$%^&*()", k=2)
            )
            random.shuffle(chars)
            acc = "".join(chars)
            if not any(u["accountNO"] == acc for u in self.data):
                return acc

    def find(self, account_no, pin):
        for u in self.data:
            if u["accountNO"] == account_no and u["pin"] == pin:
                return u
        return None


# ------------------------------------------------------------------ helpers
def parse_pin(text):
    text = text.strip()
    if len(text) != 4 or not text.isdigit():
        return None
    return int(text)


def parse_amount(text):
    try:
        amount = int(text.strip())
    except ValueError:
        return None
    if amount <= 0 or amount > MAX_AMOUNT:
        return None
    return amount


def add_field(parent, row, label, show=None):
    ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", padx=8, pady=6)
    entry = ttk.Entry(parent, width=32, show=show or "")
    entry.grid(row=row, column=1, padx=8, pady=6)
    return entry


def clear(*entries):
    for e in entries:
        e.delete(0, tk.END)


# ---------------------------------------------------------------------- app
class BankApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Bank Management System")
        self.geometry("520x470")
        self.resizable(False, False)
        self.bank = Bank()

        ttk.Label(self, text="Bank Management System",
                  font=("Segoe UI", 16, "bold")).pack(pady=(12, 4))

        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=10, pady=10)

        for name, builder in [
            ("Create", self.build_create),
            ("Deposit", self.build_deposit),
            ("Withdraw", self.build_withdraw),
            ("Details", self.build_details),
            ("Update", self.build_update),
            ("Delete", self.build_delete),
        ]:
            frame = ttk.Frame(nb, padding=10)
            nb.add(frame, text=name)
            builder(frame)

    # ---- create account
    def build_create(self, f):
        self.c_name = add_field(f, 0, "Name")
        self.c_age = add_field(f, 1, "Age")
        self.c_contact = add_field(f, 2, "Contact")
        self.c_email = add_field(f, 3, "Email")
        self.c_pin = add_field(f, 4, "4-digit PIN", show="*")
        ttk.Button(f, text="Create Account", command=self.create_account).grid(
            row=5, column=0, columnspan=2, pady=16)

    def create_account(self):
        name = self.c_name.get().strip()
        email = self.c_email.get().strip()
        pin = parse_pin(self.c_pin.get())
        try:
            age = int(self.c_age.get())
            contact = int(self.c_contact.get())
        except ValueError:
            return messagebox.showerror("Error", "Age and contact must be numbers.")

        if not name or "@" not in email:
            return messagebox.showerror("Error", "Enter a valid name and email.")
        if age < 18:
            return messagebox.showerror("Error", "You must be 18 or older.")
        if pin is None:
            return messagebox.showerror("Error", "PIN must be exactly 4 digits.")

        info = {
            "name": name, "age": age, "contact": contact, "email": email,
            "pin": pin, "accountNO": self.bank.generate_account(), "balance": 0,
        }
        self.bank.data.append(info)
        self.bank.save()
        messagebox.showinfo(
            "Account created",
            f"Account created successfully!\n\nYour account number:\n{info['accountNO']}\n\n"
            "Please remember it.")
        clear(self.c_name, self.c_age, self.c_contact, self.c_email, self.c_pin)

    # ---- deposit
    def build_deposit(self, f):
        self.d_acc = add_field(f, 0, "Account number")
        self.d_pin = add_field(f, 1, "PIN", show="*")
        self.d_amt = add_field(f, 2, "Amount")
        ttk.Button(f, text="Deposit", command=self.deposit).grid(
            row=3, column=0, columnspan=2, pady=16)

    def deposit(self):
        user = self.bank.find(self.d_acc.get().strip(), parse_pin(self.d_pin.get()))
        if not user:
            return messagebox.showerror("Error", "No such user exists.")
        amount = parse_amount(self.d_amt.get())
        if amount is None:
            return messagebox.showerror(
                "Error", f"Enter an amount between 1 and {MAX_AMOUNT}.")
        user["balance"] += amount
        self.bank.save()
        messagebox.showinfo("Success",
                            f"Money deposited successfully.\nNew balance: {user['balance']}")
        clear(self.d_pin, self.d_amt)

    # ---- withdraw
    def build_withdraw(self, f):
        self.w_acc = add_field(f, 0, "Account number")
        self.w_pin = add_field(f, 1, "PIN", show="*")
        self.w_amt = add_field(f, 2, "Amount")
        ttk.Button(f, text="Withdraw", command=self.withdraw).grid(
            row=3, column=0, columnspan=2, pady=16)

    def withdraw(self):
        user = self.bank.find(self.w_acc.get().strip(), parse_pin(self.w_pin.get()))
        if not user:
            return messagebox.showerror("Error", "No such user exists.")
        amount = parse_amount(self.w_amt.get())
        if amount is None:
            return messagebox.showerror(
                "Error", f"Enter an amount between 1 and {MAX_AMOUNT}.")
        if amount > user["balance"]:
            return messagebox.showerror("Error", "Insufficient balance.")
        user["balance"] -= amount
        self.bank.save()
        messagebox.showinfo("Success",
                            f"Money withdrawn successfully.\nNew balance: {user['balance']}")
        clear(self.w_pin, self.w_amt)

    # ---- details
    def build_details(self, f):
        self.s_acc = add_field(f, 0, "Account number")
        self.s_pin = add_field(f, 1, "PIN", show="*")
        ttk.Button(f, text="Show Details", command=self.show_details).grid(
            row=2, column=0, columnspan=2, pady=12)
        self.s_out = tk.Text(f, height=9, width=48, state="disabled")
        self.s_out.grid(row=3, column=0, columnspan=2, padx=8)

    def show_details(self):
        user = self.bank.find(self.s_acc.get().strip(), parse_pin(self.s_pin.get()))
        self.s_out.config(state="normal")
        self.s_out.delete("1.0", tk.END)
        if not user:
            self.s_out.config(state="disabled")
            return messagebox.showerror("Error", "No such user exists.")
        for key, value in user.items():
            shown = "****" if key == "pin" else value
            self.s_out.insert(tk.END, f"{key}: {shown}\n")
        self.s_out.config(state="disabled")

    # ---- update
    def build_update(self, f):
        self.u_acc = add_field(f, 0, "Account number")
        self.u_pin = add_field(f, 1, "Current PIN", show="*")
        ttk.Label(f, text="Leave blank to keep the current value "
                          "(account number & balance can't be changed)",
                  foreground="gray").grid(row=2, column=0, columnspan=2, pady=4)
        self.u_name = add_field(f, 3, "New name")
        self.u_age = add_field(f, 4, "New age")
        self.u_email = add_field(f, 5, "New email")
        self.u_contact = add_field(f, 6, "New contact")
        self.u_newpin = add_field(f, 7, "New PIN", show="*")
        ttk.Button(f, text="Update Details", command=self.update_details).grid(
            row=8, column=0, columnspan=2, pady=12)

    def update_details(self):
        user = self.bank.find(self.u_acc.get().strip(), parse_pin(self.u_pin.get()))
        if not user:
            return messagebox.showerror("Error", "No such user exists.")

        name = self.u_name.get().strip()
        email = self.u_email.get().strip()
        age = self.u_age.get().strip()
        contact = self.u_contact.get().strip()
        newpin = self.u_newpin.get().strip()

        try:
            if age:
                age_val = int(age)
                if age_val < 18:
                    return messagebox.showerror("Error", "Age must be 18 or older.")
                user["age"] = age_val
            if contact:
                user["contact"] = int(contact)
        except ValueError:
            return messagebox.showerror("Error", "Age and contact must be numbers.")
        if newpin:
            pin_val = parse_pin(newpin)
            if pin_val is None:
                return messagebox.showerror("Error", "PIN must be exactly 4 digits.")
            user["pin"] = pin_val
        if email:
            if "@" not in email:
                return messagebox.showerror("Error", "Enter a valid email.")
            user["email"] = email
        if name:
            user["name"] = name

        self.bank.save()
        messagebox.showinfo("Success", "Details updated successfully.")
        clear(self.u_pin, self.u_name, self.u_age, self.u_email,
              self.u_contact, self.u_newpin)

    # ---- delete
    def build_delete(self, f):
        self.x_acc = add_field(f, 0, "Account number")
        self.x_pin = add_field(f, 1, "PIN", show="*")
        ttk.Button(f, text="Delete Account", command=self.delete_account).grid(
            row=2, column=0, columnspan=2, pady=16)

    def delete_account(self):
        user = self.bank.find(self.x_acc.get().strip(), parse_pin(self.x_pin.get()))
        if not user:
            return messagebox.showerror("Error", "No such user exists.")
        if messagebox.askyesno("Confirm", "Do you really want to delete your account?"):
            self.bank.data.remove(user)
            self.bank.save()
            messagebox.showinfo("Success", "User deleted successfully.")
            clear(self.x_acc, self.x_pin)


if __name__ == "__main__":
    BankApp().mainloop()
