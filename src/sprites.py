import pygame
import random
from settings import WIDTH, HEIGHT, PLAYER_SPEED, DEBRIS_SPEED_MIN, DEBRIS_SPEED_MAX
from PIL import Image, ImageDraw
from pathlib import Path
import math
from typing import Tuple

ASSETS_DIR = Path(__file__).parent / "assets"
IMAGES_DIR = ASSETS_DIR / "images"
NASA_TXT = ASSETS_DIR / "nasa.txt"
FAILURE_TXT = ASSETS_DIR / "failure.txt"

def create_debris_image(size: int) -> pygame.Surface:
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # Draw a more detailed debris shape
    radius = size // 2
    center = (radius, radius)
    
    # Create an irregular polygon for the debris
    points = []
    num_points = 8
    for i in range(num_points):
        angle = 2 * math.pi * i / num_points
        r = radius * random.uniform(0.7, 1.0)
        x = center[0] + r * math.cos(angle)
        y = center[1] + r * math.sin(angle)
        points.append((x, y))
    
    # Draw the debris shape
    draw.polygon(points, fill=(128, 128, 128, 255))
    
    # Add some surface details
    for _ in range(3):
        x1 = random.randint(size//4, 3*size//4)
        y1 = random.randint(size//4, 3*size//4)
        x2 = x1 + random.randint(-size//4, size//4)
        y2 = y1 + random.randint(-size//4, size//4)
        draw.line([(x1, y1), (x2, y2)], fill=(100, 100, 100, 255))
    
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    image_path = IMAGES_DIR / f"debris_{size}.png"
    img.save(image_path)
    return pygame.image.load(image_path).convert_alpha()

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
        # Make Earth a more reasonable size
        self.size = int(WIDTH * 1.2)
        self.image = pygame.Surface((self.size, self.size)).convert_alpha()
        self.image.fill((0,0,0,0))
        
        # Create lens flare effect
        flare_surface = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        flare_center = (int(self.size/2), int(self.size/4))  # Position flare above Earth
        for i in range(30):
            alpha = int(100 * (1 - i/30))
            radius = i * 3
            pygame.draw.circle(flare_surface, (255, 255, 220, alpha), flare_center, radius)
        self.image.blit(flare_surface, (0,0))
        
        # Draw atmosphere glow with more subtle gradients
        for i in range(30):
            alpha = int(180 * (1 - (i/30)**2))  # Quadratic falloff for smoother gradient
            atmosphere = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
            radius = int(self.size/2) + i*2
            glow_color = (
                100 + int(50 * (1-i/30)),  # More blue at edge
                150 + int(50 * (1-i/30)),  # More intense near Earth
                255,
                alpha
            )
            pygame.draw.circle(atmosphere, glow_color,
                             (int(self.size/2), int(self.size/2)), radius)
            self.image.blit(atmosphere, (0,0))

        # Draw base Earth sphere with slight color variation
        earth_radius = int(self.size/2)
        base_color = (0, 100, 255)
        
        # Create a slightly darker edge for 3D effect
        for r in range(earth_radius, 0, -1):
            # Calculate darkness factor, clamped between 0 and 1
            darkness = max(0.0, min(1.0, 1.0 - (earth_radius - r) / (earth_radius * 0.2)))
            color = (
                max(0, min(255, int(base_color[0] * darkness))),
                max(0, min(255, int(base_color[1] * darkness))),
                max(0, min(255, int(base_color[2] * darkness)))
            )
            pygame.draw.circle(self.image, color,
                             (int(self.size/2), int(self.size/2)), r)

        # Draw continents
        continents = [
            # North America
            [(0.2, 0.2), (0.4, 0.2), (0.45, 0.4), (0.3, 0.5), (0.2, 0.4)],
            # South America
            [(0.3, 0.5), (0.4, 0.5), (0.35, 0.7), (0.25, 0.7)],
            # Europe
            [(0.5, 0.2), (0.6, 0.2), (0.55, 0.4), (0.45, 0.35)],
            # Africa
            [(0.45, 0.35), (0.6, 0.3), (0.6, 0.6), (0.5, 0.7), (0.4, 0.5)],
            # Asia
            [(0.6, 0.2), (0.8, 0.2), (0.8, 0.5), (0.6, 0.5)]
        ]

        for continent in continents:
            points = [(int(x * self.size), int(y * self.size)) for x, y in continent]
            pygame.draw.polygon(self.image, (34, 139, 34), points)  # Forest green

        # Draw more detailed cloud layers
        self.clouds = []
        # Create multiple cloud layers with different characteristics
        cloud_configs = [
            (30, 30, earth_radius//10, earth_radius//5, 0.3),  # (count, alpha, min_size, max_size, speed)
            (20, 40, earth_radius//8, earth_radius//3, 0.2),
            (15, 50, earth_radius//6, earth_radius//2, 0.1)
        ]
        
        for count, base_alpha, min_size, max_size, speed in cloud_configs:
            cloud = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
            
            for _ in range(count):
                x = random.randint(0, self.size)
                y = random.randint(0, self.size)
                base_size = random.randint(min_size, max_size)
                
                # Create a more natural cloud shape with multiple overlapping circles
                for i in range(3):
                    offset_x = random.randint(-base_size//4, base_size//4)
                    offset_y = random.randint(-base_size//4, base_size//4)
                    size = int(base_size * random.uniform(0.7, 1.0))
                    alpha = max(10, min(255, base_alpha + random.randint(-10, 10)))  # Clamp between 10 and 255
                    pygame.draw.circle(cloud, (255, 255, 255, alpha), 
                                    (x + offset_x, y + offset_y), size)
                
            self.clouds.append({
                "surface": cloud,
                "offset": random.uniform(0, self.size),
                "speed": speed
            })

        # Position Earth lower to show more curvature
        self.rect = self.image.get_rect(center=(WIDTH / 2, HEIGHT + self.size * 0.4))
        self.base_image = self.image.copy()
        # Cloud movement will now use individual speeds per layer

    def update(self, *args, **kwargs):
        self.image = self.base_image.copy()
        
        # Animate clouds with individual speeds
        for cloud in self.clouds:
            # Update offset using cloud's specific speed
            cloud["offset"] = (cloud["offset"] + cloud["speed"]) % self.size
            offset_surface = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
            # Create continuous cloud movement
            offset_surface.blit(cloud["surface"], (-cloud["offset"], 0))
            offset_surface.blit(cloud["surface"], (self.size - cloud["offset"], 0))
            # Apply the cloud layer
            self.image.blit(offset_surface, (0, 0))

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
    size = 48  # Larger size for more detail
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    # Colors
    hull_color = (220, 220, 240, 255)  # Metallic white
    engine_color = (180, 180, 200, 255)  # Slightly darker for engines
    thruster_color = (255, 140, 0, 255)  # Orange for thrusters
    detail_color = (100, 100, 120, 255)  # Dark gray for details
    window_color = (0, 200, 255, 255)  # Blue tint for windows

    # Main hull shape inspired by Syd Mead
    hull_points = [
        (24, 5),   # Nose
        (36, 30),  # Right rear
        (32, 35),  # Right engine
        (28, 33),  # Right inner
        (20, 33),  # Left inner
        (16, 35),  # Left engine
        (12, 30),  # Left rear
    ]
    
    # Draw main hull
    draw.polygon(hull_points, fill=hull_color)
    
    # Add engine section
    draw.rectangle([(16, 33), (32, 38)], fill=engine_color)
    
    # Add thrusters
    draw.rectangle([(18, 35), (22, 40)], fill=thruster_color)
    draw.rectangle([(26, 35), (30, 40)], fill=thruster_color)
    
    # Add cockpit window
    draw.ellipse([(22, 12), (26, 18)], fill=window_color)
    
    # Add detail lines
    draw.line([(15, 30), (33, 30)], fill=detail_color, width=1)
    draw.line([(18, 25), (30, 25)], fill=detail_color, width=1)
    
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    image_path = IMAGES_DIR / "spaceship.png"
    img.save(image_path)
    return pygame.image.load(image_path).convert_alpha()

def point_in_polygon(x, y, points):
    n = len(points)
    inside = False
    p1x, p1y = points[0]
    for i in range(n + 1):
        p2x, p2y = points[i % n]
        if y > min(p1y, p2y):
            if y <= max(p1y, p2y):
                if x <= max(p1x, p2x):
                    if p1y != p2y:
                        xinters = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                    if p1x == p2x or x <= xinters:
                        inside = not inside
        p1x, p1y = p2x, p2y
    return inside

def draw_line(pixels, x1, y1, x2, y2, color):
    dx = abs(x2 - x1)
    dy = abs(y2 - y1)
    x, y = x1, y1
    sx = 1 if x2 > x1 else -1
    sy = 1 if y2 > y1 else -1

    if dx > dy:
        err = dx / 2.0
        while x != x2:
            pixels[x, y] = color
            err -= dy
            if err < 0:
                y += sy
                err += dx
            x += sx
    else:
        err = dy / 2.0
        while y != y2:
            pixels[x, y] = color
            err -= dx
            if err < 0:
                x += sx
                err += dy
            y += sy
    pixels[x, y] = color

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
        self.mass = self.size * 10  # Mass is proportional to size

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
        self.scroll_speed = 150  # milliseconds per character
        self.pause_duration = 3000  # Pause for 3 seconds when text is fully displayed
        self.char_index = 0
        self.flashing = False
        self.flash_color: Tuple[int, int, int] = (255, 0, 0)
        self.flash_timer = 0
        self.pause_timer = 0
        self.paused = False

    def load_phrases(self, file_path):
        with open(file_path, "r") as f:
            return [line.strip() for line in f.readlines()]

    def new_message(self):
        self.current_phrase = random.choice(self.phrases)
        self.char_index = 0
        self.paused = False

    def failure_message(self):
        self.current_phrase = random.choice(self.failure_phrases)
        self.char_index = len(self.current_phrase)
        self.flashing = True
        self.flash_timer = pygame.time.get_ticks()
        self.paused = False

    def update(self, *args, **kwargs):
        now = pygame.time.get_ticks()

        if self.flashing:
            if now - self.flash_timer < 2000:  # Flash for 2 seconds
                if (now // 200) % 2 == 0:
                    self.flash_color = (255, 0, 0)  # Red
                else:
                    self.flash_color = (255, 255, 0)  # Yellow
                self.image.fill(self.flash_color)
            else:
                self.flashing = False
                self.new_message()
        else:
            if not self.paused:
                if now - self.last_update > self.scroll_speed:
                    self.last_update = now
                    if self.char_index < len(self.current_phrase):
                        self.char_index += 1
                        if self.char_index == len(self.current_phrase):
                            self.pause_timer = now
                            self.paused = True
            else:
                if now - self.pause_timer > self.pause_duration:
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