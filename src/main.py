import pygame
import sys
from player import Player
from level import Level
from enemy import Enemy

# Initialize Pygame
pygame.init()

# Setup Screen Constants
GRID_WIDTH = 800
GRID_HEIGHT = 608
TOP_BAR_HEIGHT = 40
STORY_BAR_HEIGHT = 50
SCREEN_WIDTH = GRID_WIDTH
SCREEN_HEIGHT = GRID_HEIGHT + TOP_BAR_HEIGHT + STORY_BAR_HEIGHT
FPS = 60

# Set up display window
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Procedural Dungeon: Escape!")
clock = pygame.time.Clock()

# Set up fonts
title_font = pygame.font.SysFont("Arial", 36, bold=True)
menu_font = pygame.font.SysFont("Arial", 22)
ui_font = pygame.font.SysFont("Arial", 16, bold=True)
story_font = pygame.font.SysFont("Arial", 15)

# Coordinate Standards
PLAYER_START = (40, 40)
ENEMY_START = (740, 40)

# Difficulty Configuration arrays
DIFFICULTY_NAMES = ["EASY", "MEDIUM", "HARD"]
DIFFICULTY_SPEEDS = [1.2, 2.0, 2.8]
current_diff_idx = 1 # Starts on MEDIUM

# Game State Tracking
game_state = "MAIN_MENU" # "MAIN_MENU", "PLAYING", "PAUSED"
death_count = 0

# Instantiate Level Manager
dungeon_map = Level()
player = None
enemy = None

# Menu Navigation Selection index
menu_select = 0 # 0 = Play, 1 = Difficulty

def init_game():
    """Initializes/Resets character objects when a run begins."""
    global player, enemy, death_count
    death_count = 0
    dungeon_map.reset_game()
    player = Player(PLAYER_START[0], PLAYER_START[1])
    enemy = Enemy(ENEMY_START[0], ENEMY_START[1], speed=DIFFICULTY_SPEEDS[current_diff_idx])

# Main game loop
running = True
while running:
    # 1. HANDLE SYSTEM EVENTS & MENU INPUTS
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
        elif event.type == pygame.KEYDOWN:
            if game_state == "MAIN_MENU":
                if event.key == pygame.K_UP or event.key == pygame.K_w:
                    menu_select = 0
                elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                    menu_select = 1
                    
                elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                    if menu_select == 1: # Adjust difficulty
                        current_diff_idx = (current_diff_idx - 1) % len(DIFFICULTY_NAMES)
                elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                    if menu_select == 1: # Adjust difficulty
                        current_diff_idx = (current_diff_idx + 1) % len(DIFFICULTY_NAMES)
                        
                elif event.key == pygame.K_RETURN:
                    if menu_select == 0:
                        init_game()
                        game_state = "PLAYING"
                        
            elif game_state == "PLAYING":
                if event.key == pygame.K_ESCAPE:
                    game_state = "PAUSED"
                    
            elif game_state == "PAUSED":
                if event.key == pygame.K_ESCAPE or event.key == pygame.K_r:
                    game_state = "PLAYING"
                elif event.key == pygame.K_m:
                    game_state = "MAIN_MENU"

    # 2. UPDATE GAME LOGIC (Only when state is "PLAYING")
    if game_state == "PLAYING":
        player.move_and_collide(dungeon_map.wall_rects)
        enemy.update(player.rect, dungeon_map.grid)

        # Check for Player-Enemy collision (Caught)
        if player.rect.colliderect(enemy.rect):
            death_count += 1
            player.x, player.y = PLAYER_START
            player.rect.topleft = PLAYER_START
            enemy.x, enemy.y = ENEMY_START
            enemy.rect.topleft = ENEMY_START

        # Check for reaching the Exit stairs
        if dungeon_map.exit_rect and player.rect.colliderect(dungeon_map.exit_rect):
            dungeon_map.next_level()
            player.x, player.y = PLAYER_START
            player.rect.topleft = PLAYER_START
            # Respawn enemy with the correct difficulty speed setting
            enemy = Enemy(ENEMY_START[0], ENEMY_START[1], speed=DIFFICULTY_SPEEDS[current_diff_idx])

    # 3. DRAW SCREEN BASED ON ACTIVE STATE
    screen.fill((15, 15, 20)) # Base background color
    
    if game_state == "MAIN_MENU":
        # --- DRAW MAIN MENU OVERLAY ---
        title_text = title_font.render("PROCEDURAL MAZE ESCAPE", True, (255, 255, 255))
        screen.blit(title_text, (SCREEN_WIDTH // 2 - title_text.get_width() // 2, 140))
        
        # Menu Options
        play_color = (100, 255, 100) if menu_select == 0 else (180, 180, 180)
        diff_color = (100, 255, 100) if menu_select == 1 else (180, 180, 180)
        
        play_text = menu_font.render("START ESCAPE RUN (Press Enter)", True, play_color)
        diff_text = menu_font.render(f"ENEMY SPEED: < {DIFFICULTY_NAMES[current_diff_idx]} >", True, diff_color)
        
        screen.blit(play_text, (SCREEN_WIDTH // 2 - play_text.get_width() // 2, 280))
        screen.blit(diff_text, (SCREEN_WIDTH // 2 - diff_text.get_width() // 2, 340))
        
        nav_text = story_font.render("Use Arrow/WASD keys to select/change options.", True, (130, 130, 140))
        screen.blit(nav_text, (SCREEN_WIDTH // 2 - nav_text.get_width() // 2, 450))

    elif game_state == "PLAYING" or game_state == "PAUSED":
        # Create game board surface
        game_surface = pygame.Surface((GRID_WIDTH, GRID_HEIGHT))
        game_surface.fill((20, 20, 25))
        
        dungeon_map.draw(game_surface)
        player.draw(game_surface)
        enemy.draw(game_surface)
        
        # Blit game board shifted down by TOP_BAR_HEIGHT
        screen.blit(game_surface, (0, TOP_BAR_HEIGHT))
        
        # Draw Scoreboard (Top Bar)
        pygame.draw.rect(screen, (30, 30, 38), (0, 0, SCREEN_WIDTH, TOP_BAR_HEIGHT))
        level_text = ui_font.render(f"LEVEL: {dungeon_map.current_level_num}", True, (255, 255, 255))
        deaths_text = ui_font.render(f"DEATHS: {death_count}", True, (255, 90, 90))
        screen.blit(level_text, (20, 11))
        screen.blit(deaths_text, (160, 11))
        
        # Draw bottom bar
        bottom_bar_y = TOP_BAR_HEIGHT + GRID_HEIGHT
        pygame.draw.rect(screen, (15, 15, 20), (0, bottom_bar_y, SCREEN_WIDTH, STORY_BAR_HEIGHT))
        story_text = "Objective: Reach the blue exit portal. Press ESC to pause."
        text_surface = story_font.render(story_text, True, (200, 200, 210))
        screen.blit(text_surface, (20, bottom_bar_y + 16))

        if game_state == "PAUSED":
            # --- DRAW PAUSE MENU OVERLAY ---
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((10, 10, 15, 200)) # Transparent dark overlay
            screen.blit(overlay, (0, 0))
            
            pause_title = title_font.render("GAME PAUSED", True, (255, 255, 255))
            resume_text = menu_font.render("Press 'ESC' or 'R' to Resume", True, (200, 200, 200))
            quit_text = menu_font.render("Press 'M' to Exit to Main Menu", True, (200, 90, 90))
            
            screen.blit(pause_title, (SCREEN_WIDTH // 2 - pause_title.get_width() // 2, 200))
            screen.blit(resume_text, (SCREEN_WIDTH // 2 - resume_text.get_width() // 2, 290))
            screen.blit(quit_text, (SCREEN_WIDTH // 2 - quit_text.get_width() // 2, 350))

    # Update display
    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
sys.exit()