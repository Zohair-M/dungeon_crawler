import pygame
from collections import deque

TILE_SIZE = 32

class Enemy:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.speed = 2 # Adjusted speed to match pathfinding
        self.image = pygame.Surface((24, 24))
        self.image.fill((255, 0, 0))
        self.rect = self.image.get_rect(topleft=(self.x, self.y))

    def bfs_path(self, start, target, grid):
        """Finds the shortest path on the grid from start (col, row) to target (col, row)."""
        queue = deque([[start]])
        visited = {start}
        
        while queue:
            path = queue.popleft()
            curr_x, curr_y = path[-1]
            
            if (curr_x, curr_y) == target:
                return path
                
            # Check orthogonal directions (Up, Down, Left, Right)
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nx, ny = curr_x + dx, curr_y + dy
                
                # Check grid boundaries
                if 0 <= nx < len(grid[0]) and 0 <= ny < len(grid):
                    # 1 is wall, anything else (0 or 2) is walkable
                    if grid[ny][nx] != 1 and (nx, ny) not in visited:
                        visited.add((nx, ny))
                        queue.append(path + [(nx, ny)])
        return None

    def update(self, player_rect, grid):
        """Calculates grid path to the player and moves smoothly along it."""
        # Convert pixel positions of centers to grid coordinates (columns, rows)
        enemy_grid = (int(self.rect.centerx / TILE_SIZE), int(self.rect.centery / TILE_SIZE))
        player_grid = (int(player_rect.centerx / TILE_SIZE), int(player_rect.centery / TILE_SIZE))
        
        path = self.bfs_path(enemy_grid, player_grid, grid)
        
        # If path exists and we aren't already at the target cell
        if path and len(path) > 1:
            next_cell = path[1] # The next grid cell to move to
            # Calculate target pixel coordinates (aligned to the 32x32 grid with a small offset)
            target_x = next_cell[0] * TILE_SIZE + 4
            target_y = next_cell[1] * TILE_SIZE + 4
            
            # Move horizontally towards the target pixel
            if self.x < target_x:
                self.x += min(self.speed, target_x - self.x)
            elif self.x > target_x:
                self.x -= min(self.speed, self.x - target_x)
                
            # Move vertically towards the target pixel
            if self.y < target_y:
                self.y += min(self.speed, target_y - self.y)
            elif self.y > target_y:
                self.y -= min(self.speed, self.y - target_y)
                
            # Update the bounding box
            self.rect.topleft = (self.x, self.y)

    def draw(self, surface):
        surface.blit(self.image, self.rect)