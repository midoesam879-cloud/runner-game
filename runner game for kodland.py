import pgzrun
import random
from pygame import Rect

WIDTH = 800
HEIGHT = 400
game_state = "menu"
sound_on = True

bg_layers = [
    {"x": 0, "speed": 1},
    {"x": 0, "speed": 2},
    {"x": 0, "speed": 4},
]

ground_x = [0, WIDTH]

difficulty = 1.0
DIFF_STEP = 0.0005

class Player:
    GROUND_Y = 290
    MAX_LIVES = 3
    INVINCIBLE = 90

    def __init__(self):
        self.reset()

    def reset(self):
        self.x = 100
        self.y = self.GROUND_Y
        self.vel_y = 0
        self.on_ground = True
        self.images = ["player_idle1", "player_idle2"]
        self.index = 0
        self.timer = 0
        self.lives = self.MAX_LIVES
        self.inv_timer = 0
        self.double_jump = False

    def update(self):
        self.timer += 1
        if self.timer % 10 == 0:
            self.index = (self.index + 1) % len(self.images)

        if self.inv_timer > 0:
            self.inv_timer -= 1

        self.vel_y += 0.6
        self.y += self.vel_y

        if self.y >= self.GROUND_Y:
            self.y = self.GROUND_Y
            self.vel_y = 0
            self.on_ground = True
            self.double_jump = False

    def jump(self):
        if self.on_ground:
            self._do_jump()
            self.on_ground = False
            self.double_jump = True
        elif self.double_jump:
            self._do_jump()
            self.double_jump = False

    def _do_jump(self):
        self.vel_y = -12
        if sound_on:
            try:
                sounds.jump.play()
            except:
                pass

    def hit(self):
        if self.inv_timer > 0:
            return False
        self.lives -= 1
        self.inv_timer = self.INVINCIBLE
        if sound_on:
            try:
                sounds.hit.play()
            except:
                pass
        return True

    def draw(self):
        if self.inv_timer > 0 and (self.inv_timer // 6) % 2 == 0:
            return
        screen.blit(self.images[self.index], (self.x, self.y))

    def get_rect(self):
        return Rect(self.x + 5, self.y + 5, 40, 45)

class Enemy:
    def __init__(self, x, base_speed):
        self.x = x
        self.y = 290
        self.base_speed = base_speed
        self.images = ["enemy1", "enemy2"]
        self.index = 0
        self.timer = 0

    def reset_x(self):
        self.x = WIDTH + random.randint(200, 500)

    def update(self):
        self.x -= self.base_speed * difficulty
        if self.x < -60:
            self.reset_x()

        self.timer += 1
        if self.timer % 8 == 0:
            self.index = (self.index + 1) % len(self.images)

    def draw(self):
        screen.blit(self.images[self.index], (self.x, self.y))

    def get_rect(self):
        return Rect(self.x + 5, self.y + 5, 40, 45)

class FlyingEnemy:
    FLY_Y = [180, 210, 240]

    def __init__(self, x):
        self.x = x
        self.y = random.choice(self.FLY_Y)
        self.base_speed = 5
        self.bob_timer = random.randint(0, 60)
        self.images = ["enemy1", "enemy2"]
        self.index = 0
        self.timer = 0

    def reset_x(self):
        self.x = WIDTH + random.randint(400, 700)
        self.y = random.choice(self.FLY_Y)

    def update(self):
        self.x -= self.base_speed * difficulty
        if self.x < -60:
            self.reset_x()

        self.bob_timer += 1
        import math
        self.draw_y = self.y + int(8 * math.sin(self.bob_timer * 0.05))

        self.timer += 1
        if self.timer % 6 == 0:
            self.index = (self.index + 1) % len(self.images)

    def draw(self):
        screen.blit(self.images[self.index], (self.x, self.draw_y))

    def get_rect(self):
        return Rect(self.x + 5, self.draw_y + 5, 40, 40)

class Coin:
    HEIGHTS = [200, 240, 270]

    def __init__(self):
        self.x = WIDTH + random.randint(300, 600)
        self.y = random.choice(self.HEIGHTS)
        self.active = True

    def reset(self):
        self.x = WIDTH + random.randint(300, 600)
        self.y = random.choice(self.HEIGHTS)
        self.active = True

    def update(self):
        if not self.active:
            return
        self.x -= 4 * difficulty
        if self.x < -20:
            self.reset()

    def draw(self):
        if not self.active:
            return
        screen.draw.filled_circle((int(self.x), int(self.y)), 10, "yellow")
        screen.draw.circle((int(self.x), int(self.y)), 10, "orange")

    def get_rect(self):
        return Rect(self.x - 10, self.y - 10, 20, 20)

player = Player()
enemies = [Enemy(700, 4), Enemy(1050, 5), Enemy(1400, 3)]
flyers = [FlyingEnemy(900), FlyingEnemy(1300)]
coins = [Coin(), Coin()]

score = 0
high_score = 0

start_btn = Rect(300, 150, 200, 50)
sound_btn = Rect(300, 220, 200, 50)
exit_btn = Rect(300, 290, 200, 50)
restart_btn = Rect(280, 260, 240, 55)
menu_btn = Rect(280, 330, 240, 55)

def draw_heart(x, y, filled=True):
    color = "red" if filled else (80, 80, 80)
    screen.draw.filled_circle((x, y), 8, color)
    screen.draw.filled_circle((x + 16, y), 8, color)
    points = [(x - 8, y + 4), (x + 8, y + 18), (x + 24, y + 4)]
    screen.draw.filled_polygon(points, color)

def reset_game():
    global score, difficulty
    score = 0
    difficulty = 1.0
    player.reset()

    for e in enemies:
        e.x = WIDTH + random.randint(200, 600)

    for f in flyers:
        f.x = WIDTH + random.randint(400, 800)

    for c in coins:
        c.reset()

    for layer in bg_layers:
        layer["x"] = 0

    ground_x[0] = 0
    ground_x[1] = WIDTH

def draw():
    screen.clear()
    screen.fill((135, 206, 235))

    if game_state == "menu":
        _draw_menu()
    elif game_state == "game":
        _draw_game()
    elif game_state == "gameover":
        _draw_gameover()

def _draw_menu():
    screen.draw.filled_rect(Rect(0, 0, WIDTH, HEIGHT), (100, 160, 220))
    screen.draw.text("RUNNER GAME", center=(400, 80), fontsize=56, color="white")

    _draw_btn(start_btn, "Start", (30, 120, 200))
    lbl = "Sound ON" if sound_on else "Sound OFF"
    _draw_btn(sound_btn, lbl, (30, 160, 80))
    _draw_btn(exit_btn, "Exit", (180, 40, 40))

def _draw_btn(rect, text, color):
    screen.draw.filled_rect(rect, color)
    screen.draw.rect(rect, "white")
    screen.draw.text(text, center=rect.center, fontsize=26, color="white")

def _draw_game():
    for c in coins:
        c.draw()

    for e in enemies:
        e.draw()

    for f in flyers:
        f.draw()

    player.draw()

    screen.draw.text(f"Score: {int(score)}", (10, 10), fontsize=28, color="white")

    for i in range(Player.MAX_LIVES):
        draw_heart(680 + i * 30, 12, filled=(i < player.lives))

def _draw_gameover():
    screen.draw.filled_rect(Rect(0, 0, WIDTH, HEIGHT), (30, 10, 10))
    screen.draw.text("GAME OVER", center=(400, 130), fontsize=72, color="red")

    screen.draw.text(f"Score: {int(score)}", center=(400, 200), fontsize=36, color="white")
    screen.draw.text(f"Best: {int(high_score)}", center=(400, 240), fontsize=30, color="white")

    _draw_btn(restart_btn, "Play Again", (30, 120, 200))
    _draw_btn(menu_btn, "Main Menu", (100, 100, 100))

def update():
    global game_state, score, difficulty, high_score

    if game_state != "game":
        return

    difficulty += DIFF_STEP

    player.update()

    for e in enemies:
        e.update()
        if player.get_rect().colliderect(e.get_rect()):
            if player.hit() and player.lives <= 0:
                high_score = max(high_score, score)
                game_state = "gameover"

    for f in flyers:
        f.update()
        if player.get_rect().colliderect(f.get_rect()):
            if player.hit() and player.lives <= 0:
                high_score = max(high_score, score)
                game_state = "gameover"

    for c in coins:
        c.update()
        if c.active and player.get_rect().colliderect(c.get_rect()):
            c.active = False
            score += 50

    score += 0.15 * difficulty

def on_mouse_down(pos):
    global game_state, sound_on

    if game_state == "menu":
        if start_btn.collidepoint(pos):
            reset_game()
            game_state = "game"

        elif sound_btn.collidepoint(pos):
            sound_on = not sound_on

        elif exit_btn.collidepoint(pos):
            exit()

    elif game_state == "gameover":
        if restart_btn.collidepoint(pos):
            reset_game()
            game_state = "game"

        elif menu_btn.collidepoint(pos):
            game_state = "menu"

def on_key_down(key):
    if key.name in ("SPACE", "UP", "W"):
        if game_state == "game":
            player.jump()
        elif game_state == "gameover":
            reset_game()
            game_state = "game"

pgzrun.go()