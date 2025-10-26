import tkinter as tk
from tkinter import ttk

root = tk.Tk()
root.title("Inventory Swaps")
root.geometry("600x400")
root.configure(bg="#1e1e1e")

# Style
style = ttk.Style(root)
style.theme_use('clam')
style.configure('TLabel', background='#1e1e1e', foreground='white', font=('Arial', 10))
style.configure('TCheckbutton', background='#1e1e1e', foreground='white')
style.configure('TEntry', fieldbackground='#2e2e2e', foreground='white')
style.configure('TButton', foreground='white', background='#2277aa')

# Top toggle
enabled_var = tk.BooleanVar(value=True)
enabled_check = ttk.Checkbutton(root, text="Enabled", variable=enabled_var)
enabled_check.pack(padx=10, pady=10, anchor='w')

# Scrollable frame for swaps
canvas = tk.Canvas(root, bg="#1e1e1e", highlightthickness=0)
scroll_frame = tk.Frame(canvas, bg="#1e1e1e")
scrollbar = ttk.Scrollbar(root, orient="vertical", command=canvas.yview)
canvas.configure(yscrollcommand=scrollbar.set)

scrollbar.pack(side="right", fill="y")
canvas.pack(side="left", fill="both", expand=True)
canvas.create_window((0,0), window=scroll_frame, anchor='nw')

def on_frame_configure(event):
    canvas.configure(scrollregion=canvas.bbox("all"))

scroll_frame.bind("<Configure>", on_frame_configure)

# Example swaps
swaps = [
    ("BGH Cloak", "f1", "3"),
    ("BGH Ring", "f2", "4"),
    ("Sargon Amulet", "f3", "5"),
    ("Anni Amulet", "z", "10"),
    ("Khalys Shoulder", "x", "11")
]

swap_rows = []

def add_swap(name, hotkey, slots):
    row_frame = tk.Frame(scroll_frame, bg="#2e2e2e", pady=5)
    row_frame.pack(fill="x", padx=10, pady=2)

    active_var = tk.BooleanVar(value=True)
    ttk.Checkbutton(row_frame, variable=active_var).pack(side="left", padx=5)

    tk.Entry(row_frame, width=15, bg="#2e2e2e", fg="white", insertbackground="white")
    name_entry = tk.Entry(row_frame, width=15, bg="#2e2e2e", fg="white", insertbackground="white")
    name_entry.insert(0, name)
    name_entry.pack(side="left", padx=5)

    hotkey_entry = tk.Entry(row_frame, width=5, bg="#2e2e2e", fg="white", insertbackground="white")
    hotkey_entry.insert(0, hotkey)
    hotkey_entry.pack(side="left", padx=5)

    record_btn = tk.Button(row_frame, text="Record Key", bg="#2277aa", fg="white")
    record_btn.pack(side="left", padx=5)

    slots_entry = tk.Entry(row_frame, width=5, bg="#2e2e2e", fg="white", insertbackground="white")
    slots_entry.insert(0, slots)
    slots_entry.pack(side="left", padx=5)

    del_btn = tk.Button(row_frame, text="Delete", bg="#aa2222", fg="white", command=lambda: row_frame.destroy())
    del_btn.pack(side="left", padx=5)

    swap_rows.append(row_frame)

for s in swaps:
    add_swap(*s)

# Save button at bottom
save_btn = tk.Button(root, text="Save", bg="#2277aa", fg="white", font=("Arial", 10, "bold"))
save_btn.pack(pady=10)

root.mainloop()
