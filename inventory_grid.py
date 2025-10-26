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

# === Correct grid: round coordinates and calculate centers ===
def correct_grid(rows):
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

    # Build grid: each row, each column
    grid = {}
    for r_idx, row in enumerate(rows):
        grid[r_idx+1] = {}
        for c_idx in range(7):
            tl_x = round(row[c_idx*4][0])
            tl_y = round(row[c_idx*4][1])
            square = [
                (tl_x, tl_y),
                (tl_x+avg_w, tl_y),
                (tl_x, tl_y+avg_h),
                (tl_x+avg_w, tl_y+avg_h)
            ]
            cx = sum(p[0] for p in square)/4
            cy = sum(p[1] for p in square)/4
            grid[r_idx+1][c_idx+1] = {
                "corners": square,
                "center": (cx, cy)
            }
    return grid

# === Create the grid dictionary ===
inventory_grid = correct_grid(all_rows_raw)

# === Example usage ===
# Get center of square in 2nd row, 3rd column
example_center = inventory_grid[2][3]["center"]
print("Center of row 2, col 3:", example_center)

# You can now access any square like:
# inventory_grid[row][col]["center"]
# inventory_grid[row][col]["corners"]
