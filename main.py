import pygame, sys
from ui import *
from racer import run_game
from persistence import load_settings, save_settings, load_leaderboard

pygame.init()
surface = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Racer")
clock   = pygame.time.Clock()

settings = load_settings() 


def draw_text(text, font, color, y):
    s = font.render(text, True, color)
    surface.blit(s, (SCREEN_WIDTH // 2 - s.get_width() // 2, y))



def username_screen():
    name = ""
    while True:
        surface.fill(WHITE)
        draw_text("Enter your name:", font_medium, BLACK, 180)
        draw_text(name + "|", font_large,  BLUE,  250)
        draw_text("ENTER to start", font_small,  GRAY,  370)
        for event in pygame.event.get():
            if event.type == pygame.QUIT: 
                pygame.quit(); 
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    return name.strip() or "Player"
                elif event.key == pygame.K_BACKSPACE:
                    name = name[:-1]
                elif len(name) < 12:
                    name += event.unicode
        pygame.display.update(); 
        clock.tick(FPS)


def menu_screen():
    cx = SCREEN_WIDTH // 2 - 100
    btn_play  = Button("Play", cx, 220, 200, 48, (100, 220, 100))
    btn_board = Button("Leaderboard", cx, 280, 200, 48, (180, 180, 255))
    btn_set   = Button("Settings", cx, 340, 200, 48, (200, 200, 200))
    btn_quit  = Button("Quit", cx, 400, 200, 48, (220, 100, 100))

    while True:
        surface.fill(WHITE)
        draw_text("RACER", font_large, BLACK, 100)
        for b in (btn_play, btn_board, btn_set, btn_quit): b.draw(surface)
        for event in pygame.event.get():
            if event.type == pygame.QUIT: 
                pygame.quit(); 
                sys.exit()
            if btn_play.is_clicked(event): return "PLAY"
            if btn_board.is_clicked(event): return "LEADERBOARD"
            if btn_set.is_clicked(event): return "SETTINGS"
            if btn_quit.is_clicked(event): 
                pygame.quit(); 
                sys.exit()
        pygame.display.update(); 
        clock.tick(FPS)


def game_over_screen(score, distance, coins):
    cx = SCREEN_WIDTH // 2 - 100
    btn_retry = Button("Retry", cx, 380, 200, 48, (200, 200, 200))
    btn_menu  = Button("Main Menu", cx, 440, 200, 48, (200, 200, 200))

    while True:
        surface.fill(RED)
        draw_text("GAME OVER", font_large,  WHITE, 80)
        draw_text(f"Score: {score}", font_medium, WHITE, 195)
        draw_text(f"Distance: {distance:.1f} m", font_medium, WHITE, 240)
        draw_text(f"Coins: {coins}", font_medium, WHITE, 285)
        btn_retry.draw(surface); btn_menu.draw(surface)
        for event in pygame.event.get():
            if event.type == pygame.QUIT: 
                pygame.quit(); 
                sys.exit()
            if btn_retry.is_clicked(event): return "PLAY"
            if btn_menu.is_clicked(event): return "MENU"
        pygame.display.update(); 
        clock.tick(FPS)


def leaderboard_screen():
    btn_back = Button("Back", SCREEN_WIDTH // 2 - 100, 530, 200, 48, (200, 200, 200))
    board    = load_leaderboard()

    while True:
        surface.fill((20, 20, 80))
        draw_text("TOP 10", font_medium, WHITE, 30)
        for i, e in enumerate(board):
            txt = f"{i+1}. {e['name']}  {e['score']}  {e['distance']}m"
            surface.blit(font_small.render(txt, True, WHITE), (20, 80 + i * 42))
        btn_back.draw(surface)
        for event in pygame.event.get():
            if event.type == pygame.QUIT: 
                pygame.quit(); 
                sys.exit()
            if btn_back.is_clicked(event): return
        pygame.display.update(); 
        clock.tick(FPS)


def settings_screen():
    cx = SCREEN_WIDTH // 2 - 100
    diff_opts  = ["Easy", "Medium", "Hard"]
    color_opts = ["Default", "Red", "Green"]

    def make_btns():
        return [
            Button(f"Diff: {settings['difficulty']}", cx, 150, 200, 48, (200,200,200)),
            Button(f"Color: {settings['car_color']}", cx, 210, 200, 48, (200,200,200)),
            Button(f"Sound: {'ON' if settings['sound'] else 'OFF'}", cx, 270, 200, 48, (200,200,200)),
            Button("Save & Back", cx, 380, 200, 48, (100,220,100)),
        ]

    btns = make_btns()
    while True:
        surface.fill(GRAY)
        draw_text("SETTINGS", font_medium, BLACK, 60)
        for b in btns: b.draw(surface)
        for event in pygame.event.get():
            if event.type == pygame.QUIT: 
                pygame.quit(); 
                sys.exit()
            if btns[0].is_clicked(event):
                i = (diff_opts.index(settings["difficulty"]) + 1) % 3
                settings["difficulty"] = diff_opts[i]; 
                btns = make_btns()
            if btns[1].is_clicked(event):
                i = (color_opts.index(settings["car_color"]) + 1) % 3
                settings["car_color"] = color_opts[i]; 
                btns = make_btns()
            if btns[2].is_clicked(event):
                settings["sound"] = not settings["sound"]; 
                btns = make_btns()
            if btns[3].is_clicked(event):
                save_settings(settings); 
                return
        pygame.display.update(); \
        clock.tick(FPS)



def main():
    state    = "MENU"
    username = "Player"
    result   = (0, 0.0, 0)     # score, distance, coins

    while True:
        if state == "MENU":
            state = menu_screen()

        elif state == "SETTINGS":
            settings_screen()
            state = "MENU"

        elif state == "LEADERBOARD":
            leaderboard_screen()
            state = "MENU"

        elif state == "PLAY":
            username = username_screen()
            result   = run_game(username, settings, surface, clock)
            state    = "GAME_OVER"

        elif state == "GAME_OVER":
            state = game_over_screen(*result)


main()