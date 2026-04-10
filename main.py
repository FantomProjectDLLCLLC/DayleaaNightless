import pygame
from main_menu import main_menu

pygame.init()

# Размеры окна
WIDTH, HEIGHT = 1200, 900
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Dayless Nightless")

# Запуск главного меню (меню само управляет циклом и выходом)
main_menu(screen)

# Когда меню завершится (например, при выходе из игры), закрываем Pygame
pygame.quit()
