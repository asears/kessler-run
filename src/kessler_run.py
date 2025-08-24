import asyncio
import pygame
# from panda3d.core import WindowProperties, GraphicsPipe, GraphicsEngine, FrameBufferProperties
from direct.showbase.ShowBase import ShowBase
from settings import WIDTH, HEIGHT, TITLE, FPS
from sprites import Player, Debris, Star, Earth, Satellite, GreenScreenLCD, Asteroid, AbandonedShip
from audio import play_background_music, play_collision_sound, play_blastoff_sound

class PandaGame(ShowBase):
    def __init__(self, screen):
        # We don't want to open a new window.
        self.pygame_screen = screen
        ShowBase.__init__(self, windowType='none')

        # Open a new window, but tell it that we are going to draw into it externally.
        #      props = WindowProperties.getDefault()
        #     props.set_size(self.pygame_screen.get_width(), self.pygame_screen.get_height())
        self.makeDefaultPipe()
        #    self.openMainWindow(props=props, gsg=None, keepCamera=True)

        self.disableMouse()
        
        # Load a 3D model for the spaceship
        self.player_model = self.loader.loadModel("models/misc/sphere")
        self.player_model.reparentTo(self.render)
        self.player_model.setScale(0.1)
        self.player_model.setPos(0, 20, 0)

        # Load 3D models for satellites
        self.satellite_models = []
        for _ in range(5):
            model = self.loader.loadModel("models/misc/sphere")
            model.reparentTo(self.render)
            model.setScale(0.05)
            self.satellite_models.append(model)

class Game:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.running = True
        self.font_name = pygame.font.match_font('arial')
        self.score = 10000
        self.game_state = "TITLE" # Can be TITLE, PLAYING, GAME_OVER
        self.panda_app = PandaGame(self.screen)

    def new(self):
        self.all_sprites = pygame.sprite.Group()
        self.debris_group = pygame.sprite.Group()
        self.star_group = pygame.sprite.Group()
        self.earth_group = pygame.sprite.Group()
        self.satellite_group = pygame.sprite.Group()
        self.lcd_group = pygame.sprite.Group()
        self.collidables = pygame.sprite.Group()

        self.player = Player()
        self.all_sprites.add(self.player)
        
        self.earth = Earth()
        self.all_sprites.add(self.earth)
        self.earth_group.add(self.earth)

        for i in range(5):
            satellite = Satellite(self.earth.rect)
            self.all_sprites.add(satellite)
            self.satellite_group.add(satellite)
            # Link pygame sprite with panda3d model
            satellite.model = self.panda_app.satellite_models[i]

        for _ in range(10):
            debris = Debris()
            self.all_sprites.add(debris)
            self.debris_group.add(debris)
            self.collidables.add(debris)
        for _ in range(50):
            star = Star()
            self.all_sprites.add(star)
            self.star_group.add(star)
        
        for _ in range(3):
            asteroid = Asteroid()
            self.all_sprites.add(asteroid)
            self.collidables.add(asteroid)
        
        for _ in range(2):
            ship = AbandonedShip()
            self.all_sprites.add(ship)
            self.collidables.add(ship)

        self.lcd = GreenScreenLCD()
        self.all_sprites.add(self.lcd)
        self.lcd_group.add(self.lcd)
        self.lcd.new_message()

        play_background_music()
        self.panda_app.taskMgr.add(self.update_panda, "update_panda")
        asyncio.run(self.run())

    async def run(self):
        self.playing = True
        while self.playing:
            self.clock.tick(FPS)
            await self.events()
            self.update()
            self.draw()
            self.panda_app.taskMgr.step()

    def update_panda(self, task):
        # Update player model position
        player_pos = self.player.rect.center
        self.panda_app.player_model.setX((player_pos[0] - WIDTH / 2) / (WIDTH/2) * 10)
        self.panda_app.player_model.setZ((HEIGHT - player_pos[1]) / (HEIGHT/2) * 10)

        # Update satellite models position
        for satellite in self.satellite_group:
            if hasattr(satellite, 'model'):
                sat_pos = satellite.rect.center
                satellite.model.setX((sat_pos[0] - WIDTH / 2) / (WIDTH/2) * 10)
                satellite.model.setZ((HEIGHT - sat_pos[1]) / (HEIGHT/2) * 10)
        return task.cont

    def update(self):
        self.all_sprites.update()
        if self.game_state == "PLAYING":
            self.score += 1
        # Check for collisions between player and debris
        hits = pygame.sprite.spritecollide(self.player, self.collidables, False, pygame.sprite.collide_circle)
        if hits:
            # play_collision_sound()
            self.lcd.failure_message()
            self.score -= 1000
            if self.score <= 0:
                self.score = 0
                if self.game_state == "PLAYING":
                    self.game_state = "GAME_OVER"

        # Check for collisions between debris objects
        debris_list = list(self.debris_group)
        for i in range(len(debris_list)):
            for j in range(i + 1, len(debris_list)):
                debris1 = debris_list[i]
                debris2 = debris_list[j]
                if pygame.sprite.collide_circle(debris1, debris2):
                    # play_collision_sound()
                    if debris1.mass > 200 or debris2.mass > 200:
                        self.lcd.new_message()
                    # Elastic collision response
                    v1 = debris1.velocity
                    v2 = debris2.velocity
                    m1 = debris1.mass
                    m2 = debris2.mass
                    
                    # Vector from debris1 to debris2
                    collision_vector = debris2.rect.center - pygame.math.Vector2(debris1.rect.center)
                    distance = collision_vector.length()
                    
                    if distance == 0:
                        continue

                    # Normalize collision vector
                    collision_vector_norm = collision_vector.normalize()
                    
                    # Project velocities onto the collision vector
                    v1_proj = v1.dot(collision_vector_norm)
                    v2_proj = v2.dot(collision_vector_norm)
                    
                    # Calculate new velocities along the collision vector
                    new_v1_proj = (v1_proj * (m1 - m2) + 2 * m2 * v2_proj) / (m1 + m2)
                    new_v2_proj = (v2_proj * (m2 - m1) + 2 * m1 * v1_proj) / (m1 + m2)
                    
                    # Update velocities
                    debris1.velocity += (new_v1_proj - v1_proj) * collision_vector_norm
                    debris2.velocity += (new_v2_proj - v2_proj) * collision_vector_norm


    async def events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                if self.playing:
                    self.playing = False
                self.running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.playing:
                        self.playing = False
                    self.running = False
                if event.key == pygame.K_SPACE:
                    if self.game_state == "TITLE":
                        self.game_state = "PLAYING"
                        play_blastoff_sound()
                    elif self.game_state == "GAME_OVER":
                        self.new()

    def draw(self):
        self.screen.fill((10, 10, 40)) # Dark blue space color
        self.star_group.draw(self.screen)
        self.earth_group.draw(self.screen)
        self.satellite_group.draw(self.screen)
        self.all_sprites.draw(self.screen)
        if self.game_state == "TITLE":
            self.draw_text("Kessler Run", 48, (255, 255, 255), WIDTH / 2, HEIGHT / 4)
            self.draw_text("Press SPACE to Start", 22, (255, 255, 255), WIDTH / 2, HEIGHT * 3 / 4)
        elif self.game_state == "PLAYING":
            self.draw_text(f"Score: {self.score}", 22, (255, 255, 255), WIDTH / 2, 10)
        elif self.game_state == "GAME_OVER":
            self.draw_text("GAME OVER", 48, (255, 0, 0), WIDTH / 2, HEIGHT / 4)
            self.draw_text(f"Final Score: {self.score}", 22, (255, 255, 255), WIDTH / 2, HEIGHT / 2)
            self.draw_text("Press SPACE to Play Again", 22, (255, 255, 255), WIDTH / 2, HEIGHT * 3 / 4)

        self.lcd_group.draw(self.screen)
        pygame.display.flip()

    def draw_text(self, text, size, color, x, y):
        font = pygame.font.Font(self.font_name, size)
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        text_rect.midtop = (x, y)
        self.screen.blit(text_surface, text_rect)

if __name__ == '__main__':
    g = Game()
    g.new()
    pygame.quit()
