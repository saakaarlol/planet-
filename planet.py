
from pathlib import Path

code = r'''import tkinter as tk
from tkinter import messagebox
import math
import random
import json
from pathlib import Path

# PLANET CLICKER - a small Python/Tkinter idle clicker game.
# Run with: python planet_clicker.py

SAVE_FILE = Path.home() / ".planet_clicker_save.json"

class PlanetClicker:
    def __init__(self, root):
        self.root = root
        self.root.title("Planet Clicker")
        self.root.geometry("760x650")
        self.root.minsize(620, 560)
        self.root.configure(bg="#050914")

        self.points = 0
        self.per_click = 1
        self.per_second = 0
        self.click_cost = 25
        self.auto_cost = 75
        self.multiplier_cost = 250
        self.total_clicks = 0

        self.build_ui()
        self.load_game()
        self.refresh()
        self.tick()
        self.root.protocol("WM_DELETE_WINDOW", self.close_game)

    def build_ui(self):
        title = tk.Label(
            self.root, text="PLANET CLICKER", font=("Arial", 27, "bold"),
            fg="#8df4ff", bg="#050914"
        )
        title.pack(pady=(16, 2))
        subtitle = tk.Label(
            self.root, text="Click the planet. Collect energy. Explore the galaxy.",
            font=("Arial", 10), fg="#b9c9e8", bg="#050914"
        )
        subtitle.pack(pady=(0, 10))

        self.score_label = tk.Label(
            self.root, text="✦ 0 ENERGY", font=("Arial", 20, "bold"),
            fg="#fff5a6", bg="#101a31", padx=20, pady=9
        )
        self.score_label.pack(pady=8)

        self.canvas = tk.Canvas(
            self.root, width=520, height=310, bg="#030711",
            highlightthickness=2, highlightbackground="#1a3c64"
        )
        self.canvas.pack(padx=15, pady=8, fill="both", expand=True)
        self.draw_space()
        self.planet = self.draw_planet(260, 155, 91)
        self.canvas.tag_bind("planet", "<Button-1>", self.click_planet)
        self.canvas.tag_bind("planet", "<Enter>", lambda e: self.canvas.config(cursor="hand2"))
        self.canvas.tag_bind("planet", "<Leave>", lambda e: self.canvas.config(cursor=""))

        self.feedback = tk.Label(
            self.root, text="Click the blue planet to gather energy!",
            font=("Arial", 11, "bold"), fg="#b4edff", bg="#050914"
        )
        self.feedback.pack(pady=5)

        shop_title = tk.Label(
            self.root, text="GALAXY UPGRADES", font=("Arial", 15, "bold"),
            fg="#d6e7ff", bg="#050914"
        )
        shop_title.pack(pady=(8, 4))

        shop = tk.Frame(self.root, bg="#050914")
        shop.pack(fill="x", padx=18, pady=5)

        self.click_button = tk.Button(
            shop, text="", command=self.buy_click, font=("Arial", 10, "bold"),
            bg="#174b75", fg="white", activebackground="#246d9d",
            relief="flat", padx=8, pady=9, wraplength=190
        )
        self.click_button.grid(row=0, column=0, sticky="ew", padx=5, pady=4)

        self.auto_button = tk.Button(
            shop, text="", command=self.buy_auto, font=("Arial", 10, "bold"),
            bg="#245c52", fg="white", activebackground="#347c6e",
            relief="flat", padx=8, pady=9, wraplength=190
        )
        self.auto_button.grid(row=0, column=1, sticky="ew", padx=5, pady=4)

        self.multi_button = tk.Button(
            shop, text="", command=self.buy_multiplier, font=("Arial", 10, "bold"),
            bg="#60427d", fg="white", activebackground="#8055a5",
            relief="flat", padx=8, pady=9, wraplength=190
        )
        self.multi_button.grid(row=0, column=2, sticky="ew", padx=5, pady=4)
        for col in range(3):
            shop.grid_columnconfigure(col, weight=1)

        bottom = tk.Frame(self.root, bg="#050914")
        bottom.pack(fill="x", padx=18, pady=(4, 12))
        self.stats = tk.Label(bottom, text="", fg="#aebcda", bg="#050914", font=("Arial", 9))
        self.stats.pack(side="left")
        tk.Button(
            bottom, text="Save", command=self.save_game, bg="#26354f",
            fg="white", relief="flat", padx=12, pady=5
        ).pack(side="right", padx=4)
        tk.Button(
            bottom, text="Reset", command=self.reset_game, bg="#492b3a",
            fg="white", relief="flat", padx=12, pady=5
        ).pack(side="right", padx=4)

    def draw_space(self):
        self.canvas.delete("background")
        w, h = 520, 310
        rng = random.Random(12)
        for _ in range(105):
            x, y = rng.randrange(w), rng.randrange(h)
            r = rng.choice([1, 1, 1, 2])
            color = rng.choice(["#ffffff", "#8ebce8", "#a6eaff", "#657da8"])
            self.canvas.create_oval(x-r, y-r, x+r, y+r, fill=color, outline="", tags="background")
        # distant glow
        self.canvas.create_oval(135, 30, 385, 280, fill="#071a36", outline="", tags="background")
        self.canvas.tag_lower("background")

    def draw_planet(self, cx, cy, radius):
        # Soft outer glow
        self.canvas.create_oval(cx-radius-20, cy-radius-20, cx+radius+20, cy+radius+20,
                                fill="#082c55", outline="", tags="planet")
        self.canvas.create_oval(cx-radius-9, cy-radius-9, cx+radius+9, cy+radius+9,
                                fill="#0b5b9a", outline="", tags="planet")
        self.canvas.create_oval(cx-radius, cy-radius, cx+radius, cy+radius,
                                fill="#168bd0", outline="#63d9f5", width=2, tags="planet")
        # stylized continents
        land = "#72c85d"
        shapes = [
            [(cx-63,cy-42),(cx-48,cy-66),(cx-20,cy-72),(cx-9,cy-55),(cx-20,cy-39),(cx-14,cy-23),(cx-38,cy-17),(cx-53,cy-4),(cx-68,cy-16)],
            [(cx-27,cy+2),(cx-8,cy-12),(cx+13,cy-5),(cx+28,cy+10),(cx+17,cy+28),(cx-2,cy+40),(cx-23,cy+29),(cx-36,cy+14)],
            [(cx+20,cy-65),(cx+45,cy-61),(cx+65,cy-42),(cx+53,cy-26),(cx+34,cy-31),(cx+18,cy-43)],
            [(cx+34,cy+30),(cx+57,cy+21),(cx+65,cy+38),(cx+49,cy+57),(cx+30,cy+51)]
        ]
        for poly in shapes:
            self.canvas.create_polygon(poly, fill=land, outline="#8fe17a", smooth=True, tags="planet")
        # little cloud highlights
        self.canvas.create_arc(cx-60, cy-56, cx+55, cy+55, start=30, extent=90,
                               style="arc", outline="#a7edff", width=2, tags="planet")
        self.canvas.create_text(cx+105, cy-91, text="✦", fill="#a9f5ff",
                                font=("Arial", 25, "bold"), tags="planet")
        return "planet"

    def click_planet(self, event=None):
        self.points += self.per_click
        self.total_clicks += 1
        self.feedback.config(text=f"+{self.per_click} energy! Keep exploring.")
        self.canvas.move("planet", 0, 0)
        self.refresh()

    def buy_click(self):
        if self.points >= self.click_cost:
            self.points -= self.click_cost
            self.per_click += 1
            self.click_cost = int(self.click_cost * 1.65)
            self.feedback.config(text="Click power upgraded!")
            self.refresh()
        else:
            self.feedback.config(text="You need more energy for that upgrade.")

    def buy_auto(self):
        if self.points >= self.auto_cost:
            self.points -= self.auto_cost
            self.per_second += 1
            self.auto_cost = int(self.auto_cost * 1.7)
            self.feedback.config(text="A space probe is collecting energy!")
            self.refresh()
        else:
            self.feedback.config(text="You need more energy for that upgrade.")

    def buy_multiplier(self):
        if self.points >= self.multiplier_cost:
            self.points -= self.multiplier_cost
            self.per_click *= 2
            self.multiplier_cost = int(self.multiplier_cost * 2.2)
            self.feedback.config(text="Cosmic boost! Click power doubled.")
            self.refresh()
        else:
            self.feedback.config(text="You need more energy for that upgrade.")

    def refresh(self):
        self.score_label.config(text=f"✦ {int(self.points):,} ENERGY")
        self.click_button.config(
            text=f"🖱 Click Booster\n+1 per click\nCost: {self.click_cost:,} energy",
            state="normal" if self.points >= self.click_cost else "disabled"
        )
        self.auto_button.config(
            text=f"🛰 Space Probe\n+1 per second\nCost: {self.auto_cost:,} energy",
            state="normal" if self.points >= self.auto_cost else "disabled"
        )
        self.multi_button.config(
            text=f"✨ Cosmic Boost\nDouble click power\nCost: {self.multiplier_cost:,} energy",
            state="normal" if self.points >= self.multiplier_cost else "disabled"
        )
        self.stats.config(
            text=f"Per click: {self.per_click}     •     Per second: {self.per_second}     •     Planet clicks: {self.total_clicks}"
        )

    def tick(self):
        self.points += self.per_second
        self.refresh()
        self.root.after(1000, self.tick)

    def save_game(self):
        data = {
            "points": self.points, "per_click": self.per_click,
            "per_second": self.per_second, "click_cost": self.click_cost,
            "auto_cost": self.auto_cost, "multiplier_cost": self.multiplier_cost,
            "total_clicks": self.total_clicks
        }
        try:
            SAVE_FILE.write_text(json.dumps(data), encoding="utf-8")
            self.feedback.config(text="Game saved! Your galaxy is safe.")
        except OSError:
            messagebox.showerror("Save error", "Could not save your game.")

    def load_game(self):
        if not SAVE_FILE.exists():
            return
        try:
            data = json.loads(SAVE_FILE.read_text(encoding="utf-8"))
            self.points = max(0, data.get("points", 0))
            self.per_click = max(1, data.get("per_click", 1))
            self.per_second = max(0, data.get("per_second", 0))
            self.click_cost = max(1, data.get("click_cost", 25))
            self.auto_cost = max(1, data.get("auto_cost", 75))
            self.multiplier_cost = max(1, data.get("multiplier_cost", 250))
            self.total_clicks = max(0, data.get("total_clicks", 0))
        except (OSError, ValueError, TypeError):
            self.feedback.config(text="Could not read the previous save.")

    def reset_game(self):
        if messagebox.askyesno("Reset game", "Start a new galaxy? Your saved progress will be erased."):
            self.points = 0
            self.per_click = 1
            self.per_second = 0
            self.click_cost = 25
            self.auto_cost = 75
            self.multiplier_cost = 250
            self.total_clicks = 0
            try:
                SAVE_FILE.unlink(missing_ok=True)
            except OSError:
                pass
            self.feedback.config(text="A new galaxy is waiting!")
            self.refresh()

    def close_game(self):
        self.save_game()
        self.root.destroy()


if __name__ == "__main__":
    window = tk.Tk()
    game = PlanetClicker(window)
    window.mainloop()
'''
path = Path("/mnt/data/planet_clicker.py")
path.write_text(code, encoding="utf-8")
print(f"Created {path}")
