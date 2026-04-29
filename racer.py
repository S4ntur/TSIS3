import pygame, random, sys, time
from ui import *
from persistence import save_score



def load_img(path, fallback_color, size):
    try:
        img = pygame.image.load(path).convert_alpha()
        return pygame.transform.scale(img, size)
    except:
        surf = pygame.Surface(size, pygame.SRCALPHA)
        surf.fill(fallback_color)
        return surf

def safe_x(width):
    return random.randint(20, SCREEN_WIDTH - width - 20)

def tint(image, color):
    img = image.copy()
    img.fill(color + (120,), special_flags=pygame.BLEND_RGBA_MULT)
    return img



class Player(pygame.sprite.Sprite):
    SPEED = 5

    def __init__(self, car_color):
        super().__init__()
        base = load_img("assets/Player.png", BLUE, (40, 70))
        colors = {"Red": RED, "Green": GREEN}
        self.image = tint(base, colors[car_color]) if car_color in colors else base
        self.rect  = self.image.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 80))
        # power-up state
        self.shield    = False
        self.nitro_end = 0     
        self.lives     = 1

    def update(self):
        k  = pygame.key.get_pressed()
        sp = 9 if time.time() < self.nitro_end else self.SPEED
        if k[pygame.K_LEFT]  and self.rect.left  > 0:            self.rect.x -= sp
        if k[pygame.K_RIGHT] and self.rect.right < SCREEN_WIDTH: self.rect.x += sp

    def draw_shield(self, surface):
        if self.shield:
            pygame.draw.circle(surface, CYAN, self.rect.center, 34, 3)


class Enemy(pygame.sprite.Sprite):
    def __init__(self, speed):
        super().__init__()
        self.image = load_img("assets/Enemy.png", RED, (40, 70))
        self.rect  = self.image.get_rect(topleft=(safe_x(40), -80))
        self.speed = speed

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > SCREEN_HEIGHT: self.kill()


class Coin(pygame.sprite.Sprite):
    """Weighted coin: weight 1/2/3 → value 10/20/30."""
    def __init__(self, speed):
        super().__init__()
        self.weight = random.choices([1, 2, 3], weights=[5, 3, 1])[0]
        size        = 20 + self.weight * 8
        self.image  = load_img("assets/coin.png", YELLOW, (size, size))
        self.rect   = self.image.get_rect(topleft=(safe_x(size), -size))
        self.value  = self.weight * 10
        self.speed  = speed

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > SCREEN_HEIGHT: self.kill()


class Obstacle(pygame.sprite.Sprite):
    """Oil spill (slow) or barrier (instant kill unless shielded)."""
    def __init__(self, speed):
        super().__init__()
        self.kind = random.choice(["oil", "barrier"])
        if self.kind == "barrier":
            self.image = pygame.Surface((60, 18))
            self.image.fill(BLACK)
        else:
            self.image = pygame.Surface((44, 44), pygame.SRCALPHA)
            pygame.draw.ellipse(self.image, (40, 40, 40, 180), (0, 0, 44, 44))
        self.rect  = self.image.get_rect(topleft=(safe_x(self.image.get_width()), -40))
        self.speed = speed

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > SCREEN_HEIGHT: self.kill()


class PowerUp(pygame.sprite.Sprite):
    TIMEOUT = 7   # seconds before it disappears

    def __init__(self, speed):
        super().__init__()
        self.kind  = random.choice(["Nitro", "Shield", "Repair"])
        self.image = pygame.Surface((28, 28), pygame.SRCALPHA)
        if self.kind == "Nitro":
            pygame.draw.polygon(self.image, ORANGE, [(14,0),(28,28),(0,28)])
        elif self.kind == "Shield":
            pygame.draw.circle(self.image, CYAN, (14,14), 14)
        else:
            pygame.draw.rect(self.image, GREEN, (11,0,6,28))
            pygame.draw.rect(self.image, GREEN, (0,11,28,6))
        self.rect   = self.image.get_rect(topleft=(safe_x(28), -28))
        self.born   = time.time()
        self.speed  = speed

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > SCREEN_HEIGHT or time.time() - self.born > self.TIMEOUT:
            self.kill()


class NitroStrip(pygame.sprite.Sprite):
    """A green speed-boost strip on the road (road event)."""
    def __init__(self, speed):
        super().__init__()
        self.image = pygame.Surface((80, 14), pygame.SRCALPHA)
        self.image.fill((0, 255, 80, 160))
        self.rect  = self.image.get_rect(topleft=(safe_x(80), -14))
        self.speed = speed

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > SCREEN_HEIGHT: self.kill()



def run_game(username, settings, surface, clock):
    try:
        bg   = pygame.image.load("assets/AnimatedStreet.png").convert()
        bg   = pygame.transform.scale(bg, (SCREEN_WIDTH, SCREEN_HEIGHT))
    except:
        bg = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT)); bg.fill(GRAY)
    bg_h = bg.get_height()

    crash_snd = None
    if settings["sound"]:
        try: crash_snd = pygame.mixer.Sound("assets/crash.wav")
        except: pass

    diff_map   = {"Easy": (4, 60), "Medium": (6, 40), "Hard": (9, 25)}
    base_speed, spawn_rate = diff_map.get(settings["difficulty"], (6, 40))

    speed   = base_speed
    score   = 0
    coins_n = 0
    distance= 0.0
    bg_y    = 0
    frame   = 0


    active_pu     = None   # "Nitro" / "Shield" / None
    active_pu_end = 0

    player   = Player(settings["car_color"])
    enemies  = pygame.sprite.Group()
    coins    = pygame.sprite.Group()
    obstacles= pygame.sprite.Group()
    powerups = pygame.sprite.Group()
    strips   = pygame.sprite.Group()
    all_sp   = pygame.sprite.Group(player)

    def add(sprite, *groups):
        for g in groups: g.add(sprite)
        all_sp.add(sprite)

    while True:
        frame += 1
        cur_speed = speed * 1.6 if time.time() < player.nitro_end else speed
        distance += cur_speed / 200.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

        # spawning
        if frame % spawn_rate == 0:
            add(Enemy(cur_speed), enemies)

        if frame % 55 == 0:
            add(Coin(cur_speed), coins)

        if frame % (spawn_rate * 2) == 0:
            add(Obstacle(cur_speed), obstacles)

        if frame % 280 == 0:
            add(PowerUp(cur_speed), powerups)

        if frame % 200 == 0:          # road event: nitro strip
            add(NitroStrip(cur_speed), strips)

        # difficulty ramp every 400 frames
        if frame % 400 == 0:
            speed      = min(speed + 0.5, 16)
            spawn_rate = max(18, spawn_rate - 2)

        # scroll background
        bg_y = (bg_y + cur_speed) % bg_h
        surface.blit(bg, (0, bg_y - bg_h))
        surface.blit(bg, (0, bg_y))

        # update & draw all sprites
        all_sp.update()
        all_sp.draw(surface)
        player.draw_shield(surface)


        for c in pygame.sprite.spritecollide(player, coins, True):
            score  += c.value
            coins_n += 1
            if coins_n % 5 == 0:
                speed = min(speed + 0.3, 16)

        # nitro strips
        for s in pygame.sprite.spritecollide(player, strips, True):
            player.nitro_end = time.time() + 2
            active_pu     = "Nitro"
            active_pu_end = player.nitro_end

        # power-ups
        for pu in pygame.sprite.spritecollide(player, powerups, True):
            if pu.kind == "Nitro":
                player.nitro_end = time.time() + 4
                active_pu     = "Nitro"
                active_pu_end = player.nitro_end
            elif pu.kind == "Shield" and not player.shield:
                player.shield = True
                active_pu     = "Shield"
                active_pu_end = 0         
            elif pu.kind == "Repair":
                player.lives += 1
                score        += 50       

        if active_pu == "Nitro" and time.time() > active_pu_end:
            active_pu = None
        if active_pu == "Shield" and not player.shield:
            active_pu = None

        # obstacles
        obs_hit = pygame.sprite.spritecollideany(player, obstacles)
        if obs_hit:
            if obs_hit.kind == "oil":
                speed = max(base_speed, speed - 1.5)
                obs_hit.kill()
            elif player.shield:
                player.shield = False
                obs_hit.kill()
            elif player.lives > 1:
                player.lives -= 1
                obs_hit.kill()
            else:
                return _end(username, score, distance, coins_n, crash_snd)

        # enemy collision
        enemy_hit = pygame.sprite.spritecollideany(player, enemies)
        if enemy_hit:
            if player.shield:
                player.shield = False
                enemy_hit.kill()
            elif player.lives > 1:
                player.lives -= 1
                enemy_hit.kill()
            else:
                return _end(username, score, distance, coins_n, crash_snd)

        pygame.draw.rect(surface, WHITE, (0, 0, SCREEN_WIDTH, 38))
        surface.blit(font_small.render(f"Score:{int(score + distance*8)}", True, BLACK), (4,  10))
        surface.blit(font_small.render(f"Dist:{distance:.0f}m",            True, BLACK), (150, 10))
        surface.blit(font_small.render(f"Lives:{player.lives}",            True, RED),   (295, 10))

        if active_pu:
            label = active_pu
            if active_pu == "Nitro":
                secs  = max(0, active_pu_end - time.time())
                label = f"NITRO {secs:.1f}s"
            col = CYAN if active_pu == "Shield" else ORANGE
            surface.blit(font_small.render(label, True, col), (4, 42))

        pygame.display.update()
        clock.tick(FPS)


def _end(username, score, distance, coins_n, crash_snd):
    if crash_snd: crash_snd.play()
    time.sleep(0.35)
    final = int(score + distance * 8)
    save_score({"name": username, "score": final,
                "distance": round(distance, 1), "coins": coins_n})
    return final, round(distance, 1), coins_n