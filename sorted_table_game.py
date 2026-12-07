"""
Puzzle #94 - Searching a Sorted Table  (Interactive Game)
Design and Analysis of Algorithms - BSCS-5, Fall 2026
Algorithmic Puzzles, Levitin & Levitin

Run:  python sorted_table_game.py      (needs only Python 3 + tkinter)

Rules of the puzzle
  * 100 cards in a 10 x 10 table, every row and every column increasing.
  * All cards are face down. You are given a number K.
  * Decide whether K is on a card by turning up FEWER THAN 20 cards.

Game modes
  * Play      - you turn cards yourself, then answer FOUND / NOT FOUND.
  * Hint      - highlights the card the staircase algorithm would turn next.
  * Auto-Solve- watches the staircase search solve the puzzle step by step.
"""
import random
import tkinter as tk
from tkinter import messagebox

N = 10                 # table is N x N
MAX_FLIPS = 19         # fewer than 20 cards

# ---------- colours (same dark look as a typical game UI) ----------
BG = "#1b1b3a"            # deep indigo background
PANEL = "#2a2a5c"
PANEL_BORDER = "#7c6cff"
ACCENT = "#22d3ee"        # bright cyan
TEXT = "#ffffff"
MUTED = "#c4b5fd"         # soft lavender
CARD_DOWN = "#7c3aed"     # vivid violet (face down)
CARD_UP = "#e2e8f0"
CARD_LOW = "#7dd3fc"      # turned card smaller than K  (sky blue)
CARD_HIGH = "#fdba74"     # turned card bigger than K   (orange)
CARD_ELIM = "#2e2e55"
CARD_HINT = "#fde047"     # bright yellow
CARD_FOUND = "#34d399"    # mint green
RED = "#fb7185"
GREEN = "#34d399"

FONT_TITLE = ("Arial", 34, "bold")
FONT_H = ("Arial", 20, "bold")
FONT_B = ("Arial", 13, "bold")
FONT_S = ("Arial", 11)
FONT_CARD = ("Arial", 12, "bold")


# ====================== ALGORITHM / MODEL ======================
def make_table():
    """Random N x N table, strictly increasing along rows and columns."""
    a = [[0] * N for _ in range(N)]
    for i in range(N):
        for j in range(N):
            up = a[i - 1][j] if i else 0
            left = a[i][j - 1] if j else 0
            a[i][j] = max(up, left) + random.randint(1, 6)
    return a


def make_key(a, present):
    flat = {v for row in a for v in row}
    if present:
        return random.choice(list(flat))
    while True:                                   # a value that is NOT in the table
        k = random.randint(a[0][0] - 1, a[-1][-1] + 1)
        if k not in flat:
            return k


def staircase_next(a_known, key):
    """
    Staircase search (decrease-by-one) driven by the cards already turned up.
    a_known[i][j] is the value if the card is face up, else None.
    Returns ('turn', r, c)  -> next card the algorithm would turn,
            ('found', r, c) -> key located,
            ('absent',)     -> row or column ran out, key is not present.
    """
    r, c = 0, N - 1                               # start at upper-right corner
    while r < N and c >= 0:
        v = a_known[r][c]
        if v is None:
            return ("turn", r, c)
        if v == key:
            return ("found", r, c)
        if key < v:
            c -= 1                                # discard the column
        else:
            r += 1                                # discard the row
    return ("absent",)


# ============================ GUI ============================
class Game(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Searching a Sorted Table | Puzzle #94")
        self.configure(bg=BG)
        self.geometry("1000x680")
        self.minsize(980, 640)
        self.wins = 0
        self.played = 0
        self.auto_job = None
        self.container = tk.Frame(self, bg=BG)
        self.container.pack(fill="both", expand=True)
        self.show_home()

    # ---------- helpers ----------
    def clear(self):
        if self.auto_job:
            self.after_cancel(self.auto_job)
            self.auto_job = None
        for w in self.container.winfo_children():
            w.destroy()

    def button(self, parent, text, cmd, primary=False, width=16):
        return tk.Button(
            parent, text=text, command=cmd, font=FONT_B, width=width, bd=0,
            bg=ACCENT if primary else PANEL, fg="#082f49" if primary else TEXT,
            activebackground="#67e8f9" if primary else "#3b3b7a",
            activeforeground="#0b1220" if primary else TEXT,
            cursor="hand2", pady=8)

    # ---------- home screen ----------
    def show_home(self):
        self.clear()
        f = tk.Frame(self.container, bg=BG)
        f.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(f, text="SEARCHING A SORTED TABLE", font=FONT_TITLE,
                 bg=BG, fg=TEXT).pack(pady=(0, 6))
        tk.Label(f, text="Can you find K by turning up fewer than 20 of the 100 cards?",
                 font=("Arial", 14), bg=BG, fg=MUTED).pack()

        CW, CH, s_, gap = 720, 340, 42, 8
        cv = tk.Canvas(f, width=CW, height=CH, bg=BG, highlightthickness=0)
        cv.pack(pady=15)
        # decorative mini table, centred horizontally in the canvas
        tw = 5 * s_ + 4 * gap
        x0, y0 = (CW - tw) // 2, 38
        for i in range(5):
            for j in range(5):
                x, y = x0 + j * (s_ + gap), y0 + i * (s_ + gap)
                top_right = (i == 0 and j == 4)
                cv.create_rectangle(x, y, x + s_, y + s_,
                                    fill=CARD_HINT if top_right else CARD_DOWN,
                                    outline=PANEL_BORDER, width=2)
                cv.create_text(x + s_ / 2, y + s_ / 2, text="?",
                               fill="#111" if top_right else TEXT, font=FONT_CARD)
        cv.create_text(x0 + tw - s_ / 2, y0 - 16, text="start here",
                       fill=CARD_HINT, font=FONT_S)
        cv.create_text(CW // 2, y0 + tw + 28, fill=MUTED, font=FONT_S,
                       text="Rows increase left to right, columns increase top to bottom")

        row = tk.Frame(f, bg=BG)
        row.pack(pady=10)
        self.button(row, "START GAME", lambda: self.show_game(), True).pack(side="left", padx=8)
        self.button(row, "HOW TO PLAY", self.show_help).pack(side="left", padx=8)
        self.button(row, "QUIT", self.destroy, width=10).pack(side="left", padx=8)

        tk.Label(self.container, text="Design and Analysis of Algorithms  |  BSCS-5, Fall 2026",
                 font=FONT_S, bg=BG, fg=MUTED).pack(side="bottom", pady=14)

    def show_help(self):
        messagebox.showinfo(
            "How to play",
            "1. A 10 x 10 table of cards is face down. Every row and every column "
            "is in increasing order.\n\n"
            "2. You are given a number K. Click cards to turn them up.\n\n"
            "3. You may turn up at most 19 cards. If you turn up K, you win.\n\n"
            "4. If you think K is not in the table, press 'K IS NOT HERE'.\n\n"
            "Tips:\n"
            "- Turning up a card smaller than K rules out every card above and to the "
            "left of it. A card bigger than K rules out every card below and to the right.\n"
            "- Turned cards are blue if they are smaller than K and orange if they "
            "are bigger than K.\n"
            "- Cards that cannot hold K are dimmed automatically (toggle it off for a "
            "harder game).\n"
            "- Best strategy: start at the upper-right corner. If K is smaller, drop "
            "that column. If K is larger, drop that row. That is the staircase search "
            "(at most 2n - 1 = 19 cards).\n"
            "- Press HINT to see the card the staircase search would turn next, or "
            "AUTO-SOLVE to watch it run.")

    # ---------- game screen ----------
    def show_game(self):
        self.clear()
        self.table = make_table()
        self.present = random.random() < 0.5
        self.key = make_key(self.table, self.present)
        self.up = [[False] * N for _ in range(N)]
        self.elim = [[False] * N for _ in range(N)]
        self.flips = 0
        self.over = False
        self.show_elim = tk.BooleanVar(value=True)
        self.cells = {}

        f = self.container
        top = tk.Frame(f, bg=BG)
        top.pack(fill="x", padx=18, pady=(8, 0))
        tk.Label(top, text="FIND K", font=FONT_H, bg=BG, fg=TEXT).pack(side="left")
        self.button(top, "HOME", self.show_home, width=8).pack(side="right")
        self.button(top, "NEW GAME", self.show_game, width=11).pack(side="right", padx=8)

        bar = tk.Frame(f, bg=PANEL)
        bar.pack(fill="x", padx=18, pady=6)
        self.key_lbl = tk.Label(bar, text=f"K = {self.key}", font=("Arial", 22, "bold"),
                                bg=PANEL, fg=ACCENT)
        self.key_lbl.pack(side="left", padx=25, pady=10)
        self.flip_lbl = tk.Label(bar, font=("Arial", 18, "bold"), bg=PANEL, fg=TEXT)
        self.flip_lbl.pack(side="right", padx=25)
        self.score_lbl = tk.Label(bar, font=FONT_S, bg=PANEL, fg=MUTED,
                                  text=f"Won {self.wins} / {self.played}")
        self.score_lbl.pack(side="right", padx=10)

        self.msg = tk.Label(f, text="Turn up a card to begin. Where would you start?",
                            font=FONT_S, bg=BG, fg=MUTED)
        self.msg.pack()

        ctl = tk.Frame(f, bg=BG)
        ctl.pack(pady=(4, 2))
        self.btn_not = self.button(ctl, "K IS NOT HERE", self.declare_absent, True, 16)
        self.btn_not.pack(side="left", padx=6)
        self.btn_hint = self.button(ctl, "HINT", self.hint, width=10)
        self.btn_hint.pack(side="left", padx=6)
        self.btn_auto = self.button(ctl, "AUTO-SOLVE", self.auto_solve, width=13)
        self.btn_auto.pack(side="left", padx=6)
        tk.Checkbutton(ctl, text="Dim ruled-out cards", variable=self.show_elim,
                       command=self.refresh, font=FONT_S, bg=BG, fg=TEXT,
                       selectcolor=PANEL, activebackground=BG,
                       activeforeground=TEXT).pack(side="left", padx=12)

        grid = tk.Frame(f, bg=BG)
        grid.pack(pady=8)
        for i in range(N):
            for j in range(N):
                lb = tk.Label(grid, text="?", width=5, height=1, pady=7, font=FONT_CARD,
                              bg=CARD_DOWN, fg=TEXT, bd=0, cursor="hand2",
                              highlightthickness=2, highlightbackground=PANEL_BORDER)
                lb.grid(row=i, column=j, padx=2, pady=2)
                lb.bind("<Button-1>", lambda e, r=i, c=j: self.flip(r, c))
                self.cells[(i, j)] = lb

        self.refresh()

    # ---------- state helpers ----------
    def known(self):
        return [[self.table[i][j] if self.up[i][j] else None for j in range(N)]
                for i in range(N)]

    def recompute_elim(self):
        for i in range(N):
            for j in range(N):
                self.elim[i][j] = False
        for i in range(N):
            for j in range(N):
                if not self.up[i][j]:
                    continue
                v = self.table[i][j]
                if v < self.key:                       # everything up-left is smaller
                    for a in range(i + 1):
                        for b in range(j + 1):
                            self.elim[a][b] = True
                elif v > self.key:                     # everything down-right is bigger
                    for a in range(i, N):
                        for b in range(j, N):
                            self.elim[a][b] = True

    def refresh(self, hint=None, found=None):
        self.recompute_elim()
        for (i, j), lb in self.cells.items():
            if self.up[i][j]:
                v = self.table[i][j]
                if v < self.key:
                    lb.config(text=str(v), bg=CARD_LOW, fg="#0c4a6e", cursor="arrow")
                else:
                    lb.config(text=str(v), bg=CARD_HIGH, fg="#7c2d12", cursor="arrow")
            elif self.elim[i][j] and self.show_elim.get():
                lb.config(text="x", bg=CARD_ELIM, fg="#6b6b9a", cursor="arrow")
            else:
                lb.config(text="?", bg=CARD_DOWN, fg=TEXT, cursor="hand2")
            lb.config(highlightbackground=PANEL_BORDER)
        if hint:
            self.cells[hint].config(highlightbackground=CARD_HINT, bg=CARD_HINT, fg="#111")
        if found:
            self.cells[found].config(bg=CARD_FOUND, fg="#052e16",
                                     highlightbackground=CARD_FOUND)
        left = MAX_FLIPS - self.flips
        self.flip_lbl.config(text=f"Cards turned: {self.flips} / {MAX_FLIPS}",
                             fg=RED if left <= 3 else TEXT)

    # ---------- player actions ----------
    def flip(self, r, c, auto=False):
        if self.over or self.up[r][c]:
            return
        if self.flips >= MAX_FLIPS:
            self.msg.config(text="No cards left to turn. Decide: K is not here!", fg=RED)
            return
        self.up[r][c] = True
        self.flips += 1
        v = self.table[r][c]
        if v == self.key:
            self.refresh(found=(r, c))
            self.finish(True, f"Found K = {self.key} at row {r + 1}, column {c + 1} "
                              f"using {self.flips} cards!")
            return
        if v < self.key:
            self.msg.config(text=f"{v} < K  ->  K cannot be above or to the left. "
                                 f"Try a bigger card (right/down).", fg=MUTED)
        else:
            self.msg.config(text=f"{v} > K  ->  K cannot be below or to the right. "
                                 f"Try a smaller card (left/up).", fg=MUTED)
        self.refresh()
        if self.flips >= MAX_FLIPS:
            self.msg.config(text="That was your last card. Is K in the table? "
                                 "Press 'K IS NOT HERE' if you are sure.", fg=RED)

    def declare_absent(self):
        if self.over:
            return
        if not self.present:
            self.finish(True, f"Correct! K = {self.key} is not in the table "
                              f"(you used {self.flips} cards).")
        else:
            r, c = next((i, j) for i in range(N) for j in range(N)
                        if self.table[i][j] == self.key)
            self.up[r][c] = True
            self.refresh(found=(r, c))
            self.finish(False, f"Wrong! K = {self.key} WAS in the table "
                               f"(row {r + 1}, column {c + 1}).")

    def hint(self):
        if self.over:
            return
        step = staircase_next(self.known(), self.key)
        if step[0] == "turn":
            self.refresh(hint=(step[1], step[2]))
            self.msg.config(text="Hint: the staircase search turns this card next "
                                 "(the upper-right corner of what is left).", fg=CARD_HINT)
        elif step[0] == "absent":
            self.msg.config(text="Hint: every row/column is ruled out. K is NOT here.", fg=CARD_HINT)
        else:
            self.msg.config(text="Hint: you already turned up K!", fg=CARD_HINT)

    def finish(self, won, text):
        self.over = True
        self.played += 1
        if won:
            self.wins += 1
        self.score_lbl.config(text=f"Won {self.wins} / {self.played}")
        self.msg.config(text=text, fg=GREEN if won else RED)
        for b in (self.btn_not, self.btn_hint, self.btn_auto):
            b.config(state="disabled")
        messagebox.showinfo("You win!" if won else "Game over", text)

    # ---------- staircase animation ----------
    def auto_solve(self):
        if self.over:
            return
        self.btn_auto.config(state="disabled")
        self.msg.config(text="Auto-solve: staircase search starts at the upper-right corner...", fg=ACCENT)
        self.auto_job = self.after(700, self.auto_step)

    def auto_step(self):
        if self.over:
            return
        step = staircase_next(self.known(), self.key)
        if step[0] == "turn":
            r, c = step[1], step[2]
            self.refresh(hint=(r, c))
            self.update_idletasks()
            self.auto_job = self.after(450, lambda: self.auto_flip(r, c))
        elif step[0] == "absent":
            self.declare_absent()
        # "found" is handled inside flip()

    def auto_flip(self, r, c):
        self.flip(r, c, auto=True)
        if not self.over:
            v = self.table[r][c]
            word = "drop its column" if self.key < v else "drop its row"
            self.msg.config(text=f"Turned {v}. K {'<' if self.key < v else '>'} {v}  ->  {word}.", fg=ACCENT)
            self.auto_job = self.after(700, self.auto_step)


if __name__ == "__main__":
    Game().mainloop()
