import pygame
import random

TILE_SIZE = 32
COLS = 25
ROWS = 19

class Level:
    def __init__(self):
        self.current_level_num = 1
        self.grid = []
        
        self.wall_color = (80, 80, 90)
        self.floor_color = (40, 40, 50)
        self.exit_color = (40, 120, 250)
        
        self.wall_rects = []
        self.exit_rect = None
        
        self.generate_new_level()

    def generate_new_level(self):
        """Generates a classic wall-space-wall corridor maze using DFS."""
        # 1. Fill the entire map with solid walls
        grid = [[1 for _ in range(COLS)] for _ in range(ROWS)]
        
        # 2. Run Recursive Backtracker carving
        stack = [(1, 1)]
        grid[1][1] = 0
        visited = {(1, 1)}
        
        while stack:
            cx, cy = stack[-1]
            neighbors = []
            
            # Look for unvisited cells 2 steps away
            for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
                nx, ny = cx + dx, cy + dy
                if 1 <= nx < COLS - 1 and 1 <= ny < ROWS - 1:
                    if (nx, ny) not in visited:
                        neighbors.append((nx, ny))
            
            if neighbors:
                # Pick a random neighbor and carve path to it
                nx, ny = random.choice(neighbors)
                mx, my = cx + (nx - cx) // 2, cy + (ny - cy) // 2
                
                grid[my][mx] = 0 # Carve connecting wall
                grid[ny][nx] = 0 # Carve target cell
                
                visited.add((nx, ny))
                stack.append((nx, ny))
            else:
                stack.pop()
                
        # 3. Dissolve some walls to create alternative loops/paths
        # (A pure perfect maze is frustrating with an enemy blocking the only corridor)
        for r in range(1, ROWS - 1):
            for c in range(1, COLS - 1):
                if grid[r][c] == 1 and random.random() < 0.12:
                    grid[r][c] = 0 # Dissolve wall

        # 4. Guarantee spawn points and exits are correctly open and configured
        grid[1][1] = 0
        grid[ROWS - 2][COLS - 2] = 2 # Exit tile
        
        self.grid = grid
        self.recalculate_walls()

    def recalculate_walls(self):
        self.wall_rects = []
        self.exit_rect = None
        
        for row_idx, row in enumerate(self.grid):
            for col_idx, tile in enumerate(row):
                x_pos = col_idx * TILE_SIZE
                y_pos = row_idx * TILE_SIZE
                if tile == 1:
                    rect = pygame.Rect(x_pos, y_pos, TILE_SIZE + 1, TILE_SIZE + 1)
                    self.wall_rects.append(rect)
                elif tile == 2:
                    self.exit_rect = pygame.Rect(x_pos, y_pos, TILE_SIZE, TILE_SIZE)

    def next_level(self):
        self.current_level_num += 1
        self.generate_new_level()

    def reset_game(self):
        self.current_level_num = 1
        self.generate_new_level()

    def draw(self, surface):
        for row_idx, row in enumerate(self.grid):
            for col_idx, tile in enumerate(row):
                x = col_idx * TILE_SIZE
                y = row_idx * TILE_SIZE
                if tile == 1:
                    pygame.draw.rect(surface, self.wall_color, (x, y, TILE_SIZE + 1, TILE_SIZE + 1))
                elif tile == 2:
                    pygame.draw.rect(surface, self.exit_color, (x, y, TILE_SIZE, TILE_SIZE))
                else:
                    pygame.draw.rect(surface, self.floor_color, (x, y, TILE_SIZE + 1, TILE_SIZE + 1))