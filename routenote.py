import tkinter as tk
from tkinter import ttk
import json
from pathlib import Path
import ctypes, sys
import queue
import time
import pyperclip
import keyboard
import shutil

_mutex = ctypes.windll.kernel32.CreateMutexW(None, False, "Global\\RouteNoteSingleInstanceMutex")
if ctypes.windll.kernel32.GetLastError() == 183:
    sys.exit(0)

def home_folder():
    if getattr(sys, "frozen", False):
        file_folder = Path.home() / "RouteNote"
        file_folder.mkdir(parents=True, exist_ok=True)
        user_templates = file_folder / "templates.json"
        if not user_templates.exists():
            bundled_templates = Path(sys._MEIPASS) / "templates.json"
            shutil.copy2(bundled_templates, user_templates)
        return file_folder
    else:
        file = Path(__file__).resolve()
        file_folder = file.parent
        return file_folder
    
def load_templates(config_path):
    with config_path.open("r", encoding="utf-8") as f:
        return json.load(f)

def dialog_box(queue_name):
    result = None
    # Window
    box = tk.Tk()
    box.title("Asset ID / Serial #")
    box.geometry("300x220")
    box.attributes("-topmost", True)
    box.configure(bg="#1e1e2e")
    
    # Theme
    style = ttk.Style(box)
    style.theme_use("clam")
    style.configure(".", font=("Segoe UI", 10), background="#1E1E2E", foreground="#CDD6F4")
    style.configure("TButton", background="#89B4FA", foreground="#1E1E2E", font=("Segoe UI", 10, "bold"), padding=(10, 5))
    style.map("TButton", background=[("active", "#B4BEFE"), ("pressed", "#74C7EC")])
    style.configure("TEntry", fieldbackground="#313244", foreground="#CDD6F4", insertcolor="#CDD6F4")
    
    # Queue Name
    queue = ttk.Label(box, text=f"Queue: {queue_name}")
    queue.pack(pady=10)
    
    # Asset ID text
    asset_text = ttk.Label(box, text="Asset ID:")
    asset_text.place(x=85, y=40)
    
    # Asset ID entry
    asset_entry = ttk.Entry(box)
    asset_entry.place(x=85, y=60)
    asset_entry.bind("<Return>", lambda e: serial_entry.focus_set())
    asset_entry.bind("<KP_Enter>", lambda e: serial_entry.focus_set())
    
    # Serial Number text
    serial_text = ttk.Label(box, text="Serial Number:")
    serial_text.place(x=85, y=90)
    
    # Serial Number entry
    serial_entry = ttk.Entry(box)
    serial_entry.place(x=85, y=110)
    
    def on_confirm(event=None):
        nonlocal result
        asset = asset_entry.get().strip() or "N/A"
        serial = serial_entry.get().strip() or "N/A"
        result = (asset, serial)
        box.destroy()
    
    def on_cancel(event=None):
        box.destroy()

    # Confirm button
    confirm_btn = ttk.Button(box, command=on_confirm, text="Confirm", width=7)
    confirm_btn.place(x=160, y=155)
    
    # Cancel button
    cancel_btn = ttk.Button(box, command=on_cancel, text="Cancel", width=7)
    cancel_btn.place(x=70, y=155)
    
    serial_entry.bind("<Return>", on_confirm)
    serial_entry.bind("<KP_Enter>", on_cancel)
    box.focus_force()
    box.mainloop()
    return result

def paste_template(trigger, template_note, asset, serial):
    asset_key = template_note.replace("{asset_id}", asset)
    serial_key = asset_key.replace("{serial_num}", serial)
    
    old_clipboard = pyperclip.paste()
    pyperclip.copy(serial_key)
    time.sleep(0.05)
    
    for _ in range(len(trigger)):
        keyboard.send("backspace")
    time.sleep(0.05)
    
    for _ in range(10):
        if pyperclip.paste() == serial_key:
            break
        time.sleep(0.05)
    
    keyboard.send("ctrl+v")
    time.sleep(0.75)
    pyperclip.copy(old_clipboard)
    
def live_listener(templates):
    buffer = ""
    matched_trigger = None
    
    max_len = max(len(k) for k in templates.keys())
    
    def on_key(event):
        nonlocal buffer, matched_trigger
        
        if event.name == "backspace":
            buffer = buffer[:-1]
        
        if len(event.name) == 1:
            buffer += event.name
            buffer = buffer[-max_len:]
            
        for trigger in templates.keys():
            if buffer.endswith(trigger):
                buffer = ""
                matched_trigger = trigger
                break
            
    keyboard.on_release(on_key)
    print("RouteNote running... Press Ctrl+Alt+Q to quit.")
    
    while not keyboard.is_pressed("ctrl+alt+q"):
        time.sleep(0.05)
        if matched_trigger is not None:
            trigger = matched_trigger
            matched_trigger = None
            target_queue = templates[trigger]["target_queue"]
            note_text = templates[trigger]["note"]
            result = dialog_box(target_queue)
            if result is not None:
                asset, serial = result
                time.sleep(0.3)
                paste_template(trigger, note_text, asset, serial)
    keyboard.unhook_all()
    
if __name__ == "__main__":
    file_path = home_folder() / "templates.json"
    templates = load_templates(file_path)
    live_listener(templates)

