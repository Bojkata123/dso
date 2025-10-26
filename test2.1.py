import tkinter as tk
from tkinter import ttk
import json
import keyboard
import time
import win32api, win32con
from inventory_grid import inventory_grid  # precomputed centers

# ------------------------
# Globals
# ------------------------
ACTIONS_FILE = "actions.json"
actions = []
registered_hotkeys = []

# ------------------------
# Utility Functions
# ------------------------
def number_to_square(n):
    row = (n - 1) // 7 + 1
    col = (n - 1) % 7 + 1
    return (row, col)

def parse_squares_by_number(squares_str):
    result = []
    for part in squares_str.split(","):
        part = part.strip()
        if not part:
            continue
        try:
            n = int(part)
            result.append(number_to_square(n))
        except:
            pass
    return result

def fast_click(cx, cy, clicks, delay):
    win32api.SetCursorPos((int(cx), int(cy)))
    for _ in range(clicks):
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
        time.sleep(delay)

def execute_action(action_data):
    if not action_data["active"]:
        return
    squares = parse_squares_by_number(action_data["squares"])
    clicks = int(action_data["clicks"])
    delay = float(action_data["delay"])
    old_x, old_y = win32api.GetCursorPos()

    keyboard.press_and_release("i")
    time.sleep(0.2)
    for r, c in squares:
        cx, cy = inventory_grid[r][c]["center"]
        fast_click(cx, cy, clicks, delay)
        time.sleep(delay)
    keyboard.press_and_release("i")
    win32api.SetCursorPos((old_x, old_y))

# ------------------------
# Hotkeys
# ------------------------
def register_hotkeys():
    for hk in registered_hotkeys:
        try:
            keyboard.remove_hotkey(hk)
        except:
            pass
    registered_hotkeys.clear()

    for action in actions:
        if action["active_var"].get() and action["hotkey_var"].get():
            hk = keyboard.add_hotkey(
                action["hotkey_var"].get(),
                lambda d=action: execute_action({
                    "squares": d["squares_var"].get(),
                    "clicks": int(d["clicks_var"].get()),
                    "delay": float(d["delay_var"].get()),
                    "active": d["active_var"].get()
                })
            )
            registered_hotkeys.append(hk)

# ------------------------
# Persistence
# ------------------------
def save_actions():
    data = []
    for action in actions:
        action_data = {
            "name": action["name_var"].get(),
            "hotkey": action["hotkey_var"].get(),
            "squares": action["squares_var"].get(),
            "clicks": int(action["clicks_var"].get()),
            "delay": float(action["delay_var"].get()),
            "active": action["active_var"].get()
        }
        data.append(action_data)
    with open(ACTIONS_FILE, "w") as f:
        json.dump(data, f)

def load_actions():
    try:
        with open(ACTIONS_FILE, "r") as f:
            data = json.load(f)
        return data
    except FileNotFoundError:
        return []

# ------------------------
# UI
# ------------------------
def delete_action_row(action):
    action["frame"].destroy()
    actions.remove(action)
    save_actions()
    register_hotkeys()

def add_action_row(name="", hotkey="", squares="", clicks=2, delay=0.05, active=True):
    row_frame = tk.Frame(actions_frame, bg="#2b2b2b", bd=1, relief="flat")
    row_frame.pack(fill="x", pady=2, padx=5)

    # Alternate row coloring for readability
    row_index = len(actions)
    if row_index % 2 == 0:
        row_frame.configure(bg="#2c2c2c")

    # Variables
    name_var = tk.StringVar(value=name)
    hotkey_var = tk.StringVar(value=hotkey)
    squares_var = tk.StringVar(value=squares)
    clicks_var = tk.StringVar(value=str(clicks))
    delay_var = tk.StringVar(value=str(delay))
    active_var = tk.BooleanVar(value=active)

    # Entries
    tk.Entry(row_frame, textvariable=name_var, width=12, bg="#3a3a3a", fg="white", insertbackground="white").pack(side="left", padx=3, pady=2)
    tk.Entry(row_frame, textvariable=hotkey_var, width=5, bg="#3a3a3a", fg="white", insertbackground="white").pack(side="left", padx=3)
    tk.Entry(row_frame, textvariable=squares_var, width=20, bg="#3a3a3a", fg="white", insertbackground="white").pack(side="left", padx=3)
    tk.Entry(row_frame, textvariable=clicks_var, width=3, bg="#3a3a3a", fg="white", insertbackground="white").pack(side="left", padx=3)
    tk.Entry(row_frame, textvariable=delay_var, width=5, bg="#3a3a3a", fg="white", insertbackground="white").pack(side="left", padx=3)

    # Active checkbox (ttk)
    cb = ttk.Checkbutton(row_frame, variable=active_var)
    cb.pack(side="left", padx=3)

    # Delete button
    btn_delete = tk.Button(row_frame, text="🗑️", bg="#aa2222", fg="white", command=lambda: delete_action_row(action))
    btn_delete.pack(side="right", padx=3)

    action = {
        "frame": row_frame,
        "name_var": name_var,
        "hotkey_var": hotkey_var,
        "squares_var": squares_var,
        "clicks_var": clicks_var,
        "delay_var": delay_var,
        "active_var": active_var
    }
    actions.append(action)

# ------------------------
# Main window
# ------------------------
root = tk.Tk()
root.title("Inventory Multi-Swap Pro")
root.configure(bg="#1e1e1e")
root.geometry("900x450")

# Header
header_frame = tk.Frame(root, bg="#1e1e1e")
header_frame.pack(fill="x", pady=5)
headers = ["Name", "Hotkey", "Squares", "Clicks", "Delay", "Active", "Delete"]
for h in headers:
    tk.Label(header_frame, text=h, bg="#1e1e1e", fg="white", font=("Arial", 10, "bold")).pack(side="left", padx=5)

# Actions container
actions_frame = tk.Frame(root, bg="#1e1e1e")
actions_frame.pack(fill="both", expand=True, pady=5)

# Load previous actions
for act in load_actions():
    add_action_row(act["name"], act["hotkey"], act["squares"], act["clicks"], act["delay"], act["active"])

# Blank row for new action
add_action_row()

# Bottom controls
controls_frame = tk.Frame(root, bg="#1e1e1e")
controls_frame.pack(fill="x", pady=5)
tk.Button(controls_frame, text="Save & Register Hotkeys", bg="#2277aa", fg="white", command=lambda:[save_actions(), register_hotkeys()]).pack(side="left", padx=5)
tk.Button(controls_frame, text="Add Action", bg="#44aa44", fg="white", command=lambda:add_action_row()).pack(side="left", padx=5)

# Initial hotkeys
register_hotkeys()

root.mainloop()
