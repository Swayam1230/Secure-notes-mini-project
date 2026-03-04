import hashlib
import json
import os
import tkinter as tk
from tkinter import simpledialog, messagebox
from cryptography.fernet import Fernet

os.makedirs("notes", exist_ok=True)

if not os.path.exists("secret.key"):
    with open("secret.key", "wb") as f:
        f.write(Fernet.generate_key())
with open("secret.key", "rb") as f:
    key = f.read()
fernet = Fernet(key)

if not os.path.exists("users.json"):
    with open("users.json", "w") as f:
        json.dump({}, f)

with open("users.json", "r") as f:
    users = json.load(f)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def save_users():
    with open("users.json", "w") as f:
        json.dump(users, f)

root = tk.Tk()
root.title("Secure Notes App")
root.geometry("400x300")
current_user = None

def signup():
    username = simpledialog.askstring("Signup", "Enter username:")
    if username in users:
        messagebox.showerror("Error", "Username already exists.")
        return
    password = simpledialog.askstring("Signup", "Enter password:", show='*')
    users[username] = hash_password(password)
    save_users()
    messagebox.showinfo("Success", "Signup successful.")

def login():
    global current_user
    username = simpledialog.askstring("Login", "Enter username:")
    password = simpledialog.askstring("Login", "Enter password:", show='*')
    if users.get(username) == hash_password(password):
        current_user = username
        messagebox.showinfo("Success", f"Welcome, {username}!")
    else:
        messagebox.showerror("Error", "Invalid credentials.")

def save_note():
    if not current_user:
        messagebox.showerror("Error", "You must log in first.")
        return
    note = simpledialog.askstring("Note", "Enter your note:")
    encrypted_note = fernet.encrypt(note.encode())
    with open(f"notes/{current_user}.txt", "ab") as f:
        f.write(encrypted_note + b"\n")
    messagebox.showinfo("Saved", "Note saved securely.")

def view_notes():
    if not current_user:
        messagebox.showerror("Error", "You must log in first.")
        return
    try:
        with open(f"notes/{current_user}.txt", "rb") as f:
            notes = [fernet.decrypt(line.strip()).decode() for line in f.readlines()]
        messagebox.showinfo("Your Notes", "\n".join(notes))
    except FileNotFoundError:
        messagebox.showinfo("No Notes", "You have no saved notes yet.")

tk.Button(root, text="Sign Up", width=20, command=signup).pack(pady=10)
tk.Button(root, text="Log In", width=20, command=login).pack(pady=10)
tk.Button(root, text="Save Note", width=20, command=save_note).pack(pady=10)
tk.Button(root, text="View Notes", width=20, command=view_notes).pack(pady=10)
root.mainloop()