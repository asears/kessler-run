import pygame
import random
from settings import WIDTH, HEIGHT, PLAYER_SPEED, DEBRIS_SPEED_MIN, DEBRIS_SPEED_MAX
from PIL import Image
from pathlib import Path
import math
from typing import Tuple

ASSETS_DIR = Path(__file__).parent / "assets"
IMAGES_DIR = ASSETS_DIR / "images"
NASA_TXT = ASSETS_DIR / "nasa.txt"
FAILURE_TXT = ASSETS_DIR / "failure.txt"

class Star(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((random.randint(1, 3), random.randint(1, 3)))
        self.image.fill((random.randint(100, 255), random.randint(100, 255), random.randint(100, 255)))
        self.rect = self.image.get_rect()
        self.rect.x = random.randrange(WIDTH)
        self.rect.y = random.randrange(HEIGHT)
        self.speed = random.randint(1, 3)

    def update(self, *args, **kwargs):
        self.rect.y += self.speed
        if self.rect.top > HEIGHT:
            self.rect.x = random.randrange(WIDTH)
            self.rect.y = random.randrange(-10, -1)
            self.speed = random.randint(1, 3)

class Earth(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((WIDTH * 1.5, WIDTH * 1.5)).convert_alpha()
        self.image.fill((0,0,0,0))
        pygame.draw.circle(self.image, (0, 100, 255), (int(WIDTH * 0.75), int(WIDTH * 0.75)), int(WIDTH * 0.75))
        self.rect = self.image.get_rect(center=(WIDTH / 2, HEIGHT + WIDTH * 0.6))

class Satellite(pygame.sprite.Sprite):
    def __init__(self, earth_rect):
        super().__init__()
        self.image = pygame.Surface((16, 16)).convert_alpha()
        self.image.fill((200, 200, 200))
        self.rect = self.image.get_rect()
        self.earth_rect = earth_rect
        self.angle = random.uniform(0, 360)
        self.distance = random.uniform(WIDTH * 0.6, WIDTH * 0.7)
        self.speed = random.uniform(0.5, 1.5)

    def update(self, *args, **kwargs):
        self.angle += self.speed
        self.rect.centerx = self.earth_rect.centerx + self.distance * math.cos(math.radians(self.angle))
        self.rect.centery = self.earth_rect.centery + self.distance * math.sin(math.radians(self.angle))

def create_spaceship_image():
    img = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
    pixels = img.load()
    if pixels:
        # Simple triangle for spaceship
        for x in range(16):
            for y in range(x + 1):
                pixels[15 - x + y, x] = (255, 255, 255, 255)
    
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    image_path = IMAGES_DIR / "spaceship.png"
    img.save(image_path)
    return pygame.image.load(image_path).convert_alpha()

def create_debris_image(size):
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    pixels = img.load()
    if pixels:
        # Simple circle for debris
        for x in range(size):
            for y in range(size):
                if (x - size/2)**2 + (y - size/2)**2 < (size/2)**2:
                    pixels[x, y] = (128, 128, 128, 255)
    
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    image_path = IMAGES_DIR / f"debris_{size}.png"
    img.save(image_path)
    return pygame.image.load(image_path).convert_alpha()

class Asteroid(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.size = random.randint(10, 30)
        self.image = pygame.Surface((self.size, self.size)).convert_alpha()
        self.image.fill((0,0,0,0))
        pygame.draw.polygon(self.image, (139, 69, 19), 
                            [(random.randint(0, self.size), random.randint(0, self.size)) for _ in range(7)])
        self.rect = self.image.get_rect()
        self.radius = int(self.rect.width * .85 / 2)
        self.rect.x = random.randrange(WIDTH - self.rect.width)
        self.rect.y = random.randrange(-100, -40)
        self.velocity = pygame.math.Vector2(random.uniform(-2, 2), random.uniform(1, 3))
        self.mass = self.size * 15

    def update(self, *args, **kwargs):
        self.rect.move_ip(self.velocity)
        if self.rect.top > HEIGHT + 10 or self.rect.left < -25 or self.rect.right > WIDTH + 20:
            self.rect.x = random.randrange(WIDTH - self.rect.width)
            self.rect.y = random.randrange(-100, -40)
            self.velocity = pygame.math.Vector2(random.uniform(-2, 2), random.uniform(1, 3))

class AbandonedShip(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.transform.rotate(create_spaceship_image(), random.randint(0, 360))
        self.image.set_alpha(128)
        self.rect = self.image.get_rect()
        self.radius = int(self.rect.width * .85 / 2)
        self.rect.x = random.randrange(WIDTH - self.rect.width)
        self.rect.y = random.randrange(-200, -50)
        self.velocity = pygame.math.Vector2(random.uniform(-1, 1), random.uniform(1, 2))
        self.mass = 100

    def update(self, *args, **kwargs):
        self.rect.move_ip(self.velocity)
        if self.rect.top > HEIGHT + 10 or self.rect.left < -25 or self.rect.right > WIDTH + 20:
            self.rect.x = random.randrange(WIDTH - self.rect.width)
            self.rect.y = random.randrange(-200, -50)
            self.velocity = pygame.math.Vector2(random.uniform(-1, 1), random.uniform(1, 2))

class GreenScreenLCD(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((WIDTH, 80))
        self.image.fill((0, 255, 0))
        self.rect = self.image.get_rect(bottomleft=(0, HEIGHT))
        self.font = pygame.font.Font(pygame.font.match_font('monospace'), 16)
        self.phrases = self.load_phrases(NASA_TXT)
        self.failure_phrases = self.load_phrases(FAILURE_TXT)
        self.current_phrase = ""
        self.text_surface = self.font.render("", True, (0, 0, 0))
        self.last_update = pygame.time.get_ticks()
        self.scroll_speed = 150 # milliseconds per character
        self.char_index = 0
        self.flashing = False
        self.flash_color: Tuple[int, int, int] = (255, 0, 0)
        self.flash_timer = 0

    def load_phrases(self, file_path):
        with open(file_path, "r") as f:
            return [line.strip() for line in f.readlines()]

    def new_message(self):
        self.current_phrase = random.choice(self.phrases)
        self.char_index = 0

    def failure_message(self):
        self.current_phrase = random.choice(self.failure_phrases)
        self.char_index = len(self.current_phrase)
        self.flashing = True
        self.flash_timer = pygame.time.get_ticks()

    def update(self, *args, **kwargs):
        now = pygame.time.get_ticks()

        if self.flashing:
            if now - self.flash_timer < 2000: # Flash for 2 seconds
                if (now // 200) % 2 == 0:
                    self.flash_color = (255, 0, 0) # Red
                else:
                    self.flash_color = (255, 255, 0) # Yellow
                self.image.fill(self.flash_color)
            else:
                self.flashing = False
                self.new_message()
        else:
            if now - self.last_update > self.scroll_speed:
                self.last_update = now
                if self.char_index < len(self.current_phrase):
                    self.char_index += 1
                else:
                    self.new_message()
            self.image.fill((20, 100, 20))

        text = self.current_phrase[:self.char_index]
        self.text_surface = self.font.render(text, True, (0, 255, 0) if not self.flashing else (0,0,0))
        self.image.blit(self.text_surface, (10, 10))

class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = create_spaceship_image()
        self.rect = self.image.get_rect()
        self.radius = int(self.rect.width * .85 / 2)
        self.rect.center = (int(WIDTH / 2), HEIGHT - 50)
        self.velocity = pygame.math.Vector2(0, 0)

    def update(self, *args, **kwargs):
        keys = pygame.key.get_pressed()
        self.velocity.x = 0
        self.velocity.y = 0
        if keys[pygame.K_LEFT]:
            self.velocity.x = -PLAYER_SPEED
        if keys[pygame.K_RIGHT]:
            self.velocity.x = PLAYER_SPEED
        if keys[pygame.K_UP]:
            self.velocity.y = -PLAYER_SPEED
        if keys[pygame.K_DOWN]:
            self.velocity.y = PLAYER_SPEED
        
        self.rect.move_ip(self.velocity)

        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > WIDTH:
            self.rect.right = WIDTH
        if self.rect.top < 0:
            self.rect.top = 0
        if self.rect.bottom > HEIGHT:
            self.rect.bottom = HEIGHT

class Debris(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.size = random.randint(8, 24)
        self.image = create_debris_image(self.size)
        self.rect = self.image.get_rect()
        self.radius = int(self.rect.width * .85 / 2)
        self.rect.x = random.randrange(WIDTH - self.rect.width)
        self.rect.y = random.randrange(-100, -40)
        self.velocity = pygame.math.Vector2(random.uniform(-DEBRIS_SPEED_MAX, DEBRIS_SPEED_MAX), 
                                           random.uniform(DEBRIS_SPEED_MIN, DEBRIS_SPEED_MAX))
        self.mass = self.size * 10 # Mass is proportional to size

    def update(self, *args, **kwargs):
        self.rect.move_ip(self.velocity)
        if self.rect.top > HEIGHT + 10 or self.rect.left < -25 or self.rect.right > WIDTH + 20:
            self.rect.x = random.randrange(WIDTH - self.rect.width)
            self.rect.y = random.randrange(-100, -40)
            self.velocity = pygame.math.Vector2(random.uniform(-3, 3), random.uniform(1, 4))
        
        # Bounce off walls
        if self.rect.left < 0 or self.rect.right > WIDTH:
            self.velocity.x = -self.velocity.x
        if self.rect.top < 0 or self.rect.bottom > HEIGHT:
            self.velocity.y = -self.velocity.y
