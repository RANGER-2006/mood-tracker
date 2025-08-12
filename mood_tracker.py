import customtkinter as ctk
from tkinter import messagebox
from PIL import Image, ImageTk
import json, os
from datetime import date
import pyttsx3

# --- Global Variables ---
FILE_TEMPLATE = "moods_{}.json"
USER_FILE = "users.json"
current_user = None
moods = {}

# --- Load and Save Users ---
def load_users():
    if os.path.exists(USER_FILE):
        with open(USER_FILE, "r") as f:
            return json.load(f)
    return {}

def save_users(users):
    with open(USER_FILE, "w") as f:
        json.dump(users, f, indent=4)

# --- Load and Save Moods ---
def load_data(username):
    file = FILE_TEMPLATE.format(username)
    if os.path.exists(file):
        with open(file, "r") as f:
            data = json.load(f)
            for d in list(data.keys()):
                if isinstance(data[d], dict):
                    data[d] = [data[d]]
            return data1
    return {}

def save_data():
    file = FILE_TEMPLATE.format(current_user)
    with open(file, "w") as f:
        json.dump(moods, f, indent=4)

# --- Speech ---
def speak_text(text):
    engine = pyttsx3.init()
    engine.setProperty("rate", 150)
    engine.say(text)
    engine.runAndWait()

# --- Mood Suggestions ---
mood_suggestions = {
    "😊 Happy": "Keep spreading positivity!",
    "😐 Okay": "Why not do something you enjoy today?",
    "😢 Sad": "It's okay to feel sad. Try talking to a friend.",
    "😡 Angry": "Take deep breaths. Maybe a short walk can help.",
    "😴 Tired": "You deserve rest. Try taking a short nap or break."
}

# --- GUI Pages ---
def show_login_page():
    for widget in root.winfo_children():
        widget.destroy()

    def attempt_login():
        username = username_entry.get().strip()
        password = password_entry.get().strip()
        users = load_users()
        if username in users and users[username] == password:
            global current_user, moods
            current_user = username
            moods = load_data(username)
            show_main_app()
        else:
            messagebox.showerror("Login Failed", "Invalid username or password.")

    def attempt_signup():
        username = username_entry.get().strip()
        password = password_entry.get().strip()
        users = load_users()
        if username in users:
            messagebox.showwarning("Sign Up Failed", "Username already exists.")
        elif not username or not password:
            messagebox.showwarning("Invalid Input", "Please enter both username and password.")
        else:
            users[username] = password
            save_users(users)
            messagebox.showinfo("Success", "User registered. Please login.")

    ctk.CTkLabel(root, text="Login or Sign Up", font=("Segoe UI", 22)).pack(pady=20)

    ctk.CTkLabel(root, text="Username:").pack()
    username_entry = ctk.CTkEntry(root, width=250)
    username_entry.pack(pady=5)

    ctk.CTkLabel(root, text="Password:").pack()
    password_entry = ctk.CTkEntry(root, width=250, show="*")
    password_entry.pack(pady=5)

    ctk.CTkButton(root, text="Login", command=attempt_login, fg_color="#4CAF50", width=200).pack(pady=10)
    ctk.CTkButton(root, text="Sign Up", command=attempt_signup, fg_color="#2196F3", width=200).pack(pady=5)

def logout():
    global current_user, moods
    confirm = messagebox.askyesno("Logout", "Are you sure you want to logout?")
    if confirm:
        current_user = None
        moods = {}
        show_login_page()

# --- Main App ---
def show_main_app():
    for widget in root.winfo_children():
        widget.destroy()

    def submit_mood():
        mood = mood_var.get()
        note = note_entry.get("1.0", "end").strip()
        today = str(date.today())

        if not mood:
            messagebox.showwarning("Select Mood", "Please select your mood.")
            return

        entry = {"mood": mood, "note": note}
        if today not in moods:
            moods[today] = []
        moods[today].append(entry)

        save_data()
        update_history()
        mood_var.set("")
        note_entry.delete("1.0", "end")
        show_mood_popup(mood)
        messagebox.showinfo("Saved", f"Mood for {today} saved!")

    def update_history():
        history_list.delete(*history_list.get_children())
        for d in sorted(moods.keys(), key=lambda x: date.fromisoformat(x), reverse=True):
            for entry in moods[d]:
                note = entry.get("note", "")
                mood = entry.get("mood", "")
                note_display = (note[:30] + "...") if len(note) > 30 else note
                history_list.insert("", "end", values=(d, mood, note_display))

    def delete_selected():
        selected = history_list.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select an entry to delete.")
            return

        confirm = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete the selected entry?")
        if not confirm:
            return

        for item in selected:
            values = history_list.item(item, "values")
            d, mood_val, note_val = values
            if d in moods:
                moods[d] = [entry for entry in moods[d] if not (entry.get("mood") == mood_val and ((entry.get("note")[:30] + "...") if len(entry.get("note", "")) > 30 else entry.get("note")) == note_val)]
                if not moods[d]:
                    del moods[d]
            history_list.delete(item)

        save_data()
        messagebox.showinfo("Deleted", "Selected entry deleted.")

    def speak_selected():
        selected = history_list.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select an entry to speak.")
            return

        item = selected[0]
        values = history_list.item(item, "values")
        d, mood_val, note_val = values

        for entry in moods.get(d, []):
            mood = entry.get("mood", "")
            note = entry.get("note", "")
            trimmed_note = (note[:30] + "...") if len(note) > 30 else note
            if mood == mood_val and trimmed_note == note_val:
                text = f"On {d}, your mood was {mood}. Note: {note if note else 'No additional note.'}"
                speak_text(text)
                break

    def show_mood_popup(mood):
        suggestion = mood_suggestions.get(mood, "Take care!")
        image_map = {
            "😊 Happy": "happy.png",
            "😐 Okay": "okay.png",
            "😢 Sad": "sad.png",
            "😡 Angry": "angry.png",
            "😴 Tired": "tired.png"
        }
        img_file = image_map.get(mood)
        img_path = os.path.join("images", img_file)

        popup = ctk.CTkToplevel(root)
        popup.title("Mood Suggestion")
        popup.geometry("320x380")
        popup.resizable(False, False)

        if os.path.exists(img_path):
            img = Image.open(img_path).resize((180, 180))
            photo = ImageTk.PhotoImage(img)
            img_label = ctk.CTkLabel(popup, image=photo, text="")
            img_label.image = photo
            img_label.pack(pady=10)
        else:
            fallback = ctk.CTkLabel(popup, text=mood.split()[0], font=("Segoe UI", 60))
            fallback.pack(pady=10)

        ctk.CTkLabel(popup, text=suggestion, font=("Segoe UI", 14), wraplength=280).pack(pady=10)
        ctk.CTkButton(popup, text="OK", command=popup.destroy).pack(pady=10)

        popup.after(300, lambda: speak_text(suggestion))

    # UI Layout
    ctk.CTkLabel(root, text=f"Welcome, {current_user}!", font=("Segoe UI", 18)).pack(pady=10)
    ctk.CTkLabel(root, text="How are you feeling today?", font=("Segoe UI", 14)).pack()

    mood_var = ctk.StringVar()
    mood_frame = ctk.CTkFrame(root, fg_color="transparent")
    mood_frame.pack(pady=5)

    for mood in mood_suggestions:
        ctk.CTkRadioButton(mood_frame, text=mood, variable=mood_var, value=mood).pack(anchor="w", pady=2)

    ctk.CTkLabel(root, text="Optional Note:").pack(pady=5)
    note_entry = ctk.CTkTextbox(root, height=80, width=500)
    note_entry.pack(pady=5)

    ctk.CTkButton(root, text="➕ Submit Mood", command=submit_mood, fg_color="#4CAF50", width=200).pack(pady=10)

    ctk.CTkLabel(root, text="Mood History", font=("Segoe UI", 16)).pack(pady=5)

    import tkinter.ttk as ttk
    tree_frame = ctk.CTkFrame(root)
    tree_frame.pack(pady=10, padx=10, fill="both", expand=True)

    scrollbar = ttk.Scrollbar(tree_frame)
    scrollbar.pack(side="right", fill="y")

    history_list = ttk.Treeview(tree_frame, columns=("Date", "Mood", "Note"), show="headings", yscrollcommand=scrollbar.set)
    history_list.heading("Date", text="Date")
    history_list.heading("Mood", text="Mood")
    history_list.heading("Note", text="Note")
    history_list.pack(fill="both", expand=True)
    scrollbar.config(command=history_list.yview)

    btn_frame = ctk.CTkFrame(root, fg_color="transparent")
    btn_frame.pack(pady=10)

    ctk.CTkButton(btn_frame, text="🗑 Delete Selected", command=delete_selected, fg_color="#f44336", width=200).pack(side="left", padx=10)
    ctk.CTkButton(btn_frame, text="🔊 Speak Selected", command=speak_selected, fg_color="#2196F3", width=200).pack(side="left", padx=10)

    menu = ctk.CTkSegmentedButton(root, values=["🏠 Home", "🧑 Logout"], command=lambda v: logout() if v == "🧑 Logout" else note_entry.delete("1.0", "end"))
    menu.pack(pady=5)

    update_history()

# --- App Start ---
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

root = ctk.CTk()
root.title("🌤️ Daily Mood Tracker")
root.geometry("800x750")
root.resizable(True, True)

show_login_page()
root.mainloop()
