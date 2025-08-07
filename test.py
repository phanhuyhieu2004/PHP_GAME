import asyncio
import pygame
import random
import math
import numpy as np
import platform

pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Stardust Symphony")
clock = pygame.time.Clock()
FPS = 60

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
COLORS = [(255, 100, 100), (100, 100, 255), (255, 255, 100), (100, 255, 100), (255, 100, 255)]

BACKGROUND_IMAGE = pygame.image.load("assets/wallpapersden.com_starry-galaxy_5120x2880.jpg").convert()
BACKGROUND_IMAGE = pygame.transform.scale(BACKGROUND_IMAGE, (WIDTH, HEIGHT))
SPACESHIP_IMAGE = pygame.image.load("assets/—Pngtree—cartoon capsule_3370147.png").convert_alpha()
SPACESHIP_IMAGE = pygame.transform.scale(SPACESHIP_IMAGE, (90, 90))
STAR_IMAGE = pygame.image.load("assets/download-star-silhouette-orange-icon-png-735811696934096ugpfr7gzzd-removebg-preview.png").convert_alpha()
METEOR_IMAGE = pygame.image.load("assets/Thien-Thach-Bi-An.png").convert_alpha() if platform.system() != "Emscripten" else None
METEOR_IMAGE = pygame.transform.scale(METEOR_IMAGE, (40, 40)) if METEOR_IMAGE else None
pygame.mixer.init()
BACKGROUND_MUSIC = pygame.mixer.Sound("assets/background-music-224633.wav") if platform.system() != "Emscripten" else None
SHOOT_SOUND = pygame.mixer.Sound("assets/shoot-1-81135.wav") if platform.system() != "Emscripten" else None
EXPLOSION_SOUND = pygame.mixer.Sound("assets/explosion-42132.wav") if platform.system() != "Emscripten" else None
BACKGROUND_MUSIC.play(-1) if BACKGROUND_MUSIC else None

class BackgroundStar:
    def __init__(self):
        self.x = random.randint(0, WIDTH)
        self.y = random.randint(0, HEIGHT)
        self.size = random.uniform(0.5, 2.5)
        self.base_brightness = random.randint(100, 180)
        self.phase = random.uniform(0, math.pi * 2)
        self.speed = random.uniform(0.05, 0.3)

    def update(self, t):
        self.y += self.speed
        if self.y > HEIGHT:
            self.y = 0
            self.x = random.randint(0, WIDTH)
        brightness = self.base_brightness + 50 * math.sin(t + self.phase)
        color = (brightness, brightness, brightness)
        return color

    def draw(self, t):
        color = self.update(t)
        pygame.draw.circle(screen, color, (int(self.x), int(self.y)), int(self.size))

class Spaceship:
    def __init__(self):
        self.x = WIDTH // 2
        self.y = HEIGHT - 100
        self.radius = 45
        self.speed = 7
        self.image = SPACESHIP_IMAGE
        self.bullets = []
        self.bullet_cooldown = 0
        self.max_bullets = 5
        self.score = 0
        self.special_cooldown = 0
        self.special_mode = False
        self.special_timer = 0
        self.special_uses = 0
        self.last_boss_milestone = 0
        self.last_special_milestone = 0
        self.special_gain_timer = 0

    def move(self):
        keys = pygame.key.get_pressed()
        dx, dy = 0, 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]: dx -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]: dx += self.speed
        if keys[pygame.K_UP] or keys[pygame.K_w]: dy -= self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]: dy += self.speed
        self.x = max(self.radius, min(WIDTH - self.radius, self.x + dx))
        self.y = max(self.radius, min(HEIGHT - self.radius, self.y + dy))

    def shoot(self):
        if self.bullet_cooldown <= 0 and len(self.bullets) < self.max_bullets:
            positions = [self.x]
            if self.special_mode:
                positions = [self.x - 60, self.x, self.x + 60]
            for px in positions:
                bullet = Bullet(px, self.y)
                self.bullets.append(bullet)
            self.bullet_cooldown = 10
            SHOOT_SOUND.play() if SHOOT_SOUND else None

    def shoot_special(self):
        if not self.special_mode and self.special_uses > 0:
            self.special_mode = True
            self.special_timer = FPS * 30
            self.special_uses -= 1
            EXPLOSION_SOUND.play() if EXPLOSION_SOUND else None
        else:
            if self.special_uses <= 0:
                print(f"Cannot use special bullet! Uses left: {self.special_uses}")

    def update(self):
        if self.bullet_cooldown > 0:
            self.bullet_cooldown -= 1
        self.bullets = [b for b in self.bullets if b.active]
        current_special_milestone = self.score // 50 * 50
        if current_special_milestone > self.last_special_milestone:
            self.special_uses += 1
            self.last_special_milestone = current_special_milestone
            self.special_gain_timer = FPS * 2
        if self.special_mode:
            self.special_timer -= 1
            if self.special_timer <= 0:
                self.special_mode = False
        if self.special_gain_timer > 0:
            self.special_gain_timer -= 1

    def draw(self):
        screen.blit(self.image, (int(self.x) - self.radius, int(self.y) - self.radius))
        if self.special_mode:
            for offset in [-60, 60]:
                screen.blit(self.image, (int(self.x + offset) - self.radius, int(self.y) - self.radius))

class Bullet:
    def __init__(self, x, y, dx=0, dy=-1):
        self.x = x
        self.y = y
        self.dx = dx
        self.dy = dy
        self.speed = 14
        self.width = 3
        self.height = 12
        self.active = True

    def update(self):
        self.x += self.dx * self.speed
        self.y += self.dy * self.speed
        if not (0 <= self.x <= WIDTH and 0 <= self.y <= HEIGHT):
            self.active = False

    def draw(self):
        rect = pygame.Rect(int(self.x - self.width // 2), int(self.y - self.height), self.width, self.height)
        pygame.draw.rect(screen, (255, 100, 255), rect, border_radius=2)

class Star:
    def __init__(self, big=False):
        self.big = big
        self.hp = 5 if big else 1
        self.size = 60 if big else 24
        self.image = pygame.transform.scale(STAR_IMAGE, (self.size, self.size))
        self.x = random.randint(0, WIDTH - self.size)
        self.y = random.randint(-300, -100)
        self.speed = random.uniform(2.5, 4) if big else random.uniform(3, 5)
        self.radius = self.size // 2
        self.angle = 0
        self.rotation_cooldown = random.randint(100, 200)
        self.color = random.choice(COLORS)

    def update(self):
        self.y += self.speed
        self.rotation_cooldown -= 1
        if self.rotation_cooldown <= 0:
            self.angle += random.uniform(-10, 10)
            self.rotation_cooldown = random.randint(100, 200)
        return self.y < HEIGHT + self.radius

    def draw(self):
        rotated = pygame.transform.rotate(self.image, self.angle)
        rect = rotated.get_rect(center=(int(self.x), int(self.y)))
        screen.blit(rotated, rect)

    def is_hit(self):
        self.hp -= 1
        return self.hp <= 0

class Meteor:
    def __init__(self):
        self.x = random.randint(0, WIDTH - 40)
        self.y = random.randint(-400, -200)
        self.speed = random.uniform(4, 6)
        self.image = METEOR_IMAGE if METEOR_IMAGE else pygame.Surface((40, 40))
        self.radius = 20

    def update(self):
        self.y += self.speed
        return self.y < HEIGHT + self.radius

    def draw(self):
        if METEOR_IMAGE:
            screen.blit(self.image, (int(self.x), int(self.y)))
        else:
            pygame.draw.rect(screen, (150, 75, 0), (int(self.x), int(self.y), 40, 40))

def draw_background():
    screen.blit(BACKGROUND_IMAGE, (0, 0))
    current_time = pygame.time.get_ticks() / 1000
    for star in background_stars:
        star.draw(current_time)

class Boss:
    def __init__(self):
        self.x = random.randint(0, WIDTH - 100)
        self.y = random.randint(-500, -200)
        self.radius = 50
        self.hp = 5
        self.speed = random.uniform(2, 4)
        self.flash_timer = 0
        self.active = False
        self.explosion_timer = 0
        self.image = pygame.image.load("assets/png-clipart-alien-isolation-predator-extraterrestrial-life-extraterrestrials-in-fiction-others-fictional-character-extraterrestrial-life-Photoroom.png").convert_alpha() if platform.system() != "Emscripten" else pygame.Surface((100, 100))
        self.image = pygame.transform.scale(self.image, (100, 100))
        self.image.fill((150, 50, 50)) if platform.system() == "Emscripten" else None

    def update(self):
        if self.active:
            self.y += self.speed
            if self.y > HEIGHT + self.radius:
                self.active = False
            if self.explosion_timer > 0:
                self.explosion_timer -= 1
            if self.flash_timer > 0:
                self.flash_timer -= 1
        return self.active and self.hp > 0

    def draw(self):
        if self.active:
            if self.explosion_timer > 0:
                screen.fill(WHITE, (int(self.x - self.radius), int(self.y - self.radius), 100, 100))
            elif self.flash_timer > 0 and self.flash_timer % 10 < 5:
                screen.fill(WHITE, (int(self.x - self.radius), int(self.y - self.radius), 100, 100))
            screen.blit(self.image, (int(self.x - self.radius), int(self.y - self.radius)))

    def hit(self):
        if self.active:
            self.hp -= 1
            self.flash_timer = 30
            if self.hp <= 2:
                self.explosion_timer = 15
                EXPLOSION_SOUND.play() if EXPLOSION_SOUND else None
            return self.hp <= 0

spaceship = Spaceship()
stars = []
meteors = []
wave_timer = 0
font = pygame.font.SysFont("arial", 24)
background_stars = [BackgroundStar() for _ in range(120)]
boss = Boss()

async def update_loop():
    global stars, meteors, wave_timer, spaceship, boss
    running = True
    game_over = False
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    spaceship.shoot()
                if event.key == pygame.K_s:
                    spaceship.shoot_special()

        if not game_over:
            spaceship.move()
            spaceship.update()

            current_milestone = spaceship.score // 100 * 100
            if current_milestone >= 100 and current_milestone > spaceship.last_boss_milestone and not boss.active:
                boss = Boss()
                boss.active = True
                spaceship.last_boss_milestone = current_milestone

            for bullet in spaceship.bullets:
                bullet.update()
                for star in stars[:]:
                    dist = math.hypot(bullet.x - star.x, bullet.y - star.y)
                    if dist < star.radius:
                        if star.is_hit():
                            stars.remove(star)
                            spaceship.score += 10 if star.big else 1
                        bullet.active = False
                for meteor in meteors[:]:
                    dist = math.hypot(bullet.x - meteor.x - 20, bullet.y - meteor.y - 20)
                    if dist < meteor.radius:
                        meteors.remove(meteor)
                        spaceship.score -= 1
                        bullet.active = False
                if boss.active:
                    dist = math.hypot(bullet.x - boss.x, bullet.y - boss.y)
                    if dist < boss.radius:
                        if boss.hit():
                            spaceship.score += 20
                            boss.active = False
                        bullet.active = False

            if boss.active:
                dist = math.hypot(spaceship.x - boss.x, spaceship.y - boss.y)
                if dist < boss.radius + spaceship.radius:
                    game_over = True

            stars = [s for s in stars if s.update()]
            meteors = [m for m in meteors if m.update()]
            if boss.active:
                boss.update()
            if random.random() < 0.02:
                meteors.append(Meteor())

            wave_timer += 1
            if wave_timer >= 120:
                for _ in range(10):
                    stars.append(Star())
                stars.append(Star(big=True))
                wave_timer = 0

            # Vẽ
            draw_background()
            spaceship.draw()
            for bullet in spaceship.bullets:
                bullet.draw()
            for star in stars:
                star.draw()
            for meteor in meteors:
                meteor.draw()
            if boss.active:
                boss.draw()

            text = font.render(f"Score: {spaceship.score}", True, WHITE)
            screen.blit(text, (10, 50))
            special_text = font.render(f"Special Uses: {spaceship.special_uses}", True, WHITE)
            screen.blit(special_text, (10, 80))
            if spaceship.special_gain_timer > 0:
                gain_text = font.render("Special Use Gained!", True, (255, 200, 100))
                screen.blit(gain_text, (WIDTH // 2 - 100, HEIGHT // 2))

            if spaceship.special_mode:
                text2 = font.render(f"TRIPLE MODE: {spaceship.special_timer // FPS}s", True, (255, 200, 100))
                screen.blit(text2, (WIDTH - 250, 10))

            if game_over:
                game_over_text = font.render("Game Over! Press R to Restart", True, WHITE)
                screen.blit(game_over_text, (WIDTH // 2 - 150, HEIGHT // 2))
                keys = pygame.key.get_pressed()
                if keys[pygame.K_r]:
                    spaceship = Spaceship()
                    stars = []
                    meteors = []
                    wave_timer = 0
                    boss = Boss()
                    game_over = False
        else:
            keys = pygame.key.get_pressed()
            if keys[pygame.K_r]:
                spaceship = Spaceship()
                stars = []
                meteors = []
                wave_timer = 0
                boss = Boss()
                game_over = False

        pygame.display.flip()
        await asyncio.sleep(1.0 / FPS)

if platform.system() == "Emscripten":
    asyncio.ensure_future(update_loop())
else:
    if __name__ == "__main__":
        asyncio.run(update_loop())