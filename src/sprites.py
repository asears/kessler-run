import pygame
import random
from settings import WIDTH, HEIGHT, PLAYER_SPEED, DEBRIS_SPEED_MIN, DEBRIS_SPEED_MAX
from PIL import Image
from pathlib import Path

ASSETS_DIR = Path(__file__).parent / "assets"
IMAGES_DIR = ASSETS_DIR / "images"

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
