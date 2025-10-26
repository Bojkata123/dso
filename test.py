import tkinter as tk
from tkinter import ttk
import json
import keyboard
import time
import win32api, win32con
from inventory_grid import inventory_grid

# ------------------------
# Functions
# ------------------------

def load_last_selection():
    """Load last saved squares, hotkey, and delay"""
    try:
        with open("selected_squares.json", "r") as f:
            selected = json.load(f)
        for r in range(1,5):
            for c in range(1,8):
                var_grid[r][c].set(1 if [r,c] in selected else 0)
    except FileNotFoundError:
        pass

    try:
        with open("hotkey.json", "r") as f:
            hotkey_data = json.load(f)
            hotkey_var.set(hotkey_data.get("hotkey","X"))
    except FileNotFoundError:
        hotkey_var.set("X")

    try:
        with open("click_delay.json", "r") as f:
            delay_data = json.load(f)
            delay_var.set(delay_data.get("delay", 0.05))
    except FileNotFoundError:
        delay_var.set(0.05)

def save_selection():
    """Automatically save current checkbox selection and delay"""
    selected = []
    for r in range(1,5):
        for c in range(1,8):
            if var_grid[r][c].get():
                selected.append([r,c])
    with open("selected_squares.json", "w") as f:
        json.dump(selected, f)
    with open("click_delay.json", "w") as f:
        json.dump({"delay": delay_var.get()}, f)

def fast_double_click(cx, cy, delay):
    win32api.SetCursorPos((int(cx), int(cy)))
    for _ in range(2):
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
        time.sleep(delay)

def execute_selection():
    try:
        with open("selected_squares.json", "r") as f:
            selected = json.load(f)
    except FileNotFoundError:
        return

    delay = float(delay_var.get())
    old_x, old_y = win32api.GetCursorPos()

    keyboard.press_and_release("i")
    time.sleep(0.05)

    for r, c in selected:
        cx, cy = inventory_grid[r][c]["center"]
        fast_double_click(cx, cy, delay)
        time.sleep(delay)

    keyboard.press_and_release("i")
    win32api.SetCursorPos((old_x, old_y))

# ------------------------
# Hotkey Recording
# ------------------------
def record_hotkey():
    hotkey_var.set("Press any key...")
    root.bind("<Key>", set_hotkey_once)

def set_hotkey_once(event):
    key = event.keysym.upper()
    hotkey_var.set(key)
    with open("hotkey.json", "w") as f:
        json.dump({"hotkey": key}, f)
    try:
        keyboard.remove_all_hotkeys()
    except:
        pass
    keyboard.add_hotkey(key, execute_selection)
    root.unbind("<Key>")

# ------------------------
# Auto-save on checkbox change
# ------------------------
def checkbox_callback(*args):
    save_selection()

# ------------------------
# UI Setup
# ------------------------
root = tk.Tk()
root.title("Inventory Selector")
root.configure(bg="#2e2e2e")
root.geometry("600x300")
root.resizable(False, False)

style = ttk.Style()
style.theme_use("clam")
style.configure("TCheckbutton", background="#2e2e2e", foreground="white", font=("Arial", 10))
style.configure("TLabel", background="#2e2e2e", foreground="white", font=("Arial", 10))
style.configure("TButton", background="#444", foreground="white", font=("Arial", 10), padding=5)

# Grid of checkboxes
var_grid = {}
for r in range(1,5):
    var_grid[r] = {}
    for c in range(1,8):
        var_grid[r][c] = tk.IntVar()
        var_grid[r][c].trace_add("write", checkbox_callback)
        cb = ttk.Checkbutton(root, text=f"{r},{c}", variable=var_grid[r][c])
        cb.grid(row=r-1, column=c-1, padx=5, pady=5)

# Hotkey label
tk.Label(root, text="Execution Hotkey:").grid(row=4, column=0, columnspan=2, sticky="w", padx=5, pady=5)
hotkey_var = tk.StringVar(value="X")
hotkey_label = tk.Label(root, textvariable=hotkey_var, background="#2e2e2e", foreground="yellow", font=("Arial", 10))
hotkey_label.grid(row=4, column=2, sticky="w")

# Click delay input
tk.Label(root, text="Click Delay (s):").grid(row=4, column=3, columnspan=2, sticky="w", padx=5, pady=5)
delay_var = tk.DoubleVar(value=0.05)
delay_entry = tk.Entry(root, textvariable=delay_var, width=5, font=("Arial",10))
delay_entry.grid(row=4, column=5, sticky="w")

# Record hotkey button
btn_record = ttk.Button(root, text="Record Hotkey", command=record_hotkey)
btn_record.grid(row=5, column=0, columnspan=7, pady=10, sticky="we", padx=5)

# Load previous selections
load_last_selection()

root.mainloop()
