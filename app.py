import os
import sys
import tkinter as tk
os.chdir(os.path.dirname(os.path.abspath(sys.executable if getattr(sys, "frozen", False) else __file__)))
import world as w
S = 32
COLORS = ["#5fa844", "#5fa844", "#8d8d8d", "#8d8d8d", "#5fa844", "#3b7dd8", "#a9713a"]
MOVES = {"w": (0, -1), "s": (0, 1), "a": (-1, 0), "d": (1, 0), "up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}
def box(x, y, pad, color, shape=None):
    (shape or canvas.create_rectangle)(x * S + pad, y * S + pad, (x + 1) * S - pad, (y + 1) * S - pad, fill=color, outline="")
def draw():
    canvas.delete("all")
    for y in range(w.H):
        for x in range(w.W):
            tile = game.grid[y, x]
            box(x, y, 0, COLORS[tile])
            if tile == w.TREE:
                box(x, y, 3, "#1f5c2a", canvas.create_oval)
            elif tile == w.IRON:
                box(x, y, 10, "#e0a070")
            elif tile == w.BUSH:
                box(x, y, 9, "#d94f8c", canvas.create_oval)
    box(game.x, game.y, 5, "#f2c48d")
    fx, fy = game.front()
    canvas.create_rectangle(fx * S, fy * S, (fx + 1) * S, (fy + 1) * S, outline="white", width=2)
    for mob in game.mobs:
        box(mob.x, mob.y, 4, "#6b2d8f")
        canvas.create_text(mob.x * S + S // 2, mob.y * S + S // 2, text=str(mob.health), fill="white")
    if game.night():
        canvas.create_rectangle(0, 0, w.W * S, w.H * S, fill="#000033", stipple="gray50", outline="")
    bag = "  ".join(f"{k}: {v}" for k, v in game.bag.items() if v)
    top.set(f"Health {game.health}   Score {game.score()}   {'NIGHT' if game.night() else 'DAY'}\n{bag or 'Bag is empty'}\n{game.message}")
def key(event):
    global game, over
    k = event.keysym.lower()
    if over:
        if k == "r":
            game, over = w.World(), False
            draw()
        return
    if k in MOVES:
        game.move(*MOVES[k])
    elif k == "space":
        game.hit()
    elif k == "b":
        game.place()
    elif k in ("1", "2", "3"):
        game.craft(list(w.RECIPES)[int(k) - 1])
    elif k == "h":
        game.drink()
    draw()
def tick():
    global over
    if not over:
        game.update()
        if game.health <= 0:
            over = True
            game.message = f"You died. Best score: {w.save_score(game)}. Press R to play again."
        draw()
    window.after(300, tick)
def close():
    game.save()
    window.destroy()
window = tk.Tk()
window.title("Block Survivor")
window.resizable(False, False)
try:
    window.iconbitmap("app.ico")
except tk.TclError:
    pass
game, over = w.load_world(), False
top = tk.StringVar()
tk.Label(window, textvariable=top, font=("Consolas", 11)).pack()
canvas = tk.Canvas(window, width=w.W * S, height=w.H * S, highlightthickness=0)
canvas.pack()
tk.Label(window, text="WASD move   SPACE mine/attack   B wall   1 sword   2 iron sword   3 potion   H drink").pack()
window.bind("<Key>", key)
window.protocol("WM_DELETE_WINDOW", close)
draw()
tick()
window.mainloop()
