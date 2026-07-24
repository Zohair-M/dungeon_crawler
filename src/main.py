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
STORY_BAR_HEIGHT = 60
SCREEN_WIDTH = GRID_WIDTH
SCREEN_HEIGHT = GRID_HEIGHT + STORY_BAR_HEIGHT
FPS = 60

# Set up the display window
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Dungeon Crawler: Escape!")
clock = pygame.time.Clock()

# Set up font for narrative
story_font = pygame.font.SysFont("Arial", 18)

# Level Descriptions / Narrative
level_stories = [
    "LEVEL 1: The Cold Cells. Avoid the Sentinel and find the blue staircase down.",
    "LEVEL 2: The Guard Chambers. Safe rooms are far away. Make it to the top-right!",
    "LEVEL 3: The Deep Crypts. A tight maze stands between you and the exit portal."
]

def spawn_player_for_level(level_idx, player_obj):
    """Assigns level-specific spawn points for the player."""
    if level_idx == 1: # Level 2
        coords = (50, 550) # Bottom-Left
    else: # Level 1 and Level 3
        coords = (50, 50)  # Top-Left
    
    player_obj.x, player_obj.y = coords
    player_obj.rect.topleft = coords

def spawn_enemy_for_level(level_idx, enemy_obj):
    """Assigns level-specific spawn points for the enemy."""
    if level_idx == 0: # Level 1
        coords = (700, 300) # Right-Center
    elif level_idx == 1: # Level 2
        coords = (700, 50)  # Top-Right
    else: # Level 3
        coords = (700, 550) # Bottom-Right
        
    enemy_obj.x, enemy_obj.y = coords
    enemy_obj.rect.topleft = coords

# Instantiate Game Objects
dungeon_map = Level()
player = Player(50, 50) # Temporary start positions
enemy = Enemy(700, 300)

# Set initial dynamic spawn points
spawn_player_for_level(0, player)
spawn_enemy_for_level(0, enemy)

game_state = "PLAYING" # States: "PLAYING", "VICTORY"

# Main game loop
running = True
while running:
    # 1. Handle Inputs/Events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if game_state == "VICTORY" and event.key == pygame.K_r:
                # Reset the game back to Level 1 specs
                dungeon_map.reset_game()
                spawn_player_for_level(0, player)
                spawn_enemy_for_level(0, enemy)
                game_state = "PLAYING"

    # 2. Update Game Logic
    if game_state == "PLAYING":
        player.move_and_collide(dungeon_map.wall_rects)
        
        # Pass the map's 2D grid list directly to the enemy for BFS calculations
        enemy.update(player.rect, dungeon_map.grid)

        # Check for Player-Enemy collision (Caught!)
        if player.rect.colliderect(enemy.rect):
            # Reset player and enemy locations back to start coordinates for current level
            spawn_player_for_level(dungeon_map.current_level_idx, player)
            spawn_enemy_for_level(dungeon_map.current_level_idx, enemy)

        # Check for reaching the Exit Stairs
        if dungeon_map.exit_rect and player.rect.colliderect(dungeon_map.exit_rect):
            # Advance level
            has_next = dungeon_map.next_level()
            if has_next:
                # Spawn both elements using new level coordinates
                spawn_player_for_level(dungeon_map.current_level_idx, player)
                spawn_enemy_for_level(dungeon_map.current_level_idx, enemy)
            else:
                # Completed the crypt -> Victory!
                game_state = "VICTORY"

    # 3. Draw/Render Everything
    screen.fill((20, 20, 25))
    
    if game_state == "PLAYING":
        # Draw game elements
        dungeon_map.draw(screen)
        player.draw(screen)
        enemy.draw(screen)
        
        # Draw the story/UI bar at the bottom
        pygame.draw.rect(screen, (15, 15, 20), (0, GRID_HEIGHT, SCREEN_WIDTH, STORY_BAR_HEIGHT))
        
        # Render story text
        story_text = level_stories[dungeon_map.current_level_idx]
        text_surface = story_font.render(story_text, True, (200, 200, 210))
        screen.blit(text_surface, (20, GRID_HEIGHT + 18))
        
    elif game_state == "VICTORY":
        # Draw victory message
        win_title = story_font.render("VICTORY! You escaped the dungeon!", True, (0, 255, 0))
        win_sub = story_font.render("Press 'R' to restart your escape.", True, (255, 255, 255))
        
        screen.blit(win_title, (SCREEN_WIDTH // 2 - 150, SCREEN_HEIGHT // 2 - 30))
        screen.blit(win_sub, (SCREEN_WIDTH // 2 - 130, SCREEN_HEIGHT // 2 + 10))

    # Update the display
    pygame.display.flip()

    # Maintain constant rate
    clock.tick(FPS)

pygame.quit()
sys.exit()