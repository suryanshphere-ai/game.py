# 3D Snake Game using Tkinter (no external dependencies!)

import tkinter as tk
import random
import time

# ── Settings ────────────────────────────────────────────────
COLS, ROWS  = 25, 20
CELL        = 28
WIDTH       = COLS * CELL
HEIGHT      = ROWS * CELL
MOVE_DELAY  = 130
DEPTH       = 5

# ── Colours (6-digit hex only — tkinter has no alpha support) ─
BG          = "#0d0d0d"
GRID_COL    = "#1e1e1e"
HEAD_FILL   = "#00ff88"
HEAD_DARK   = "#00b35c"
BODY_DARK   = "#008a45"
FOOD_FILL   = "#ff4d6d"
FOOD_DARK   = "#b2003a"
SHADOW_COL  = "#111111"
HIGHLIGHT   = "#2a2a2a"
OUTLINE_COL = "#000000"
WHITE       = "#ffffff"
TEXT_COL    = "#ffffff"
SCORE_COL   = "#00ff88"
GOLD        = "#ffcc00"

 
class SnakeGame:
    def __init__(self, root):
        self.root = root
        self.root.title("3D Snake  |  Arrow Keys to Move  | space to Restart")
        self.root.resizable(False, False)
        self.root.configure(bg="#111111")

        # Canvas
        self.canvas = tk.Canvas(
            root, width=WIDTH, height=HEIGHT,
            bg=BG, highlightthickness=0
        )
        self.canvas.pack(padx=16, pady=(16, 0))

        # HUD bar
        hud = tk.Frame(root, bg="#111111", pady=6)
        hud.pack(fill="x", padx=16, pady=(6, 16))

        self.score_var = tk.StringVar(value="Score: 0")
        self.best_var  = tk.StringVar(value="Best:  0")
        self.hint_var  = tk.StringVar(value="Arrow Keys / WASD  |  R = Restart")

        tk.Label(hud, textvariable=self.score_var,
                 font=("Consolas", 15, "bold"),
                 fg=SCORE_COL, bg="#111111").pack(side="left", padx=16)
        tk.Label(hud, textvariable=self.hint_var,
                 font=("Consolas", 11),
                 fg="#555555", bg="#111111").pack(side="left", expand=True)
        tk.Label(hud, textvariable=self.best_var,
                 font=("Consolas", 15, "bold"),
                 fg=GOLD, bg="#111111").pack(side="right", padx=16)

        # Key bindings
        root.bind("<Up>",    lambda e: self.set_dir(0, -1))
        root.bind("<Down>",  lambda e: self.set_dir(0,  1))
        root.bind("<Left>",  lambda e: self.set_dir(-1, 0))
        root.bind("<Right>", lambda e: self.set_dir(1,  0))
        root.bind("<w>",     lambda e: self.set_dir(0, -1))
        root.bind("<s>",     lambda e: self.set_dir(0,  1))
        root.bind("<a>",     lambda e: self.set_dir(-1, 0))
        root.bind("<d>",     lambda e: self.set_dir(1,  0))
        root.bind("<r>",     lambda e: self.new_game())
        root.bind("<R>",     lambda e: self.new_game())

        self.best     = 0
        self.after_id = None
        self.new_game()

    # ── Game state ──────────────────────────────────────────
    def new_game(self):
        if self.after_id:
            self.root.after_cancel(self.after_id)
        cx, cy         = COLS // 2, ROWS // 2
        self.snake      = [(cx, cy), (cx - 1, cy), (cx - 2, cy)]
        self.direction  = (1, 0)
        self.next_dir   = (1, 0)
        self.score      = 0
        self.alive      = True
        self.food       = self.spawn_food()
        self.score_var.set("Score: 0")
        self.hint_var.set("Arrow Keys / WASD  |  R = Restart")
        self.tick()

    def spawn_food(self):
        body = set(self.snake)
        while True:
            f = (random.randint(0, COLS - 1), random.randint(0, ROWS - 1))
            if f not in body:
                return f

    def set_dir(self, dx, dy):
        if (dx, dy) != (-self.direction[0], -self.direction[1]):
            self.next_dir = (dx, dy)

    # ── Main loop ───────────────────────────────────────────
    def tick(self):
        self.direction = self.next_dir
        hx, hy = self.snake[0]
        dx, dy = self.direction
        new_head = (hx + dx, hy + dy)

        # Wall / self collision
        if (new_head[0] < 0 or new_head[0] >= COLS or
                new_head[1] < 0 or new_head[1] >= ROWS or
                new_head in self.snake):
            self.game_over()
            return

        self.snake.insert(0, new_head)
        if new_head == self.food:
            self.score += 1
            if self.score > self.best:
                self.best = self.score
            self.score_var.set(f"Score: {self.score}")
            self.best_var.set(f"Best:  {self.best}")
            self.food = self.spawn_food()
        else:
            self.snake.pop()

        self.draw()
        speed = max(60, MOVE_DELAY - self.score * 2)   # speeds up as score rises
        self.after_id = self.root.after(speed, self.tick)

    # ── Rendering ───────────────────────────────────────────
    def draw(self):
        self.canvas.delete("all")
        self.draw_grid()
        self.draw_food()
        self.draw_snake()

    def draw_grid(self):
        c = self.canvas
        for x in range(0, WIDTH + 1, CELL):
            c.create_line(x, 0, x, HEIGHT, fill=GRID_COL)
        for y in range(0, HEIGHT + 1, CELL):
            c.create_line(0, y, WIDTH, y, fill=GRID_COL)

    def draw_3d_cell(self, gx, gy, fill, dark, is_head=False):
        """Draw a pseudo-3-D cube on the grid."""
        c  = self.canvas
        x1 = gx * CELL + 2
        y1 = gy * CELL + 2
        x2 = x1 + CELL - 4
        y2 = y1 + CELL - 4
        d  = DEPTH

        # Drop shadow
        c.create_rectangle(
            x1 + d, y1 + d, x2 + d, y2 + d,
            fill=SHADOW_COL, outline=""
        )
        # Top face (3-D top)
        c.create_polygon(
            x1, y1, x2, y1,
            x2 - d, y1 - d, x1 - d, y1 - d,
            fill=dark, outline=""
        )
        # Right face (3-D side)
        c.create_polygon(
            x2, y1, x2 - d, y1 - d,
            x2 - d, y2 - d, x2, y2,
            fill=dark, outline=""
        )
        # Front face
        c.create_rectangle(x1, y1, x2, y2, fill=fill, outline="")
        # Inner highlight line (top & left edges)
        c.create_line(x1, y1, x2, y1, fill=HIGHLIGHT, width=1)
        c.create_line(x1, y1, x1, y2, fill=HIGHLIGHT, width=1)
        # Outline
        c.create_rectangle(x1, y1, x2, y2, fill="", outline=OUTLINE_COL, width=1)
        # Head gets an extra bright ring
        if is_head:
            c.create_rectangle(x1 + 2, y1 + 2, x2 - 2, y2 - 2,
                                fill="", outline="#00ffaa", width=1)

    def body_color(self, index, length):
        """Gradient green from bright head to dim tail."""
        t = index / max(length, 1)
        g = int(0xcc - t * 0x66)
        g = max(0, min(255, g))
        return f"#00{g:02x}44"

    def draw_snake(self):
        length = len(self.snake)
        for i, (gx, gy) in enumerate(self.snake):
            if i == 0:
                self.draw_3d_cell(gx, gy, HEAD_FILL, HEAD_DARK, is_head=True)
            else:
                fill = self.body_color(i, length)
                self.draw_3d_cell(gx, gy, fill, BODY_DARK)

    def draw_food(self):
        """Pulsing red food cube."""
        t = time.time()
        pulse = int(abs((t % 0.8) / 0.8 - 0.5) * 40)   # 0-20 range
        r = min(255, 0xff)
        g = max(0, 0x4d - pulse)
        b = max(0, 0x6d - pulse)
        color = f"#{r:02x}{g:02x}{b:02x}"
        self.draw_3d_cell(self.food[0], self.food[1], color, FOOD_DARK)

    # ── Game Over ───────────────────────────────────────────
    def game_over(self):
        self.alive = False
        c = self.canvas
        # Dark overlay rectangles (no stipple — cross-platform safe)
        for row in range(ROWS):
            for col in range(COLS):
                if (row + col) % 2 == 0:
                    c.create_rectangle(
                        col * CELL, row * CELL,
                        (col + 1) * CELL, (row + 1) * CELL,
                        fill="#000000", outline=""
                    )
        # Game Over text (shadow + main)
        mid_x, mid_y = WIDTH // 2, HEIGHT // 2
        c.create_text(mid_x + 3, mid_y - 45,
                      text="GAME OVER",
                      font=("Consolas", 36, "bold"), fill="#330000")
        c.create_text(mid_x, mid_y - 48,
                      text="GAME OVER",
                      font=("Consolas", 36, "bold"), fill=FOOD_FILL)
        c.create_text(mid_x, mid_y + 8,
                      text=f"Score: {self.score}     Best: {self.best}",
                      font=("Consolas", 18), fill=TEXT_COL)
        c.create_text(mid_x, mid_y + 48,
                      text="Press  R  to play again",
                      font=("Consolas", 13), fill="#888888")
        self.hint_var.set("Game Over — Press R to restart")


# ── Entry point ─────────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    game = SnakeGame(root)
    root.mainloop()
