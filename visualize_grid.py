import tkinter as tk
import math

# === Original coordinates for rows 1,2,4 ===
row1 = [
    (1334,605),(1400,604),(1336,670),(1401,671),
    (1414,605),(1482,604),(1414,674),(1483,674),
    (1493,605),(1561,606),(1495,674),(1562,673),
    (1575,604),(1642,604),(1576,670),(1641,671),
    (1658,606),(1723,606),(1659,669),(1723,672),
    (1737,606),(1801,607),(1737,672),(1804,672),
    (1819,605),(1884,606),(1817,672),(1885,673)
]

row2 = [
    (1333,687),(1400,686),(1335,748),(1399,749),
    (1415,685),(1482,687),(1415,752),(1480,753),
    (1494,685),(1561,686),(1496,750),(1559,751),
    (1576,687),(1642,686),(1576,753),(1642,751),
    (1657,687),(1724,686),(1655,748),(1717,750),
    (1737,687),(1802,688),(1737,749),(1803,748),
    (1821,688),(1880,687),(1820,748),(1884,750)
]

row4 = [
    (1334,848),(1398,847),(1334,914),(1401,915),
    (1414,846),(1478,850),(1415,913),(1480,914),
    (1496,848),(1559,848),(1497,915),(1560,913),
    (1576,848),(1641,849),(1577,913),(1644,915),
    (1657,847),(1722,848),(1656,914),(1724,916),
    (1737,848),(1805,847),(1739,913),(1805,914),
    (1819,848),(1885,847),(1818,913),(1886,912)
]

# === Generate middle row (row3) ===
def generate_middle_row(row_above, row_below):
    return [((a[0]+b[0])/2, (a[1]+b[1])/2) for a,b in zip(row_above,row_below)]

row3 = generate_middle_row(row2,row4)

# === Combine all rows ===
all_rows_raw = [row1, row2, row3, row4]

# === Grid correction: round and align coordinates ===
def correct_grid(rows):
    # Calculate average width and height per square
    avg_widths = []
    avg_heights = []
    for row in rows:
        for i in range(0,len(row),4):
            x_vals = [p[0] for p in row[i:i+4]]
            y_vals = [p[1] for p in row[i:i+4]]
            avg_widths.append(max(x_vals)-min(x_vals))
            avg_heights.append(max(y_vals)-min(y_vals))
    avg_w = round(sum(avg_widths)/len(avg_widths))
    avg_h = round(sum(avg_heights)/len(avg_heights))

    # Reconstruct row by row, column by column
    corrected_rows = []
    for r, row in enumerate(rows):
        corrected_row = []
        for c in range(7):  # 7 squares per row
            # Get top-left corner (average)
            tl_x = round(row[c*4][0])
            tl_y = round(row[c*4][1])
            square = [
                (tl_x, tl_y),
                (tl_x+avg_w, tl_y),
                (tl_x, tl_y+avg_h),
                (tl_x+avg_w, tl_y+avg_h)
            ]
            corrected_row.extend(square)
        corrected_rows.append(corrected_row)
    return corrected_rows, avg_w, avg_h

corrected_rows, avg_w, avg_h = correct_grid(all_rows_raw)

# === Store squares in [row][col] dictionary for easy access ===
grid = {}
for r_idx, row in enumerate(corrected_rows):
    grid[r_idx+1] = {}
    for c_idx in range(7):
        sq_coords = row[c_idx*4:(c_idx+1)*4]
        cx = sum(p[0] for p in sq_coords)/4
        cy = sum(p[1] for p in sq_coords)/4
        grid[r_idx+1][c_idx+1] = {
            "corners": sq_coords,
            "center": (cx,cy)
        }

# === Tkinter overlay ===
root = tk.Tk()
root.attributes('-fullscreen', True)
root.attributes('-alpha', 0.4)
root.attributes('-topmost', True)
root.config(bg='black')
root.overrideredirect(True)

canvas = tk.Canvas(root, bg='black', highlightthickness=0)
canvas.pack(fill="both", expand=True)

# Draw squares and centers
for row_idx in grid:
    for col_idx in grid[row_idx]:
        sq = grid[row_idx][col_idx]["corners"]
        x = [p[0] for p in sq]+[sq[0][0]]
        y = [p[1] for p in sq]+[sq[0][1]]
        canvas.create_line(x, y, fill='cyan', width=1)
        cx, cy = grid[row_idx][col_idx]["center"]
        canvas.create_oval(cx-6, cy-6, cx+6, cy+6, fill='red', outline='red')
        # Optional: show row,col
        canvas.create_text(cx, cy-10, text=f"{row_idx},{col_idx}", fill='yellow', font=('Arial',8))

# Exit on ESC
root.bind('<Escape>', lambda e: root.destroy())
root.mainloop()
