import pyautogui
import keyboard
import time
import os

def get_next_filename(base_name="saved_coordinates", extension=".txt"):
    count = 1
    # Find the next available file number
    while os.path.exists(f"{base_name}{count}{extension}"):
        count += 1
    return f"{base_name}{count}{extension}"

def main():
    print("📍 Coordinate Tracker Started")
    print("Move your mouse — press 'G' to save coordinates. Press 'ESC' to quit.\n")

    filename = get_next_filename()
    save_count = 1
    print(f"📝 Saving to: {filename}")

    while True:
        # Get current mouse position
        x, y = pyautogui.position()
        print(f"\rCurrent Position: X={x} Y={y}", end="", flush=True)

        # When "G" is pressed, save coordinates
        if keyboard.is_pressed("g"):
            with open(filename, "a") as f:
                f.write(f"{save_count}: {x},{y}\n")
            print(f"\n✅ Saved coordinate #{save_count}: ({x}, {y})")
            save_count += 1
            time.sleep(0.3)  # prevent multiple saves per press

        # Exit if "ESC" pressed
        if keyboard.is_pressed("esc"):
            print(f"\n👋 Exiting program. Coordinates saved in '{filename}'")
            break

        time.sleep(0.05)

if __name__ == "__main__":
    main()
