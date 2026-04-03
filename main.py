import sys
import pygame

pygame.init()


# SETTINGS
WIDTH, HEIGHT = 1280, 720
FPS = 60

GRAVITY = 0.4
PLAYER_SPEED = 5
JUMP_POWER = -12
MAX_HISTORY = 300

BG_COLOR = (20, 20, 20)


# ASSETS
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("PyTimeGame")

clock = pygame.time.Clock()

background_img = pygame.image.load("/Users/rad/Desktop/Проэкты Пит/PyTimeGame/assets/BackGround.png").convert()
background_img = pygame.transform.scale(background_img, (WIDTH, HEIGHT))

player_img = pygame.image.load("/Users/rad/Desktop/Проэкты Пит/PyTimeGame/assets/player.png").convert_alpha()
player_img = pygame.transform.scale(player_img, (32, 32))

platform_img = pygame.image.load("/Users/rad/Desktop/Проэкты Пит/PyTimeGame/assets/platform.png").convert_alpha()
platform_img = pygame.transform.scale(platform_img, (140, 24))



# TIME SYSTEM
class TimeSystem:
    def __init__(self, max_history=300):
        self.history = []
        self.rewinding = False
        self.max_history = max_history

    def record(self, obj):
        if self.rewinding:
            return

        self.history.append(obj.get_state())

        if len(self.history) > self.max_history:
            self.history.pop(0)

    def rewind(self, obj):
        if not self.history:
            return

        state = self.history.pop()
        obj.set_state(state)



# PLATFORM
class Platform:
    def __init__(self, x, y, width=140, height=24):
        self.image = pygame.transform.scale(platform_img, (width, height))
        self.rect = self.image.get_rect(topleft=(x, y))

    def draw(self, surface):
        surface.blit(self.image, self.rect)



# PLAYER
class Player:
    def __init__(self, x, y):
        self.image = player_img
        self.rect = self.image.get_rect(topleft=(x, y))

        self.pos_x = float(x)
        self.pos_y = float(y)

        self.vel_x = 0
        self.vel_y = 0

        self.on_ground = False

    def get_state(self):
        return {
            "x": self.pos_x,
            "y": self.pos_y,
            "vel_x": self.vel_x,
            "vel_y": self.vel_y,
            "on_ground": self.on_ground,
        }

    def set_state(self, state):
        self.pos_x = state["x"]
        self.pos_y = state["y"]
        self.vel_x = state["vel_x"]
        self.vel_y = state["vel_y"]
        self.on_ground = state["on_ground"]

        self.rect.x = int(self.pos_x)
        self.rect.y = int(self.pos_y)

    def handle_input(self, keys):
        self.vel_x = 0

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.vel_x = -PLAYER_SPEED
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.vel_x = PLAYER_SPEED

        if (keys[pygame.K_SPACE] or keys[pygame.K_w] or keys[pygame.K_UP]) and self.on_ground:
            self.vel_y = JUMP_POWER
            self.on_ground = False

    def update(self, platforms):
        self.vel_y += GRAVITY

        #  Horizontal movement 
        self.pos_x += self.vel_x
        self.rect.x = int(self.pos_x)

        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                if self.vel_x > 0:
                    self.rect.right = platform.rect.left
                elif self.vel_x < 0:
                    self.rect.left = platform.rect.right
                self.pos_x = self.rect.x

        #  Vertical movement 
        self.pos_y += self.vel_y
        self.rect.y = int(self.pos_y)

        self.on_ground = False
        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                if self.vel_y > 0:
                    self.rect.bottom = platform.rect.top
                    self.vel_y = 0
                    self.on_ground = True
                elif self.vel_y < 0:
                    self.rect.top = platform.rect.bottom
                    self.vel_y = 0

                self.pos_y = self.rect.y

    def draw(self, surface):
        surface.blit(self.image, self.rect)



# GAME
class Game:
    def __init__(self):
        self.running = True

        self.player = Player(100, 300)

        self.platforms = [
            Platform(0, 650, 500, 40),
            Platform(250, 500, 180, 24),
            Platform(550, 400, 180, 24),
            Platform(850, 320, 180, 24),
        ]

        self.time_system = TimeSystem(MAX_HISTORY)

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

    def update(self):
        keys = pygame.key.get_pressed()

        self.time_system.rewinding = keys[pygame.K_r]

        if self.time_system.rewinding:
            self.time_system.rewind(self.player)
        else:
            self.player.handle_input(keys)
            self.player.update(self.platforms)
            self.time_system.record(self.player)

    def draw_history_bar(self):
        bar_width = 220
        bar_height = 16
        x = 20
        y = 20

        pygame.draw.rect(screen, (60, 60, 60), (x, y, bar_width, bar_height), border_radius=4)

        fill = 0
        if self.time_system.max_history > 0:
            fill = int((len(self.time_system.history) / self.time_system.max_history) * bar_width)

        color = (80, 200, 255) if not self.time_system.rewinding else (180, 100, 255)
        pygame.draw.rect(screen, color, (x, y, fill, bar_height), border_radius=4)

    def draw(self):
        screen.fill(BG_COLOR)
        screen.blit(background_img, (0, 0))

        for platform in self.platforms:
            platform.draw(screen)

        self.player.draw(screen)
        self.draw_history_bar()

        pygame.display.flip()

    def run(self):
        while self.running:
            clock.tick(FPS)
            self.handle_events()
            self.update()
            self.draw()

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()