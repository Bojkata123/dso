import customtkinter as ctk
import tkinter as tk
import keyboard
import json
import time
import win32api, win32con
from inventory_grid import inventory_grid  # precomputed centers

# ------------------------
# Globals
# ------------------------
ACTIONS_FILE = "actions.json"
actions = []
registered_hotkeys = []

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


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
# Main App
# ------------------------
class MultiSwapApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Inventory Multi-Swap Pro")
        self.geometry("950x500")

        self.current_record_entry = None  # For hotkey recording

        # Header
        header_frame = ctk.CTkFrame(self, fg_color="#1e1e1e")
        header_frame.pack(fill="x", pady=5)
        headers = ["Name", "Hotkey", "Squares", "Clicks", "Delay", "Active", "Delete"]
        for h in headers:
            ctk.CTkLabel(header_frame, text=h, width=12, anchor="center").pack(side="left", padx=3)

        # Scrollable frame for actions
        container = ctk.CTkFrame(self)
        container.pack(fill="both", expand=True, padx=5, pady=5)

        self.canvas = ctk.CTkCanvas(container, highlightthickness=0, bg="#1e1e1e")
        self.scroll_frame = ctk.CTkFrame(self.canvas, fg_color="#2b2b2b")
        self.scrollbar = ctk.CTkScrollbar(container, orientation="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.canvas.create_window((0, 0), window=self.scroll_frame, anchor="nw")
        self.scroll_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))

        # Load actions
        for act in load_actions():
            self.add_action_row(act["name"], act["hotkey"], act["squares"], act["clicks"], act["delay"], act["active"])
        self.add_action_row()  # Blank row for new action

        # Bottom controls
        controls_frame = ctk.CTkFrame(self, fg_color="#1e1e1e")
        controls_frame.pack(fill="x", pady=5)
        ctk.CTkButton(controls_frame, text="Add Action", command=lambda: self.add_action_row(), fg_color="#44aa44").pack(side="left", padx=5)
        ctk.CTkButton(controls_frame, text="Save & Register Hotkeys", command=lambda: [save_actions(), register_hotkeys()], fg_color="#2277aa").pack(side="left", padx=5)

    # ------------------------
    # Action Rows
    # ------------------------
    def delete_action_row(self, action):
        action["frame"].destroy()
        actions.remove(action)
        save_actions()
        register_hotkeys()

    def add_action_row(self, name="", hotkey="", squares="", clicks=2, delay=0.05, active=True):
        row_frame = ctk.CTkFrame(self.scroll_frame, fg_color="#2c2c2c", corner_radius=8)
        row_frame.pack(fill="x", pady=3, padx=3)

        # Variables
        name_var = tk.StringVar(value=name)
        hotkey_var = tk.StringVar(value=hotkey)
        squares_var = tk.StringVar(value=squares)
        clicks_var = tk.StringVar(value=str(clicks))
        delay_var = tk.StringVar(value=str(delay))
        active_var = tk.BooleanVar(value=active)

        # Entries
        name_entry = ctk.CTkEntry(row_frame, width=120, textvariable=name_var)
        name_entry.pack(side="left", padx=3, pady=3)
        hotkey_entry = ctk.CTkEntry(row_frame, width=60, textvariable=hotkey_var)
        hotkey_entry.pack(side="left", padx=3, pady=3)

        # Record key button
        record_btn = ctk.CTkButton(row_frame, text="Record", width=80,
                                   command=lambda e=hotkey_entry: self.start_recording(e))
        record_btn.pack(side="left", padx=3, pady=3)

        squares_entry = ctk.CTkEntry(row_frame, width=120, textvariable=squares_var)
        squares_entry.pack(side="left", padx=3, pady=3)
        clicks_entry = ctk.CTkEntry(row_frame, width=50, textvariable=clicks_var)
        clicks_entry.pack(side="left", padx=3, pady=3)
        delay_entry = ctk.CTkEntry(row_frame, width=50, textvariable=delay_var)
        delay_entry.pack(side="left", padx=3, pady=3)

        active_cb = ctk.CTkCheckBox(row_frame, variable=active_var)
        active_cb.pack(side="left", padx=5)

        del_btn = ctk.CTkButton(row_frame, text="🗑️", fg_color="#aa2222", width=50,
                                command=lambda: self.delete_action_row(action))
        del_btn.pack(side="right", padx=3)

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
    # Hotkey Recording
    # ------------------------
    def start_recording(self, entry_widget):
        self.current_record_entry = entry_widget
        entry_widget.delete(0, tk.END)
        entry_widget.insert(0, "Press a key...")
        self.bind("<Key>", self.record_key)

    def record_key(self, event):
        if self.current_record_entry:
            key_name = event.keysym.lower()
            self.current_record_entry.delete(0, tk.END)
            self.current_record_entry.insert(0, key_name)
            self.current_record_entry = None
            self.unbind("<Key>")


# ------------------------
# Run App
# ------------------------
if __name__ == "__main__":
    app = MultiSwapApp()
    app.mainloop()
