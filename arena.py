"""Fixed-step arena rules. No graphics or audio dependencies."""
from dataclasses import dataclass, field
from math import hypot, sin

WIDTH, HEIGHT = 480, 300
STEP = 1 / 120


@dataclass
class Hero:
    x: float = 240
    y: float = 211
    health: int = 100
    facing: int = 1
    cooldown: float = 0
    grace: float = 0
    stride: float = 0

    def walk(self, dx, dy, dt):
        scale = 108 * dt / max(1, hypot(dx, dy))
        if dx:
            self.facing = 1 if dx > 0 else -1
        self.x = min(WIDTH-16, max(16, self.x + dx * scale))
        self.y = min(HEIGHT-25, max(138, self.y + dy * scale))
        self.stride += dt * 15 if dx or dy else 0
        self.cooldown = max(0, self.cooldown - dt)
        self.grace = max(0, self.grace - dt)


@dataclass
class Monster:
    x: float
    y: float
    health: int = 1
    phase: float = 0
    hit: float = 0
    radius = 10

    def follow(self, hero, dt, clock):
        dx, dy = hero.x-self.x, hero.y-self.y
        distance = max(1, hypot(dx, dy))
        speed = 26 + 6 * sin(clock * 2 + self.phase)
        self.x += dx / distance * speed * dt
        self.y += dy / distance * speed * dt
        self.hit = max(0, self.hit-dt)


@dataclass
class Boss(Monster):
    health: int = 3
    radius = 17

    def follow(self, hero, dt, clock):
        super().follow(hero, dt * .74, clock)


@dataclass
class Bolt:
    x: float
    y: float
    vx: float
    vy: float = 0
    friendly: bool = True


@dataclass
class Arena:
    state: str = "menu"
    hero: Hero = field(default_factory=Hero)
    monsters: list = field(default_factory=lambda: [
        Monster(79, 172), Monster(403, 262, phase=2), Boss(364, 158)])
    bolts: list = field(default_factory=list)
    clock: float = 0
    enemy_timer: float = 2.1

    def new_game(self):
        self.__init__(state="game")

    def pause(self):
        if self.state in ("paused", "game"):
            self.state = "game" if self.state == "paused" else "paused"

    def step(self, dx=0, dy=0, attack=False, dt=STEP):
        if self.state != "game":
            return []
        events = []
        self.clock += dt
        player = self.hero
        player.walk(dx, dy, dt)
        if attack and not player.cooldown:
            self.bolts.append(Bolt(player.x+player.facing*8, player.y, 263*player.facing))
            player.cooldown = .24
            events.append(("shoot", player.x, player.y))
        self.enemy_timer -= dt
        for enemy in self.monsters:
            enemy.follow(player, dt, self.clock)
            if isinstance(enemy, Boss) and self.enemy_timer <= 0:
                ax, ay = player.x-enemy.x, player.y-enemy.y
                distance = max(1, hypot(ax, ay))
                self.bolts.append(Bolt(enemy.x, enemy.y, ax*83/distance, ay*83/distance, False))
                self.enemy_timer = 1.9
        alive = []
        for bolt in self.bolts:
            bolt.x += bolt.vx * dt
            bolt.y += bolt.vy * dt
            if not (0 < bolt.x < WIDTH and 122 < bolt.y < HEIGHT):
                continue
            if bolt.friendly:
                target = next((e for e in self.monsters if e.health and
                    hypot(bolt.x-e.x, bolt.y-e.y) < e.radius+3), None)
                if target:
                    target.health -= 1
                    target.hit = .12
                    events.append(("hit", target.x, target.y))
                    continue
            elif hypot(player.x-bolt.x, player.y-bolt.y) < 10:
                self.damage(events)
                continue
            alive.append(bolt)
        self.bolts = alive
        self.monsters = [e for e in self.monsters if e.health]
        for enemy in self.monsters:
            if hypot(player.x-enemy.x, player.y-enemy.y) < enemy.radius+6:
                self.damage(events)
        if player.health <= 0:
            self.state = "lost"
        elif not self.monsters:
            self.state = "won"
        return events

    def damage(self, events):
        if self.hero.grace <= 0:
            self.hero.health = max(0, self.hero.health-20)
            self.hero.grace = .85
            events.append(("hurt", self.hero.x, self.hero.y))
