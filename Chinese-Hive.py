import tkinter as tk
import os

try:
    from PIL import Image, ImageTk
except ImportError:
    Image = None
    ImageTk = None

try:
    from ctypes import windll
    windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

PIECES_INFO = {
    'Queen':    {'color': '#f1c40f', 'label': 'Q'},
    'Ant':      {'color': '#3498db', 'label': 'A'},
    'Spider':   {'color': '#8d6e63', 'label': 'S'},
    'Hopper':   {'color': '#2ecc71', 'label': 'H'},
    'Beetle':   {'color': '#9b59b6', 'label': 'B'},
    'Mosquito': {'color': '#95a5a6', 'label': 'Mo'},
    'Ladybug':  {'color': '#e74c3c', 'label': 'La'},
    'Pillbug':  {'color': '#1abc9c', 'label': 'Pi'}
}

class IntersectionHiveSandbox(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Hive Sandbox: Intersections + Vector Graphics")
        self.geometry("1400x950")
        self.configure(bg="#1e1e2e") 
        
        self.rows = 9
        self.cols = 9
        self.cell_size = 80
        self.scale_factor = 1.0

        self.board = {} 
        self.inventory_rects = {} 
        self.image_cache = {} 
        
        self.dragging_piece = None

        self.setup_ui()

    def setup_ui(self):
        top_bar = tk.Frame(self, bg="#11111b", height=60)
        top_bar.pack(fill=tk.X)
        tk.Label(top_bar, text="INTERSECTION SANDBOX (Vector Bugs Edition)", 
                 font=("Arial", 16, "bold"), bg="#11111b", fg="#cdd6f4").pack(pady=15)

        self.canvas = tk.Canvas(self, bg="#1e1e2e", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        self.canvas.bind("<Configure>", self.on_resize)
        self.canvas.bind("<ButtonPress-1>", self.on_left_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.canvas.bind("<Button-3>", self.on_right_click)

    def on_resize(self, event):
        if not hasattr(self, 'last_w') or self.last_w != event.width or self.last_h != event.height:
            self.last_w = event.width
            self.last_h = event.height
            self.draw_ui()

    def draw_ui(self):
        self.canvas.delete("all")
        
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        if w < 100: w = 1400
        if h < 100: h = 950
        
        board_pixel_h = min(h * 0.85, w * 0.7)
        self.cell_size = int(board_pixel_h / (self.rows - 1))
        self.scale_factor = self.cell_size / 80.0 
        
        self.board_offset_x = int((w - ((self.cols - 1) * self.cell_size)) / 2)
        self.board_offset_y = int((h - ((self.rows - 1) * self.cell_size)) / 2)

        # 1. Draw Checkerboard Squares
        line_color = "#45475a"
        line_width = max(1, int(2 * self.scale_factor))
        half_size = self.cell_size / 2
        
        for r in range(self.rows):
            for c in range(self.cols):
                cx = self.board_offset_x + c * self.cell_size
                cy = self.board_offset_y + r * self.cell_size
                
                x1 = cx - half_size
                y1 = cy - half_size
                x2 = cx + half_size
                y2 = cy + half_size
                
                # Chessboard alternating colors
                if (r + c) % 2 == 0:
                    fill_color = "#313244"  # Lighter dark background
                else:
                    fill_color = "#1e1e2e"  # Darker background (matches canvas)
                
                self.canvas.create_rectangle(x1, y1, x2, y2, 
                                             fill=fill_color, 
                                             outline=line_color, 
                                             width=line_width)

        # 2. Draw Inventory
        left_cx = self.board_offset_x // 2
        right_cx = w - (self.board_offset_x // 2)
        y_start = self.board_offset_y
        spacing = self.cell_size * 0.9
        font_size = max(10, int(16 * self.scale_factor))

        self.canvas.create_text(left_cx, y_start - (self.cell_size * 0.8), text="WHITE ARMY", fill="#cdd6f4", font=("Arial", font_size, "bold"))
        for i, name in enumerate(PIECES_INFO.keys()):
            y = y_start + i * spacing
            rad = 26 * self.scale_factor
            self.inventory_rects[('W', name)] = (left_cx - rad, y - rad, left_cx + rad, y + rad)
            self.draw_piece(left_cx, y, 'W', name, scale=self.scale_factor)

        self.canvas.create_text(right_cx, y_start - (self.cell_size * 0.8), text="BLACK ARMY", fill="#cdd6f4", font=("Arial", font_size, "bold"))
        for i, name in enumerate(PIECES_INFO.keys()):
            y = y_start + i * spacing
            rad = 26 * self.scale_factor
            self.inventory_rects[('B', name)] = (right_cx - rad, y - rad, right_cx + rad, y + rad)
            self.draw_piece(right_cx, y, 'B', name, scale=self.scale_factor)

        # 3. Draw Pieces on Board
        for (r, c), piece_list in self.board.items():
            for i, (color, name) in enumerate(piece_list):
                cx = self.board_offset_x + c * self.cell_size
                cy = self.board_offset_y + r * self.cell_size - (i * 6 * self.scale_factor)
                self.draw_piece(cx, cy, color, name, scale=self.scale_factor)

    def draw_piece(self, cx, cy, color, name, scale=1.0, tag="piece"):
        r = 26 * scale 
        bg_color = "#f3f4f6" if color == 'W' else "#181825"
        outline_color = "#f1c40f" if name == 'Queen' else ("#cdd6f4" if color == 'W' else "#11111b")
        
        self.canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill=bg_color, outline=outline_color, width=max(2, int(3 * scale)), tags=tag)
        
        img_size = int(38 * scale)
        img_key = f"{name}_{color}_{img_size}"
        
        if Image and img_key not in self.image_cache:
            img_path = f"assets/{name.lower()}_{color.lower()}.png"
            if os.path.exists(img_path):
                img = Image.open(img_path).resize((img_size, img_size), Image.Resampling.LANCZOS)
                self.image_cache[img_key] = ImageTk.PhotoImage(img)
            else:
                self.image_cache[img_key] = None 

        if Image and img_key in self.image_cache and self.image_cache[img_key]:
            self.canvas.create_image(cx, cy, image=self.image_cache[img_key], tags=tag)
        else:
            self.draw_vector_insect(cx, cy, name, scale * 0.75, tag)

    def draw_vector_insect(self, cx, cy, name, scale, tag):
        """Mathematically draws insect shapes using Tkinter canvas lines and polygons."""
        lw = max(1, int(2 * scale))
        
        if name == 'Spider':
            for dy in [-15, -5, 5, 15]:
                self.canvas.create_line(cx, cy, cx-25*scale, cy+dy*scale, width=lw, fill="#8d6e63", tags=tag)
                self.canvas.create_line(cx, cy, cx+25*scale, cy+dy*scale, width=lw, fill="#8d6e63", tags=tag)
            self.canvas.create_oval(cx-10*scale, cy-15*scale, cx+10*scale, cy+15*scale, fill="#4e342e", tags=tag)
            self.canvas.create_oval(cx-6*scale, cy-20*scale, cx+6*scale, cy-10*scale, fill="#3e2723", tags=tag)

        elif name == 'Ant':
            for dy in [-10, 0, 10]:
                self.canvas.create_line(cx, cy, cx-22*scale, cy+dy*scale, width=lw, fill="#2980b9", tags=tag)
                self.canvas.create_line(cx, cy, cx+22*scale, cy+dy*scale, width=lw, fill="#2980b9", tags=tag)
            self.canvas.create_line(cx, cy-15*scale, cx-10*scale, cy-25*scale, width=lw, fill="#2980b9", tags=tag)
            self.canvas.create_line(cx, cy-15*scale, cx+10*scale, cy-25*scale, width=lw, fill="#2980b9", tags=tag)
            self.canvas.create_oval(cx-6*scale, cy-20*scale, cx+6*scale, cy-10*scale, fill="#3498db", tags=tag)
            self.canvas.create_oval(cx-7*scale, cy-12*scale, cx+7*scale, cy+4*scale, fill="#2980b9", tags=tag)
            self.canvas.create_oval(cx-9*scale, cy+2*scale, cx+9*scale, cy+20*scale, fill="#2c3e50", tags=tag)

        elif name == 'Queen':
            self.canvas.create_oval(cx-20*scale, cy-15*scale, cx-5*scale, cy+5*scale, fill="#a9cce3", outline="", tags=tag)
            self.canvas.create_oval(cx+5*scale, cy-15*scale, cx+20*scale, cy+5*scale, fill="#a9cce3", outline="", tags=tag)
            self.canvas.create_oval(cx-12*scale, cy-18*scale, cx+12*scale, cy+18*scale, fill="#f1c40f", tags=tag)
            for dy in [-8, 0, 8]:
                self.canvas.create_line(cx-11*scale, cy+dy*scale, cx+11*scale, cy+dy*scale, width=max(2, int(4*scale)), fill="#111", tags=tag)

        elif name == 'Beetle':
            for dy in [-10, 0, 10]:
                self.canvas.create_line(cx, cy, cx-22*scale, cy+dy*scale, width=lw, fill="#8e44ad", tags=tag)
                self.canvas.create_line(cx, cy, cx+22*scale, cy+dy*scale, width=lw, fill="#8e44ad", tags=tag)
            self.canvas.create_oval(cx-14*scale, cy-10*scale, cx+14*scale, cy+22*scale, fill="#9b59b6", tags=tag)
            self.canvas.create_line(cx, cy-10*scale, cx, cy+22*scale, fill="#111", width=lw, tags=tag)
            self.canvas.create_oval(cx-8*scale, cy-18*scale, cx+8*scale, cy-6*scale, fill="#8e44ad", tags=tag)
            self.canvas.create_arc(cx-15*scale, cy-25*scale, cx, cy-10*scale, start=0, extent=180, style=tk.ARC, outline="#111", width=lw, tags=tag)
            self.canvas.create_arc(cx, cy-25*scale, cx+15*scale, cy-10*scale, start=0, extent=180, style=tk.ARC, outline="#111", width=lw, tags=tag)

        elif name == 'Hopper':
            self.canvas.create_line(cx-5*scale, cy+5*scale, cx-25*scale, cy-15*scale, width=lw, fill="#27ae60", tags=tag)
            self.canvas.create_line(cx-25*scale, cy-15*scale, cx-20*scale, cy+20*scale, width=lw, fill="#27ae60", tags=tag)
            self.canvas.create_line(cx+5*scale, cy+5*scale, cx+25*scale, cy-15*scale, width=lw, fill="#27ae60", tags=tag)
            self.canvas.create_line(cx+25*scale, cy-15*scale, cx+20*scale, cy+20*scale, width=lw, fill="#27ae60", tags=tag)
            self.canvas.create_oval(cx-8*scale, cy-15*scale, cx+8*scale, cy+18*scale, fill="#2ecc71", tags=tag)
            self.canvas.create_oval(cx-6*scale, cy-20*scale, cx+6*scale, cy-10*scale, fill="#27ae60", tags=tag)

        elif name == 'Ladybug':
            for dy in [-5, 5]:
                self.canvas.create_line(cx, cy, cx-20*scale, cy+dy*scale, width=lw, fill="#111", tags=tag)
                self.canvas.create_line(cx, cy, cx+20*scale, cy+dy*scale, width=lw, fill="#111", tags=tag)
            self.canvas.create_oval(cx-15*scale, cy-15*scale, cx+15*scale, cy+18*scale, fill="#e74c3c", tags=tag)
            self.canvas.create_line(cx, cy-15*scale, cx, cy+18*scale, fill="#111", width=lw, tags=tag)
            self.canvas.create_oval(cx-8*scale, cy-5*scale, cx-4*scale, cy-1*scale, fill="#111", tags=tag)
            self.canvas.create_oval(cx+4*scale, cy+5*scale, cx+8*scale, cy+9*scale, fill="#111", tags=tag)
            self.canvas.create_oval(cx-10*scale, cy+8*scale, cx-6*scale, cy+12*scale, fill="#111", tags=tag)
            self.canvas.create_oval(cx+5*scale, cy-8*scale, cx+9*scale, cy-4*scale, fill="#111", tags=tag)
            self.canvas.create_oval(cx-6*scale, cy-22*scale, cx+6*scale, cy-12*scale, fill="#111", tags=tag)

        elif name == 'Mosquito':
            self.canvas.create_oval(cx-25*scale, cy-10*scale, cx, cy+10*scale, fill="#d0d3d4", outline="#7f8c8d", tags=tag)
            self.canvas.create_oval(cx, cy-10*scale, cx+25*scale, cy+10*scale, fill="#d0d3d4", outline="#7f8c8d", tags=tag)
            self.canvas.create_oval(cx-4*scale, cy-10*scale, cx+4*scale, cy+15*scale, fill="#95a5a6", tags=tag)
            self.canvas.create_line(cx, cy-10*scale, cx, cy-28*scale, width=lw, fill="#7f8c8d", tags=tag)

        elif name == 'Pillbug':
            for dy in [-12, -4, 4, 12]:
                self.canvas.create_line(cx, cy, cx-22*scale, cy+dy*scale, width=lw, fill="#16a085", tags=tag)
                self.canvas.create_line(cx, cy, cx+22*scale, cy+dy*scale, width=lw, fill="#16a085", tags=tag)
            self.canvas.create_oval(cx-16*scale, cy-18*scale, cx+16*scale, cy+18*scale, fill="#1abc9c", tags=tag)
            for dy in [-10, -3, 4, 11]:
                self.canvas.create_line(cx-14*scale, cy+dy*scale, cx+14*scale, cy+dy*scale, width=lw, fill="#16a085", tags=tag)

    # ================== Drag & Drop ==================

    def get_grid_pos(self, x, y):
        c = round((x - self.board_offset_x) / self.cell_size)
        r = round((y - self.board_offset_y) / self.cell_size)
        
        if 0 <= c < self.cols and 0 <= r < self.rows:
            cx = self.board_offset_x + c * self.cell_size
            cy = self.board_offset_y + r * self.cell_size
            
            # Updated to snap strictly within the square bounds
            if abs(x - cx) <= self.cell_size / 2 and abs(y - cy) <= self.cell_size / 2:
                return r, c
        return None, None

    def on_left_press(self, event):
        x, y = event.x, event.y
        r, c = self.get_grid_pos(x, y)
        if r is not None and (r, c) in self.board and len(self.board[(r, c)]) > 0:
            piece = self.board[(r, c)].pop()
            if len(self.board[(r, c)]) == 0:
                del self.board[(r, c)]
            
            self.dragging_piece = {'color': piece[0], 'name': piece[1]}
            self.draw_ui()
            self.draw_piece(x, y, piece[0], piece[1], scale=1.2 * self.scale_factor, tag="dragging")
            return

        for (color, name), (x1, y1, x2, y2) in self.inventory_rects.items():
            if x1 <= x <= x2 and y1 <= y <= y2:
                self.dragging_piece = {'color': color, 'name': name}
                self.draw_piece(x, y, color, name, scale=1.2 * self.scale_factor, tag="dragging")
                return

    def on_drag(self, event):
        if self.dragging_piece:
            self.canvas.delete("dragging")
            self.draw_piece(event.x, event.y, self.dragging_piece['color'], self.dragging_piece['name'], 
                            scale=1.2 * self.scale_factor, tag="dragging")

    def on_release(self, event):
        if self.dragging_piece:
            self.canvas.delete("dragging")
            x, y = event.x, event.y
            
            r, c = self.get_grid_pos(x, y)
            if r is not None:
                if (r, c) not in self.board:
                    self.board[(r, c)] = []
                self.board[(r, c)].append((self.dragging_piece['color'], self.dragging_piece['name']))
            
            self.dragging_piece = None
            self.draw_ui()

    def on_right_click(self, event):
        x, y = event.x, event.y
        r, c = self.get_grid_pos(x, y)
        if r is not None and (r, c) in self.board and len(self.board[(r, c)]) > 0:
            self.board[(r, c)].pop()
            if len(self.board[(r, c)]) == 0:
                del self.board[(r, c)]
            self.draw_ui()

if __name__ == "__main__":
    app = IntersectionHiveSandbox()
    app.mainloop()