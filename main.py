import pygame, sys
from pygame.locals import *
import random, time

pygame.init()
pygame.mixer.init()

FPS = 60
FramePerSec = pygame.time.Clock()

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY  = (128, 128, 128)

SCREEN_WIDTH = 400
SCREEN_HEIGHT = 600
SPEED = 5
ENEMY_SPEED = 5       # отдельная скорость врага
SCORE = 0
COIN_SCORE = 0

# Каждые N монет враг ускоряется
COINS_TO_SPEED_UP = 5

font_small = pygame.font.SysFont("Verdana", 20)
font_big = pygame.font.SysFont("Verdana", 60)

DISPLAYSURF = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Racer Game")

CAR_W = 160
CAR_H = 180

# Звуки
pygame.mixer.music.load("background.wav")
pygame.mixer.music.play(-1)
crash_sound = pygame.mixer.Sound("crash.wav")

# Типы монет: (вес_очков, цвет, цвет_обводки)
COIN_TYPES = [
    {"weight": 1, "color": (255, 255,   0), "border": (180, 180,   0)},  # жёлтая  — 1 очко
    {"weight": 2, "color": (192, 192, 192), "border": (120, 120, 120)},  # серебро — 2 очка
    {"weight": 5, "color": (255, 165,   0), "border": (180,  90,   0)},  # золото  — 5 очков
]


class Enemy(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.transform.scale(
            pygame.image.load("enemy_car.png").convert_alpha(), (CAR_W, CAR_H))
        self.rect = self.image.get_rect()
        self.mask = pygame.mask.from_surface(self.image)
        self.spawn()

    def spawn(self):
        self.rect.center = (random.choice([66, 200, 334]), -CAR_H)

    def move(self):
        global SCORE
        self.rect.move_ip(0, ENEMY_SPEED)
        if self.rect.top > SCREEN_HEIGHT:
            SCORE += 1
            self.spawn()


class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.transform.scale(
            pygame.image.load("player_car.png").convert_alpha(), (CAR_W, CAR_H))
        self.rect = self.image.get_rect()
        self.rect.center = (200, 480)
        self.mask = pygame.mask.from_surface(self.image)

    def move(self):
        keys = pygame.key.get_pressed()
        if self.rect.left > 0 and keys[K_LEFT]:
            self.rect.move_ip(-10, 0)
        if self.rect.right < SCREEN_WIDTH and keys[K_RIGHT]:
            self.rect.move_ip(10, 0)


class Coin(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.coin_type = random.choice(COIN_TYPES)
        self.value = self.coin_type["weight"]

        # Размер монеты зависит от веса
        size = 30 + self.value * 4
        self.image = pygame.Surface((size, size), pygame.SRCALPHA)
        r = size // 2
        pygame.draw.circle(self.image, self.coin_type["color"], (r, r), r)
        pygame.draw.circle(self.image, self.coin_type["border"], (r, r), r, 3)

        # Подпись веса на монете
        label = pygame.font.SysFont("Verdana", r - 2, bold=True)
        txt = label.render(str(self.value), True, BLACK)
        self.image.blit(txt, txt.get_rect(center=(r, r)))

        self.rect = self.image.get_rect()
        self.active = False
        self.spawn()

    def spawn(self):
        self.active = False
        # Выбираем новый тип при каждом спавне
        self.coin_type = random.choice(COIN_TYPES)
        self.value = self.coin_type["weight"]
        size = 30 + self.value * 4
        self.image = pygame.Surface((size, size), pygame.SRCALPHA)
        r = size // 2
        pygame.draw.circle(self.image, self.coin_type["color"], (r, r), r)
        pygame.draw.circle(self.image, self.coin_type["border"], (r, r), r, 3)
        label = pygame.font.SysFont("Verdana", r - 2, bold=True)
        txt = label.render(str(self.value), True, BLACK)
        self.image.blit(txt, txt.get_rect(center=(r, r)))
        self.rect = self.image.get_rect()
        self.rect.center = (random.randint(60, SCREEN_WIDTH - 60), random.randint(-2000, -1000))

    def move(self):
        self.rect.move_ip(0, SPEED)
        if self.rect.top >= 0:
            self.active = True
        if self.rect.top > SCREEN_HEIGHT:
            self.spawn()

    def collected_by(self, player):
        if not self.active:
            return False
        return player.rect.collidepoint(self.rect.center)


# Фон
bg_image = pygame.transform.scale(
    pygame.image.load("AnimatedStreet.png").convert(), (SCREEN_WIDTH, SCREEN_HEIGHT))
bg_y1 = 0
bg_y2 = -SCREEN_HEIGHT

P1 = Player()
E1 = Enemy()
C1 = Coin()

enemies = pygame.sprite.Group()
enemies.add(E1)

INC_SPEED = pygame.USEREVENT + 1
pygame.time.set_timer(INC_SPEED, 5000)

while True:
    for event in pygame.event.get():
        if event.type == INC_SPEED:
            SPEED += 0.5
        if event.type == QUIT:
            pygame.quit()
            sys.exit()

    # Скроллинг фона
    bg_y1 += SPEED
    bg_y2 += SPEED
    if bg_y1 >= SCREEN_HEIGHT:
        bg_y1 = -SCREEN_HEIGHT
    if bg_y2 >= SCREEN_HEIGHT:
        bg_y2 = -SCREEN_HEIGHT

    DISPLAYSURF.blit(bg_image, (0, bg_y1))
    DISPLAYSURF.blit(bg_image, (0, bg_y2))

    DISPLAYSURF.blit(font_small.render(f"Passed: {SCORE}", True, BLACK), (10, 10))
    DISPLAYSURF.blit(font_small.render(f"Coins: {COIN_SCORE}", True, BLACK), (SCREEN_WIDTH - 120, 10))

    # Подсказка до следующего ускорения врага
    next_boost = COINS_TO_SPEED_UP - (COIN_SCORE % COINS_TO_SPEED_UP)
    DISPLAYSURF.blit(font_small.render(f"Next boost: {next_boost}", True, BLACK), (10, 35))

    P1.move()
    E1.move()
    C1.move()

    DISPLAYSURF.blit(C1.image, C1.rect)
    DISPLAYSURF.blit(P1.image, P1.rect)
    DISPLAYSURF.blit(E1.image, E1.rect)

    # Сбор монеты
    if C1.collected_by(P1):
        COIN_SCORE += C1.value
        # Увеличиваем скорость врага каждые COINS_TO_SPEED_UP монет
        if COIN_SCORE % COINS_TO_SPEED_UP == 0:
            ENEMY_SPEED += 1
        C1.spawn()

    # Столкновение с врагом
    if pygame.sprite.spritecollide(P1, enemies, False, pygame.sprite.collide_mask):
        pygame.mixer.music.stop()
        crash_sound.play()
        time.sleep(crash_sound.get_length())
        DISPLAYSURF.fill((200, 0, 0))
        DISPLAYSURF.blit(font_big.render("CRASH!", True, WHITE), (85, 250))
        pygame.display.update()
        time.sleep(1.5)
        pygame.quit()
        sys.exit()

    pygame.display.update()
    FramePerSec.tick(FPS)