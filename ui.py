import pygame
pygame.init()

SCREEN_WIDTH  = 400
SCREEN_HEIGHT = 600
FPS           = 60

WHITE  = (255, 255, 255)
BLACK  = (0,   0,   0  )
RED    = (255, 0,   0  )
GREEN  = (0,   200, 0  )
BLUE   = (0,   0,   255)
GRAY   = (100, 100, 100)
YELLOW = (255, 215, 0  )
CYAN   = (0,   220, 220)
ORANGE = (255, 140, 0  )

font_large  = pygame.font.SysFont("Verdana", 56)
font_medium = pygame.font.SysFont("Verdana", 28)
font_small  = pygame.font.SysFont("Verdana", 18)


class Button:
    def __init__(self, text, x, y, w, h, color):
        self.rect  = pygame.Rect(x, y, w, h)
        self.text  = text
        self.color = color

    def draw(self, surface):
        hover = self.rect.collidepoint(pygame.mouse.get_pos())
        col   = tuple(min(c + 40, 255) for c in self.color) if hover else self.color
        pygame.draw.rect(surface, col,   self.rect, border_radius=6)
        pygame.draw.rect(surface, BLACK, self.rect, 2, border_radius=6)
        txt = font_small.render(self.text, True, BLACK)
        surface.blit(txt, txt.get_rect(center=self.rect.center))

    def is_clicked(self, event):
        return (event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
                and self.rect.collidepoint(event.pos))