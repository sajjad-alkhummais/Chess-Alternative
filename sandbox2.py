import tkinter as tk
import math

# إعدادات القطع وقيمها للذكاء الاصطناعي
PIECES_INFO = {
    'King':     {'color': '#f1c40f', 'label': 'Q', 'value': 10000}, 
    'Mosquito': {'color': '#95a5a6', 'label': 'Mo', 'value': 60},
    'Pillbug':  {'color': '#1abc9c', 'label': 'Pi', 'value': 50},
    'Beetle':   {'color': '#9b59b6', 'label': 'B',  'value': 50},
    'Spider':   {'color': '#8d6e63', 'label': 'S',  'value': 40},
    'Hopper':   {'color': '#2ecc71', 'label': 'H',  'value': 40},
    'Ant':      {'color': '#3498db', 'label': 'A',  'value': 30}
}

ORTHOGONAL = [(-1, 0), (1, 0), (0, -1), (0, 1)]
DIAGONAL = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
KNIGHT = [(-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1)]

class HiveChessApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Hive-Chess: Evolution (Ultimate Edition)")
        self.geometry("1100x800")
        self.resizable(False, False)
        self.configure(bg="#1e1e2e")
        
        self.current_screen = None
        self.show_main_menu()

    def show_main_menu(self):
        if self.current_screen:
            self.current_screen.destroy()
            
        self.current_screen = tk.Frame(self, bg="#1e1e2e")
        self.current_screen.pack(expand=True, fill=tk.BOTH)
        
        tk.Label(self.current_screen, text="Hive-Chess", font=("Arial", 40, "bold"), bg="#1e1e2e", fg="#cdd6f4").pack(pady=(30, 10))
        
        self.mode_var = tk.StringVar(value="game")
        self.preset_var = tk.IntVar(value=3)
        self.ai_var = tk.BooleanVar(value=True)

        mode_frame = tk.LabelFrame(self.current_screen, text=" 1. Select Mode ", bg="#1e1e2e", fg="#a6adc8", font=("Arial", 12), padx=20, pady=5)
        mode_frame.pack(pady=5)
        tk.Radiobutton(mode_frame, text="Normal Game", variable=self.mode_var, value="game", bg="#1e1e2e", fg="#a6e3a1", selectcolor="#313244", font=("Arial", 11)).pack(anchor="w")
        tk.Radiobutton(mode_frame, text="Sandbox (Free play)", variable=self.mode_var, value="sandbox", bg="#1e1e2e", fg="#f9e2af", selectcolor="#313244", font=("Arial", 11)).pack(anchor="w")

        opp_frame = tk.LabelFrame(self.current_screen, text=" 2. Opponent (Normal Game Only) ", bg="#1e1e2e", fg="#a6adc8", font=("Arial", 12), padx=20, pady=5)
        opp_frame.pack(pady=5)
        tk.Radiobutton(opp_frame, text="Human vs AI", variable=self.ai_var, value=True, bg="#1e1e2e", fg="#f38ba8", selectcolor="#313244", font=("Arial", 11)).pack(anchor="w")
        tk.Radiobutton(opp_frame, text="Human vs Human", variable=self.ai_var, value=False, bg="#1e1e2e", fg="#cdd6f4", selectcolor="#313244", font=("Arial", 11)).pack(anchor="w")

        preset_frame = tk.LabelFrame(self.current_screen, text=" 3. Select Rules Preset ", bg="#1e1e2e", fg="#a6adc8", font=("Arial", 12), padx=20, pady=5)
        preset_frame.pack(pady=5)
        tk.Radiobutton(preset_frame, text="Preset 1: Pillbug Protects. Ants teleport. Mosquito replaces Pillbug.", variable=self.preset_var, value=1, bg="#1e1e2e", fg="#cdd6f4", selectcolor="#313244", font=("Arial", 11)).pack(anchor="w")
        tk.Radiobutton(preset_frame, text="Preset 2: Pillbug Portal ONLY. Ants move 1 step. King teleports ONCE.", variable=self.preset_var, value=2, bg="#1e1e2e", fg="#cdd6f4", selectcolor="#313244", font=("Arial", 11)).pack(anchor="w")
        tk.Radiobutton(preset_frame, text="Preset 3: Preset 2 Rules + Hopper slides 1-3 straight diagonally.", variable=self.preset_var, value=3, bg="#1e1e2e", fg="#f9e2af", selectcolor="#313244", font=("Arial", 11, "bold")).pack(anchor="w")

        tk.Button(self.current_screen, text="LAUNCH GAME", font=("Arial", 16, "bold"), bg="#89b4fa", fg="#11111b", width=20, command=self.launch_game).pack(pady=20)

    def launch_game(self):
        mode = self.mode_var.get()
        preset = self.preset_var.get()
        vs_ai = self.ai_var.get() if mode == 'game' else False
        
        if self.current_screen:
            self.current_screen.destroy()
        self.current_screen = GameSession(self, mode, preset, vs_ai)
        self.current_screen.pack(expand=True, fill=tk.BOTH)

class GameSession(tk.Frame):
    def __init__(self, parent, mode, preset, vs_ai):
        super().__init__(parent, bg="#1e1e2e")
        self.parent = parent
        self.mode = mode
        self.preset = preset
        self.vs_ai = vs_ai
        
        self.cell_size = 70
        self.board_offset_x = 270
        self.board_offset_y = 100

        self.board = {}
        self.selected_pos = None
        self.valid_moves = set()
        
        self.inventory_rects = {}
        self.dragging_piece = None

        self.turn = 'W'
        self.history = []
        self.history_idx = -1
        self.game_over = False
        
        self.last_move = None 
        self.teleported_kings = {'W': False, 'B': False}

        self.setup_ui()
        self.setup_starting_position()
        
        if self.mode == 'game':
            self.save_state()

        self.draw_ui()

    def setup_ui(self):
        top_bar = tk.Frame(self, bg="#313244", height=60)
        top_bar.pack(fill=tk.X)
        
        tk.Button(top_bar, text="⬅ Main Menu", font=("Arial", 12, "bold"), bg="#f38ba8", fg="#111", command=self.parent.show_main_menu).pack(side=tk.LEFT, padx=20, pady=10)
        
        if self.mode == 'game':
            opp_text = "vs AI" if self.vs_ai else "vs Player"
            self.turn_label = tk.Label(top_bar, text=f"Turn: WHITE ({opp_text})", font=("Arial", 16, "bold"), bg="#313244", fg="#cdd6f4")
            self.turn_label.pack(side=tk.LEFT, padx=50, pady=10)
            
            tk.Button(top_bar, text="⏪ Undo", font=("Arial", 12, "bold"), bg="#a6adc8", fg="#111", command=self.undo).pack(side=tk.RIGHT, padx=10, pady=10)
        else:
            tk.Label(top_bar, text="SANDBOX MODE (Free Play)", font=("Arial", 16, "bold"), bg="#313244", fg="#f9e2af").pack(side=tk.LEFT, padx=50, pady=10)

        self.canvas = tk.Canvas(self, width=1100, height=740, bg="#1e1e2e", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        self.canvas.bind("<ButtonPress-1>", self.on_left_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.canvas.bind("<Button-3>", self.on_right_click)

    def setup_starting_position(self):
        # Preset 1 only removes Pillbug. Preset 2 and 3 have the Pillbug on board.
        if self.preset == 1:
            back_row = ['Beetle', 'Spider', 'Hopper', 'Mosquito', 'King', 'Hopper', 'Spider', 'Beetle']
            front_row = {2: 'Ant', 3: 'Ant', 4: 'Ant'}
        else:
            back_row = ['Beetle', 'Spider', 'Hopper', 'Pillbug', 'King', 'Hopper', 'Spider', 'Beetle']
            front_row = {2: 'Ant', 3: 'Ant', 4: 'Ant', 5: 'Mosquito'}
            
        for c, piece in enumerate(back_row):
            self.board[(0, c)] = ('B', piece)
            self.board[(7, c)] = ('W', piece)
        for c, piece in front_row.items():
            self.board[(1, c)] = ('B', piece)
            self.board[(6, c)] = ('W', piece)

    # ================== History Management ==================

    def save_state(self):
        self.history = self.history[:self.history_idx + 1]
        self.history.append({
            'board': self.board.copy(), 
            'turn': self.turn,
            'last_move': self.last_move,
            'teleported_kings': self.teleported_kings.copy()
        })
        self.history_idx += 1
        self.update_turn_label()

    def undo(self):
        if self.game_over: self.game_over = False
        steps = 2 if (self.vs_ai and self.turn == 'W' and self.history_idx > 1) else 1
        
        if self.history_idx >= steps:
            self.history_idx -= steps
            state = self.history[self.history_idx]
            self.board = state['board'].copy()
            self.turn = state['turn']
            self.last_move = state['last_move']
            self.teleported_kings = state['teleported_kings'].copy()
            
            self.selected_pos = None
            self.valid_moves = set()
            self.update_turn_label()
            self.draw_ui()

    def update_turn_label(self):
        if self.mode == 'game':
            t_text = "WHITE" if self.turn == 'W' else "BLACK"
            self.turn_label.config(text=f"Turn: {t_text}", fg="#cdd6f4" if self.turn == 'W' else "#89b4fa")

    # ================== Static Rules Engine ==================
    @staticmethod
    def is_buffed(board, r, c, color):
        for dr, dc in ORTHOGONAL:
            nr, nc = r + dr, c + dc
            neighbor = board.get((nr, nc))
            if neighbor and neighbor[0] == color:
                return True
        return False

    @staticmethod
    def is_protected_by_pillbug(board, preset, r, c, color):
        if preset in [2, 3]: return False # لا حماية للـ Pillbug في Preset 2 أو 3
        
        piece = board.get((r, c))
        if piece and piece[1] == 'Pillbug': return False 
        
        for dr, dc in ORTHOGONAL:
            nr, nc = r + dr, c + dc
            neighbor = board.get((nr, nc))
            if neighbor == (color, 'Pillbug'):
                return True
        return False

    @staticmethod
    def calculate_moves(board, preset, r, c, color, p_type, buffed, teleported_kings, is_mosquito=False):
        moves = set()
        
        def add_if_valid(nr, nc, can_capture=True):
            if 0 <= nr < 8 and 0 <= nc < 8:
                target = board.get((nr, nc))
                if not target:
                    moves.add((nr, nc))
                    return True 
                elif can_capture and target[0] != color:
                    if not GameSession.is_protected_by_pillbug(board, preset, nr, nc, target[0]):
                        moves.add((nr, nc))
                    return False 
                else:
                    return False 
            return False

        # --- حركة البوابة (Portal) - صالحة للنظامين 2 و 3 ---
        if preset in [2, 3] and p_type != 'Pillbug':
            can_use_portal = not (p_type == 'King' and teleported_kings.get(color, False))
            
            if can_use_portal:
                adj_buffed_pillbug = False
                for dr, dc in ORTHOGONAL:
                    nr, nc = r + dr, c + dc
                    nbr = board.get((nr, nc))
                    if nbr and nbr[0] == color and nbr[1] == 'Pillbug' and GameSession.is_buffed(board, nr, nc, color):
                        adj_buffed_pillbug = True
                        break
                
                if adj_buffed_pillbug:
                    for row in range(8):
                        for col in range(8):
                            if (row, col) not in board:
                                for dr, dc in ORTHOGONAL:
                                    fnr, fnc = row + dr, col + dc
                                    fnbr = board.get((fnr, fnc))
                                    if fnbr and fnbr[0] == color:
                                        moves.add((row, col))
                                        break

        # --- الحركات الأساسية ---
        if p_type == 'King':
            dirs = ORTHOGONAL + DIAGONAL if buffed else ORTHOGONAL
            for dr, dc in dirs:
                add_if_valid(r + dr, c + dc)

        elif p_type == 'Pillbug':
            if preset in [2, 3] and not buffed:
                for dr, dc in ORTHOGONAL:
                    add_if_valid(r + dr, c + dc)
            elif preset == 1:
                for dr, dc in ORTHOGONAL:
                    add_if_valid(r + dr, c + dc)

        elif p_type == 'Beetle':
            max_steps = 3 if buffed else 2
            for dr, dc in ORTHOGONAL:
                for step in range(1, max_steps + 1):
                    if not add_if_valid(r + dr * step, c + dc * step):
                        break

        elif p_type == 'Spider':
            for dr, dc in KNIGHT:
                add_if_valid(r + dr, c + dc)

            if buffed:
                for dr, dc in DIAGONAL:
                    add_if_valid(r + dr, c + dc)

        elif p_type == 'Hopper':
            if preset == 3:
                # الانزلاق المائل في خط مستقيم - Preset 3
                max_steps = 3 if buffed else 2
                for dr, dc in DIAGONAL:
                    for step in range(1, max_steps + 1):
                        if not add_if_valid(r + dr * step, c + dc * step):
                            break
            else:
                # حركة القفز المتعرج - Preset 1 & 2
                allowed_steps = [2, 3] if buffed else [2]
                max_steps = max(allowed_steps)
                queue = [(r, c, 0, {(r, c)})] 
                
                while queue:
                    curr_r, curr_c, dist, path = queue.pop(0)
                    if dist > 0:
                        target = board.get((curr_r, curr_c))
                        if target:
                            if dist in allowed_steps and target[0] != color:
                                if not GameSession.is_protected_by_pillbug(board, preset, curr_r, curr_c, target[0]):
                                    moves.add((curr_r, curr_c))
                            continue 
                        else:
                            if dist in allowed_steps:
                                moves.add((curr_r, curr_c))
                    
                    if dist < max_steps:
                        for dr, dc in DIAGONAL:
                            nr, nc = curr_r + dr, curr_c + dc
                            if 0 <= nr < 8 and 0 <= nc < 8 and (nr, nc) not in path:
                                new_path = path.copy()
                                new_path.add((nr, nc))
                                queue.append((nr, nc, dist + 1, new_path))

        elif p_type == 'Ant':
            if preset == 1:
                # Teleport in Preset 1
                for row in range(8):
                    for col in range(8):
                        friend = board.get((row, col))
                        if friend and friend[0] == color and (row, col) != (r, c):
                            for dr, dc in ORTHOGONAL:
                                nr, nc = row + dr, col + dc
                                if 0 <= nr < 8 and 0 <= nc < 8 and (nr, nc) not in board:
                                    moves.add((nr, nc))
            elif preset in [2, 3]:
                # خطوة واحدة متعامدة - Preset 2 & 3
                for dr, dc in ORTHOGONAL:
                    add_if_valid(r + dr, c + dc)

        elif p_type == 'Mosquito' and not is_mosquito:
            for dr, dc in ORTHOGONAL:
                nr, nc = r + dr, c + dc
                neighbor = board.get((nr, nc))
                if neighbor:
                    n_type = neighbor[1]
                    if n_type != 'Mosquito': 
                        m_buffed = GameSession.is_buffed(board, r, c, color)
                        moves.update(GameSession.calculate_moves(board, preset, r, c, color, n_type, m_buffed, teleported_kings, True))

        return moves

    def get_valid_moves(self, r, c):
        piece = self.board.get((r, c))
        if not piece: return set()
        color, p_type = piece
        buffed = self.is_buffed(self.board, r, c, color)
        return self.calculate_moves(self.board, self.preset, r, c, color, p_type, buffed, self.teleported_kings)

    # ================== AI Engine (Minimax) ==================

    def get_all_moves(self, board, color, t_kings):
        moves = []
        for (r, c), piece in board.items():
            if piece[0] == color:
                buffed = self.is_buffed(board, r, c, color)
                valid_dests = self.calculate_moves(board, self.preset, r, c, color, piece[1], buffed, t_kings)
                for dest in valid_dests:
                    moves.append(((r, c), dest))
        return moves

    def evaluate_board(self, board):
        score = 0
        w_king_alive = False
        b_king_alive = False
        
        for pos, (color, name) in board.items():
            if name == 'King':
                if color == 'W': w_king_alive = True
                if color == 'B': b_king_alive = True
                
        if not w_king_alive: return 999999  
        if not b_king_alive: return -999999 
        
        for (r, c), (color, name) in board.items():
            val = PIECES_INFO.get(name, {}).get('value', 10)
            if self.is_buffed(board, r, c, color): val += 15 
            if color == 'B': score += val
            else: score -= val
                
        return score

    def minimax(self, board, depth, alpha, beta, maximizing_player, t_kings):
        eval_score = self.evaluate_board(board)
        if depth == 0 or abs(eval_score) > 900000:
            return eval_score, None
            
        if maximizing_player:
            max_eval = -math.inf
            best_move = None
            moves = self.get_all_moves(board, 'B', t_kings)
            if not moves: return eval_score, None
            
            for move in moves:
                start, end = move
                new_board = board.copy()
                piece = new_board.pop(start)
                new_board[end] = piece
                
                new_t_kings = t_kings.copy()
                if piece[1] == 'King' and self.preset in [2, 3]:
                    if abs(start[0] - end[0]) > 1 or abs(start[1] - end[1]) > 1:
                         new_t_kings['B'] = True

                eval_val = self.minimax(new_board, depth - 1, alpha, beta, False, new_t_kings)[0]
                if eval_val > max_eval:
                    max_eval = eval_val
                    best_move = move
                alpha = max(alpha, eval_val)
                if beta <= alpha: break
            return max_eval, best_move
        else:
            min_eval = math.inf
            best_move = None
            moves = self.get_all_moves(board, 'W', t_kings)
            if not moves: return eval_score, None
            
            for move in moves:
                start, end = move
                new_board = board.copy()
                piece = new_board.pop(start)
                new_board[end] = piece
                
                new_t_kings = t_kings.copy()
                if piece[1] == 'King' and self.preset in [2, 3]:
                    if abs(start[0] - end[0]) > 1 or abs(start[1] - end[1]) > 1:
                         new_t_kings['W'] = True

                eval_val = self.minimax(new_board, depth - 1, alpha, beta, True, new_t_kings)[0]
                if eval_val < min_eval:
                    min_eval = eval_val
                    best_move = move
                beta = min(beta, eval_val)
                if beta <= alpha: break
            return min_eval, best_move

    def check_if_teleport(self, start, end, color):
        buffed = self.is_buffed(self.board, start[0], start[1], color)
        dirs = ORTHOGONAL + DIAGONAL if buffed else ORTHOGONAL
        for dr, dc in dirs:
            if start[0] + dr == end[0] and start[1] + dc == end[1]:
                return False
        return True 

    def make_ai_move(self):
        if self.game_over: return
        self.turn_label.config(text="Turn: BLACK (AI is thinking...)", fg="#f9e2af")
        self.update_idletasks() 
        
        score, best_move = self.minimax(self.board, depth=2, alpha=-math.inf, beta=math.inf, maximizing_player=True, t_kings=self.teleported_kings)
        
        if best_move:
            start, end = best_move
            piece = self.board[start]
            
            if piece[1] == 'King' and self.preset in [2, 3]:
                if self.check_if_teleport(start, end, 'B'):
                    self.teleported_kings['B'] = True

            captured_piece = self.board.get(end)
            self.board[end] = self.board.pop(start)
            self.last_move = {'start': start, 'end': end}
            
            if captured_piece and captured_piece[1] == 'King':
                self.game_over = True
                self.draw_ui()
                self.turn_label.config(text="AI (BLACK) WINS!", fg="#f38ba8")
                return
                
            self.turn = 'W'
            self.save_state()
            self.draw_ui()
        else:
            self.turn_label.config(text="AI has no moves!", fg="#f38ba8")

    # ================== Drawing & UI ==================

    def draw_ui(self):
        self.canvas.delete("all")
        
        for r in range(8):
            for c in range(8):
                x1 = self.board_offset_x + c * self.cell_size
                y1 = self.board_offset_y + r * self.cell_size
                x2 = x1 + self.cell_size
                y2 = y1 + self.cell_size
                
                base_color = "#5b6c8a" if (r + c) % 2 == 0 else "#3b4b61"
                fill_color = "#8897aa" if self.selected_pos == (r, c) else base_color
                
                outline_color = "#2c394b"
                outline_w = 1
                if self.last_move and ((r, c) == self.last_move['start'] or (r, c) == self.last_move['end']):
                    outline_color = "#f38ba8"
                    outline_w = 3
                
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=fill_color, outline=outline_color, width=outline_w)

        if self.mode == 'sandbox':
            y_start = 120
            spacing = 75
            self.canvas.create_text(130, y_start - 30, text="WHITE", fill="#cdd6f4", font=("Arial", 14, "bold"))
            for i, name in enumerate(PIECES_INFO.keys()):
                if self.preset == 1 and name == 'Pillbug': continue
                y = y_start + i * spacing
                self.inventory_rects[('W', name)] = (70, y-30, 190, y+30)
                self.draw_piece(130, y, 'W', name, scale=1.0)

            self.canvas.create_text(970, y_start - 30, text="BLACK", fill="#cdd6f4", font=("Arial", 14, "bold"))
            for i, name in enumerate(PIECES_INFO.keys()):
                if self.preset == 1 and name == 'Pillbug': continue
                y = y_start + i * spacing
                self.inventory_rects[('B', name)] = (910, y-30, 1030, y+30)
                self.draw_piece(970, y, 'B', name, scale=1.0)

        for (r, c), (color, name) in self.board.items():
            cx = self.board_offset_x + c * self.cell_size + self.cell_size // 2
            cy = self.board_offset_y + r * self.cell_size + self.cell_size // 2
            
            is_buf = self.is_buffed(self.board, r, c, color)
            is_protected = self.is_protected_by_pillbug(self.board, self.preset, r, c, color)
            self.draw_piece(cx, cy, color, name, is_buffed=is_buf, is_protected=is_protected)

        for r, c in self.valid_moves:
            x1 = self.board_offset_x + c * self.cell_size
            y1 = self.board_offset_y + r * self.cell_size
            x2 = x1 + self.cell_size
            y2 = y1 + self.cell_size
            
            if (r, c) in self.board:
                self.canvas.create_oval(x1+4, y1+4, x2-4, y2-4, outline="#f38ba8", width=4, dash=(6, 4))
            else:
                self.canvas.create_oval(x1+25, y1+25, x2-25, y2-25, fill="#a6e3a1", outline="")

    def draw_piece(self, cx, cy, color, name, scale=1.0, is_buffed=False, is_protected=False, tag="piece"):
        r = 28 * scale
        bg_color = "#f3f4f6" if color == 'W' else "#181825"
        text_color = "#11111b" if color == 'W' else "#cdd6f4"
        
        outline_color = "#f9e2af" if is_buffed else ("#cdd6f4" if color == 'W' else "#11111b")
        outline_width = 4 if is_buffed else 2
        
        self.canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill=bg_color, outline=outline_color, width=outline_width, tags=tag)
        
        p_color = PIECES_INFO[name]['color']
        self.canvas.create_oval(cx - 15*scale, cy - 20*scale, cx + 15*scale, cy + 10*scale, fill=p_color, outline="", tags=tag)
        
        label = PIECES_INFO[name]['label']
        self.canvas.create_text(cx, cy - 5*scale, text=label, font=("Arial", int(16*scale), "bold"), fill="#111", tags=tag)
        self.canvas.create_text(cx, cy + 18*scale, text=name[:2], font=("Arial", int(8*scale), "bold"), fill=text_color, tags=tag)
        
        if is_protected:
            self.canvas.create_oval(cx - 33*scale, cy - 33*scale, cx + 33*scale, cy + 33*scale, outline="#1abc9c", width=2, dash=(4, 4), tags=tag)

    # ================== Mouse Handling ==================

    def on_left_press(self, event):
        if self.game_over: return
        if self.mode == 'game' and self.vs_ai and self.turn == 'B': return 
            
        x, y = event.x, event.y
        if self.board_offset_x <= x < self.board_offset_x + 8 * self.cell_size and \
           self.board_offset_y <= y < self.board_offset_y + 8 * self.cell_size:
            c = (x - self.board_offset_x) // self.cell_size
            r = (y - self.board_offset_y) // self.cell_size
            
            if self.selected_pos and (r, c) in self.valid_moves:
                piece = self.board[self.selected_pos]
                
                if piece[1] == 'King' and self.preset in [2, 3]:
                    if self.check_if_teleport(self.selected_pos, (r, c), self.turn):
                        self.teleported_kings[self.turn] = True
                
                captured = self.board.get((r, c))
                self.board[(r, c)] = self.board.pop(self.selected_pos)
                self.last_move = {'start': self.selected_pos, 'end': (r, c)}
                self.selected_pos = None
                self.valid_moves = set()
                
                if captured and captured[1] == 'King':
                    self.game_over = True
                    self.draw_ui()
                    self.turn_label.config(text="PLAYER (WHITE) WINS!", fg="#a6e3a1")
                    return
                
                if self.mode == 'game':
                    self.turn = 'B' if self.turn == 'W' else 'W'
                    self.save_state()
                    self.draw_ui()
                    
                    if self.vs_ai and self.turn == 'B':
                        self.after(100, self.make_ai_move)
                else:
                    self.draw_ui()
                return
                
            if (r, c) in self.board:
                if self.mode == 'game' and self.board[(r, c)][0] != self.turn: return 
                self.selected_pos = (r, c)
                self.valid_moves = self.get_valid_moves(r, c)
            else:
                self.selected_pos = None
                self.valid_moves = set()
            self.draw_ui()
            return

        if self.mode == 'sandbox':
            for (color, name), (x1, y1, x2, y2) in self.inventory_rects.items():
                if x1 <= x <= x2 and y1 <= y <= y2:
                    self.dragging_piece = {'color': color, 'name': name}
                    self.draw_piece(x, y, color, name, scale=1.2, tag="dragging")
                    self.selected_pos = None
                    self.valid_moves = set()
                    self.draw_ui()
                    return

    def on_drag(self, event):
        if self.mode == 'sandbox' and self.dragging_piece:
            self.canvas.delete("dragging")
            self.draw_piece(event.x, event.y, self.dragging_piece['color'], self.dragging_piece['name'], scale=1.2, tag="dragging")

    def on_release(self, event):
        if self.mode == 'sandbox' and self.dragging_piece:
            self.canvas.delete("dragging")
            x, y = event.x, event.y
            if self.board_offset_x <= x < self.board_offset_x + 8 * self.cell_size and \
               self.board_offset_y <= y < self.board_offset_y + 8 * self.cell_size:
                c = (x - self.board_offset_x) // self.cell_size
                r = (y - self.board_offset_y) // self.cell_size
                self.board[(r, c)] = (self.dragging_piece['color'], self.dragging_piece['name'])
                self.last_move = None 
            
            self.dragging_piece = None
            self.draw_ui()

    def on_right_click(self, event):
        if self.mode != 'sandbox': return
        x, y = event.x, event.y
        if self.board_offset_x <= x < self.board_offset_x + 8 * self.cell_size and \
           self.board_offset_y <= y < self.board_offset_y + 8 * self.cell_size:
            c = (x - self.board_offset_x) // self.cell_size
            r = (y - self.board_offset_y) // self.cell_size
            if (r, c) in self.board:
                del self.board[(r, c)]
                self.selected_pos = None
                self.valid_moves = set()
                self.last_move = None
                self.draw_ui()

if __name__ == "__main__":
    app = HiveChessApp()
    app.mainloop()