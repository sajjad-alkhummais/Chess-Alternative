import pygame
import math
import sys

# --- Configuration & Constants ---
HEX_SIZE = 35
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 700
FPS = 60

# Colors
BG_COLOR = (30, 30, 30)
HEX_OUTLINE = (100, 100, 100)
HEX_FILL = (45, 45, 45)
RIFT_COLOR = (80, 30, 100) # Purple hazard zone
HIGHLIGHT_COLOR = (200, 200, 0)

# Team Colors
P1_COLOR = (220, 50, 50)  # Red
P2_COLOR = (50, 150, 250) # Blue
TEXT_COLOR = (255, 255, 255)

# --- Hexagon Math (Pointy-Top Axial Coordinates) ---
def hex_to_pixel(q, r):
    x = HEX_SIZE * math.sqrt(3) * (q + r / 2)
    y = HEX_SIZE * 3/2 * r
    # Offset to center the board on screen
    return x + 150, y + 100

def pixel_to_hex(x, y):
    # Adjust for screen offset
    x -= 150
    y -= 100
    q = (math.sqrt(3)/3 * x - 1/3 * y) / HEX_SIZE
    r = (2/3 * y) / HEX_SIZE
    return axial_round(q, r)

def axial_round(q, r):
    s = -q - r
    rq = round(q)
    rr = round(r)
    rs = round(s)
    q_diff = abs(rq - q)
    r_diff = abs(rr - r)
    s_diff = abs(rs - s)
    if q_diff > r_diff and q_diff > s_diff:
        rq = -rr - rs
    elif r_diff > s_diff:
        rr = -rq - rs
    return int(rq), int(rr)

def get_hex_corners(center_x, center_y):
    corners = []
    for i in range(6):
        angle_deg = 60 * i - 30
        angle_rad = math.pi / 180 * angle_deg
        corners.append((center_x + HEX_SIZE * math.cos(angle_rad),
                        center_y + HEX_SIZE * math.sin(angle_rad)))
    return corners

# --- Game Classes ---
class Piece:
    def __init__(self, team, name, symbol):
        self.team = team      # 1 (Red) or 2 (Blue)
        self.name = name
        self.symbol = symbol  # B=Beacon, W=Warden, V=Vanguard

class Board:
    def __init__(self):
        self.grid = {}    # Stores hexes: (q, r) -> is_rift (boolean)
        self.pieces = {}  # Stores pieces: (q, r) -> Piece object
        self.generate_board()
        self.setup_pieces()

    def generate_board(self):
        # Create a rectangular-ish hex grid (approx 12 columns, 9 rows)
        for q in range(12):
            for r in range(9):
                # Apply a slight offset to make it look like a block
                if -2 <= q + r / 2 <= 14: 
                    is_rift = (q == 5 or q == 6) # Center columns are the rift
                    self.grid[(q, r)] = is_rift

    def setup_pieces(self):
        # Player 1 (Red) - Left side
        self.pieces[(1, 2)] = Piece(1, "Beacon", "B")
        self.pieces[(1, 6)] = Piece(1, "Beacon", "B")
        self.pieces[(2, 3)] = Piece(1, "Warden", "W")
        self.pieces[(2, 5)] = Piece(1, "Warden", "W")
        self.pieces[(3, 2)] = Piece(1, "Vanguard", "V")
        self.pieces[(3, 4)] = Piece(1, "Vanguard", "V")
        self.pieces[(3, 6)] = Piece(1, "Vanguard", "V")

        # Player 2 (Blue) - Right side
        self.pieces[(10, 2)] = Piece(2, "Beacon", "B")
        self.pieces[(10, 6)] = Piece(2, "Beacon", "B")
        self.pieces[(9, 3)] = Piece(2, "Warden", "W")
        self.pieces[(9, 5)] = Piece(2, "Warden", "W")
        self.pieces[(8, 2)] = Piece(2, "Vanguard", "V")
        self.pieces[(8, 4)] = Piece(2, "Vanguard", "V")
        self.pieces[(8, 6)] = Piece(2, "Vanguard", "V")

# --- Main Application ---
def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Riftward - Playtest Sandbox")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 24)
    ui_font = pygame.font.SysFont(None, 20)

    board = Board()
    selected_hex = None

    running = True
    while running:
        # 1. Handle Events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1: # Left click
                    mx, my = pygame.mouse.get_pos()
                    clicked_hex = pixel_to_hex(mx, my)

                    # If a hex is already selected and we click a valid grid spot
                    if selected_hex and clicked_hex in board.grid:
                        # Move piece (Sandbox mode: no rule enforcement)
                        if clicked_hex != selected_hex:
                            # Capture logic: If enemy is there, overwrite them
                            board.pieces[clicked_hex] = board.pieces[selected_hex]
                            del board.pieces[selected_hex]
                        selected_hex = None # Deselect after moving
                    else:
                        # Select a piece if we clicked on one
                        if clicked_hex in board.pieces:
                            selected_hex = clicked_hex
                        else:
                            selected_hex = None
            
            elif event.type == pygame.KEYDOWN:
                # Press 'Delete' or 'Backspace' to remove a selected piece (simulating a flanking capture)
                if event.key in (pygame.K_DELETE, pygame.K_BACKSPACE):
                    if selected_hex in board.pieces:
                        del board.pieces[selected_hex]
                        selected_hex = None

        # 2. Draw Graphics
        screen.fill(BG_COLOR)

        # Draw Hexes
        for (q, r), is_rift in board.grid.items():
            cx, cy = hex_to_pixel(q, r)
            corners = get_hex_corners(cx, cy)
            
            color = RIFT_COLOR if is_rift else HEX_FILL
            pygame.draw.polygon(screen, color, corners)
            pygame.draw.polygon(screen, HEX_OUTLINE, corners, 2)

            # Highlight selected hex
            if selected_hex == (q, r):
                pygame.draw.polygon(screen, HIGHLIGHT_COLOR, corners, 4)

        # Draw Pieces
        for (q, r), piece in board.pieces.items():
            cx, cy = hex_to_pixel(q, r)
            color = P1_COLOR if piece.team == 1 else P2_COLOR
            
            # Draw piece circle
            pygame.draw.circle(screen, color, (int(cx), int(cy)), HEX_SIZE - 8)
            pygame.draw.circle(screen, (0, 0, 0), (int(cx), int(cy)), HEX_SIZE - 8, 2)

            # Draw piece letter (B, W, V)
            text_surface = font.render(piece.symbol, True, TEXT_COLOR)
            text_rect = text_surface.get_rect(center=(cx, cy))
            screen.blit(text_surface, text_rect)

        # Draw UI Instructions
        instructions = [
            "RIFTWARD PLAYTEST SANDBOX",
            "Left Click: Select a piece",
            "Left Click (empty hex): Move selected piece",
            "Left Click (enemy piece): Capture (Overwrite)",
            "Delete/Backspace: Remove selected piece (for Flanking Captures)",
            "",
            "B = Beacon (Payload)",
            "W = Warden (Defenders)",
            "V = Vanguard (Attackers)"
        ]
        for i, text in enumerate(instructions):
            ui_surface = ui_font.render(text, True, (200, 200, 200))
            screen.blit(ui_surface, (20, 20 + (i * 25)))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()