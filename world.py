import os
import numpy as np
import pandas as pd
W, H = 25, 17
GRASS, TREE, STONE, IRON, BUSH, WATER, WALL = range(7)
DROPS = {TREE: "wood", STONE: "stone", IRON: "iron", BUSH: "herb", WALL: "wood"}
RECIPES = {"sword": {"wood": 3, "stone": 2}, "iron sword": {"wood": 2, "iron": 3}, "potion": {"herb": 2}}
ITEMS = ["wood", "stone", "iron", "herb", "sword", "iron sword", "potion"]
class Mob:
    def __init__(self, x, y, health=30):
        self.x, self.y, self.health = x, y, health
        self.state = "WANDER"
    def decide(self, distance):
        if self.health <= 10:
            self.state = "FLEE"
        elif distance <= 1:
            self.state = "ATTACK"
        elif distance <= 7:
            self.state = "CHASE"
        else:
            self.state = "WANDER"
        return self.state
class World:
    def __init__(self):
        self.grid = np.random.choice(7, size=(H, W), p=[0.64, 0.14, 0.09, 0.04, 0.05, 0.04, 0.0])
        self.x, self.y = W // 2, H // 2
        self.grid[self.y - 1:self.y + 2, self.x - 1:self.x + 2] = GRASS
        self.face = (0, 1)
        self.health, self.ticks, self.kills = 100, 0, 0
        self.bag = {item: 0 for item in ITEMS}
        self.mobs = []
        self.message = "Gather wood before night comes."
    def night(self):
        return self.ticks % 100 >= 60
    def free(self, x, y):
        return 0 <= x < W and 0 <= y < H and self.grid[y, x] == GRASS and not any(m.x == x and m.y == y for m in self.mobs)
    def front(self):
        return self.x + self.face[0], self.y + self.face[1]
    def move(self, dx, dy):
        self.face = (dx, dy)
        if self.free(self.x + dx, self.y + dy):
            self.x, self.y = self.x + dx, self.y + dy
    def hit(self):
        x, y = self.front()
        for mob in self.mobs:
            if (mob.x, mob.y) == (x, y):
                damage = 30 if self.bag["iron sword"] else 20 if self.bag["sword"] else 8
                mob.health -= damage
                self.message = f"You hit for {damage}."
                if mob.health <= 0:
                    self.mobs.remove(mob)
                    self.kills += 1
                    self.message = "Monster defeated."
                return
        if 0 <= x < W and 0 <= y < H and self.grid[y, x] in DROPS:
            item = DROPS[self.grid[y, x]]
            self.bag[item] += 1
            self.grid[y, x] = GRASS
            self.message = f"You collected {item}."
    def place(self):
        x, y = self.front()
        if self.bag["wood"] and self.free(x, y):
            self.bag["wood"] -= 1
            self.grid[y, x] = WALL
    def craft(self, item):
        need = RECIPES[item]
        if all(self.bag[k] >= v for k, v in need.items()):
            for k, v in need.items():
                self.bag[k] -= v
            self.bag[item] += 1
            self.message = f"You crafted {item}."
        else:
            self.message = f"{item} needs " + ", ".join(f"{v} {k}" for k, v in need.items())
    def drink(self):
        if self.bag["potion"]:
            self.bag["potion"] -= 1
            self.health = min(100, self.health + 40)
    def score(self):
        return self.ticks // 2 + self.kills * 20
    def update(self):
        self.ticks += 1
        if self.night() and len(self.mobs) < 4 and np.random.random() < 0.15:
            x, y = int(np.random.randint(W)), int(np.random.choice([0, H - 1]))
            if self.free(x, y):
                self.mobs.append(Mob(x, y))
        for mob in self.mobs:
            state = mob.decide(abs(mob.x - self.x) + abs(mob.y - self.y))
            if state == "ATTACK":
                self.health = max(0, self.health - 4)
            elif self.ticks % 2 == 0:
                sign = -1 if state == "FLEE" else 1
                dx, dy = int(np.sign(self.x - mob.x)) * sign, int(np.sign(self.y - mob.y)) * sign
                if state == "WANDER":
                    dx, dy = int(np.random.randint(-1, 2)), int(np.random.randint(-1, 2))
                if dx and self.free(mob.x + dx, mob.y):
                    mob.x += dx
                elif dy and self.free(mob.x, mob.y + dy):
                    mob.y += dy
    def save(self):
        mobs = np.array([(m.x, m.y, m.health) for m in self.mobs], dtype=int).reshape(-1, 3)
        stats = [self.x, self.y, self.health, self.ticks, self.kills] + [self.bag[i] for i in ITEMS]
        np.savez("world.npz", grid=self.grid, stats=stats, mobs=mobs)
def load_world():
    world = World()
    if os.path.exists("world.npz"):
        data = np.load("world.npz")
        stats = [int(v) for v in data["stats"]]
        if stats[2] > 0:
            world.grid = data["grid"]
            world.x, world.y, world.health, world.ticks, world.kills = stats[:5]
            world.bag = dict(zip(ITEMS, stats[5:]))
            world.mobs = [Mob(*map(int, m)) for m in data["mobs"]]
    return world
def load_scores():
    if os.path.exists("scores.csv"):
        return pd.read_csv("scores.csv")
    return pd.DataFrame(columns=["score", "kills"])
def save_score(world):
    scores = load_scores()
    scores.loc[len(scores)] = [world.score(), world.kills]
    scores.to_csv("scores.csv", index=False)
    return int(scores["score"].max())
