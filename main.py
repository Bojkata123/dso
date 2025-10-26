# main.py

import tkinter as tk

class MyApp:
    def __init__(self, root):
        self.root = root
        self.root.title("My Python App")  # Window title
        self.root.geometry("600x400")     # Width x Height
        self.root.resizable(False, False) # Disable resizing (optional)

        # Background color
        self.root.config(bg="#f0f0f0")

        # Add a simple label so the window isn’t empty
        title = tk.Label(
            root, 
            text="Welcome to My App!", 
            font=("Segoe UI", 18, "bold"), 
            bg="#f0f0f0"
        )
        title.pack(pady=20)

def main():
    root = tk.Tk()
    app = MyApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
