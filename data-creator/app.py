import tkinter as tk
from tkinter import messagebox
import uuid
import os
import struct


class GridEditor:
    def __init__(self, root):
        self.root = root
        self.root.title("Data Creator - Grid Editor")

        # Grid dimensions
        self.grid_size = 100
        self.cell_size = 6  # each cell is 6x6 pixels on screen for easy drawing
        self.canvas_size = self.grid_size * self.cell_size

        # State: 0 = black, 255 = white
        self.grid = [[0 for _ in range(self.grid_size)] for _ in range(self.grid_size)]
        self.history = []
        self.history_index = -1
        self.current_tool = "draw"
        self.is_drawing = False
        self.prev_cell = None

        # Save initial blank state
        self.save_state()

        self.setup_ui()

    def setup_ui(self):
        # Top frame for controls
        control_frame = tk.Frame(self.root)
        control_frame.pack(pady=5)

        # Tool buttons
        self.draw_btn = tk.Button(control_frame, text="Draw", command=self.set_draw_tool)
        self.draw_btn.pack(side=tk.LEFT, padx=2)

        self.erase_btn = tk.Button(control_frame, text="Eraser", command=self.set_erase_tool)
        self.erase_btn.pack(side=tk.LEFT, padx=2)

        # Undo/Redo buttons
        tk.Button(control_frame, text="Undo", command=self.undo).pack(side=tk.LEFT, padx=2)
        tk.Button(control_frame, text="Redo", command=self.redo).pack(side=tk.LEFT, padx=2)

        # Clear button
        tk.Button(control_frame, text="Clear", command=self.clear_grid).pack(side=tk.LEFT, padx=2)

        # Number input
        tk.Label(control_frame, text="Number (0-9):").pack(side=tk.LEFT, padx=(20, 2))
        self.number_var = tk.StringVar(value="0")
        self.number_entry = tk.Entry(control_frame, textvariable=self.number_var, width=5)
        self.number_entry.pack(side=tk.LEFT, padx=2)
        self.number_entry.bind("<Return>", self.on_enter_save)

        # Save button
        tk.Button(control_frame, text="Save", command=self.save_bmp, bg="green", fg="white").pack(
            side=tk.LEFT, padx=(20, 2)
        )

        # Canvas
        self.canvas = tk.Canvas(
            self.root,
            width=self.canvas_size,
            height=self.canvas_size,
            bg="black",
            highlightthickness=1,
            highlightbackground="gray",
        )
        self.canvas.pack(pady=10)

        # Draw initial grid (all black)
        self.draw_grid()

        # Bind mouse events
        self.canvas.bind("<Button-1>", self.on_mouse_down)
        self.canvas.bind("<B1-Motion>", self.on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_mouse_up)

        # Bind Enter and Space globally for quick save
        self.root.bind("<Return>", self.on_enter_save)
        self.root.bind("<space>", self.on_enter_save)

    def set_draw_tool(self):
        self.current_tool = "draw"
        self.draw_btn.config(relief=tk.SUNKEN)
        self.erase_btn.config(relief=tk.RAISED)

    def set_erase_tool(self):
        self.current_tool = "erase"
        self.erase_btn.config(relief=tk.SUNKEN)
        self.draw_btn.config(relief=tk.RAISED)

    def on_enter_save(self, event=None):
        self.save_bmp()

    def save_state(self):
        # Remove any redo states ahead of current position
        self.history = self.history[: self.history_index + 1]
        # Append deep copy of current grid
        self.history.append([row[:] for row in self.grid])
        self.history_index += 1
        # Limit history size to prevent memory issues
        if len(self.history) > 50:
            self.history.pop(0)
            self.history_index -= 1

    def undo(self):
        if self.history_index > 0:
            self.history_index -= 1
            self.grid = [row[:] for row in self.history[self.history_index]]
            self.draw_grid()

    def redo(self):
        if self.history_index < len(self.history) - 1:
            self.history_index += 1
            self.grid = [row[:] for row in self.history[self.history_index]]
            self.draw_grid()

    def clear_grid(self):
        self.save_state()
        self.grid = [[0 for _ in range(self.grid_size)] for _ in range(self.grid_size)]
        self.draw_grid()

    def get_cell(self, event):
        x = event.x // self.cell_size
        y = event.y // self.cell_size
        if 0 <= x < self.grid_size and 0 <= y < self.grid_size:
            return x, y
        return None

    def on_mouse_down(self, event):
        self.is_drawing = True
        self.save_state()
        cell = self.get_cell(event)
        if cell:
            self.prev_cell = cell
            self.paint_cell(cell[0], cell[1])

    def on_mouse_drag(self, event):
        if not self.is_drawing:
            return
        cell = self.get_cell(event)
        if cell:
            if self.prev_cell and self.prev_cell != cell:
                for cx, cy in self.interpolate_cells(self.prev_cell[0], self.prev_cell[1], cell[0], cell[1]):
                    self.paint_cell(cx, cy)
            else:
                self.paint_cell(cell[0], cell[1])
            self.prev_cell = cell

    def on_mouse_up(self, event):
        self.is_drawing = False
        self.prev_cell = None

    def interpolate_cells(self, x0, y0, x1, y1):
        """Yield all grid cells on the line between (x0,y0) and (x1,y1)."""
        cells = []
        dx = abs(x1 - x0)
        dy = abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        while True:
            cells.append((x, y))
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy
        return cells

    def paint_cell(self, x, y):
        if self.current_tool == "draw":
            self.grid[y][x] = 255
        else:
            self.grid[y][x] = 0
        self.draw_cell(x, y)

    def draw_cell(self, x, y):
        color = "white" if self.grid[y][x] == 255 else "black"
        x1 = x * self.cell_size
        y1 = y * self.cell_size
        x2 = x1 + self.cell_size
        y2 = y1 + self.cell_size
        self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="")

    def draw_grid(self):
        self.canvas.delete("all")
        for y in range(self.grid_size):
            for x in range(self.grid_size):
                self.draw_cell(x, y)

    def save_bmp(self):
        number = self.number_var.get().strip()
        if not number.isdigit() or len(number) != 1:
            messagebox.showerror("Error", "Please enter a single digit (0-9)")
            return

        # Create output directory: output/{number}/
        output_dir = os.path.join("output", number)
        os.makedirs(output_dir, exist_ok=True)

        # Generate filename: {guid}+{number}.bmp
        guid = str(uuid.uuid4())
        filename = f"{guid}+{number}.bmp"
        filepath = os.path.join(output_dir, filename)

        # Create BMP file (100x100 pixels, 24-bit, no compression)
        self.create_bmp(filepath)

        # Instantly clear canvas for next drawing
        self.clear_grid()

    def create_bmp(self, filepath):
        width = self.grid_size
        height = self.grid_size
        # Each row must be padded to a multiple of 4 bytes
        row_size = ((24 * width + 31) // 32) * 4
        pixel_data_size = row_size * height
        header_size = 54
        file_size = header_size + pixel_data_size

        with open(filepath, "wb") as f:
            # BMP File Header (14 bytes)
            f.write(b"BM")  # Signature
            f.write(struct.pack("<I", file_size))  # File size
            f.write(struct.pack("<HH", 0, 0))  # Reserved
            f.write(struct.pack("<I", header_size))  # Offset to pixel data

            # DIB Header (BITMAPINFOHEADER - 40 bytes)
            f.write(struct.pack("<I", 40))  # Header size
            f.write(struct.pack("<i", width))  # Width
            f.write(struct.pack("<i", height))  # Height (positive = bottom-up)
            f.write(struct.pack("<H", 1))  # Color planes
            f.write(struct.pack("<H", 24))  # Bits per pixel
            f.write(struct.pack("<I", 0))  # Compression (none)
            f.write(struct.pack("<I", pixel_data_size))  # Image size
            f.write(struct.pack("<i", 2835))  # X pixels per meter
            f.write(struct.pack("<i", 2835))  # Y pixels per meter
            f.write(struct.pack("<I", 0))  # Colors in color table
            f.write(struct.pack("<I", 0))  # Important colors

            # Pixel Data (bottom-up order)
            for y in range(height - 1, -1, -1):
                row = bytearray()
                for x in range(width):
                    val = self.grid[y][x]
                    # BMP uses BGR order; black = (0,0,0), white = (255,255,255)
                    row.extend([val, val, val])  # Blue, Green, Red
                # Pad row to multiple of 4 bytes
                padding = (4 - (len(row) % 4)) % 4
                row.extend([0] * padding)
                f.write(row)


if __name__ == "__main__":
    root = tk.Tk()
    app = GridEditor(root)
    root.mainloop()
