import tkinter as tk
from tkinter import ttk
import json
import keyboard
import time
import win32api, win32con
from inventory_grid import inventory_grid  # Your precomputed square centers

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
    """
    Convert a 1-based square number to (row, col)
    Row-major order, 7 columns per row
    """
    row = (n - 1) // 7 + 1
    col = (n - 1) % 7 + 1
    return (row, col)

def parse_squares_by_number(squares_str):
    """
    Convert input like '1,9,14' into list of (row,col) tuples
    """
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
    # Remove old hotkeys
    for hk in registered_hotkeys:
        try:
            keyboard.remove_hotkey(hk)
        except:
            pass
    registered_hotkeys.clear()

    # Register current actions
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
# Actions Persistence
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
# UI Setup
# ------------------------
def add_action_row(name="", hotkey="", squares="", clicks=2, delay=0.05, active=True):
    row_frame = ttk.Frame(actions_frame)
    row_frame.pack(fill="x", pady=2)

    name_var = tk.StringVar(value=name)
    hotkey_var = tk.StringVar(value=hotkey)
    squares_var = tk.StringVar(value=squares)
    clicks_var = tk.StringVar(value=str(clicks))
    delay_var = tk.StringVar(value=str(delay))
    active_var = tk.BooleanVar(value=active)

    ttk.Entry(row_frame, textvariable=name_var, width=12).pack(side="left", padx=2)
    ttk.Entry(row_frame, textvariable=hotkey_var, width=5).pack(side="left", padx=2)
    ttk.Entry(row_frame, textvariable=squares_var, width=20).pack(side="left", padx=2)
    ttk.Entry(row_frame, textvariable=clicks_var, width=3).pack(side="left", padx=2)
    ttk.Entry(row_frame, textvariable=delay_var, width=5).pack(side="left", padx=2)
    ttk.Checkbutton(row_frame, variable=active_var).pack(side="left", padx=2)

    actions.append({
        "frame": row_frame,
        "name_var": name_var,
        "hotkey_var": hotkey_var,
        "squares_var": squares_var,
        "clicks_var": clicks_var,
        "delay_var": delay_var,
        "active_var": active_var
    })

root = tk.Tk()
root.title("Inventory Multi-Swap")
root.configure(bg="#2e2e2e")
root.geometry("800x400")

style = ttk.Style()
style.theme_use("clam")
style.configure("TCheckbutton", background="#2e2e2e", foreground="white")
style.configure("TLabel", background="#2e2e2e", foreground="white")
style.configure("TButton", background="#444", foreground="white")

# Headers
header_frame = ttk.Frame(root)
header_frame.pack(fill="x", pady=5)
headers = ["Name", "Hotkey", "Squares", "Clicks", "Delay", "Active"]
for h in headers:
    tk.Label(header_frame, text=h, bg="#2e2e2e", fg="white").pack(side="left", padx=2)

# Actions container
actions_frame = ttk.Frame(root)
actions_frame.pack(fill="both", expand=True, pady=5)

# Load existing actions
actions_data = load_actions()
for act in actions_data:
    add_action_row(act["name"], act["hotkey"], act["squares"], act["clicks"], act["delay"], act["active"])

# Add empty row for new action
add_action_row()

# Bottom buttons
buttons_frame = ttk.Frame(root)
buttons_frame.pack(fill="x", pady=5)
ttk.Button(buttons_frame, text="Save & Register Hotkeys", command=lambda:[save_actions(), register_hotkeys()]).pack(side="left", padx=5)
ttk.Button(buttons_frame, text="Add Action", command=lambda:add_action_row()).pack(side="left", padx=5)

# Register hotkeys initially
register_hotkeys()

root.mainloop()
