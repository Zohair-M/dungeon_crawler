import pygame
from collections import deque

TILE_SIZE = 32

class Enemy:
    def __init__(self, x, y, speed=2.0):
        self.x = x
        self.y = y
        self.speed = speed # Configurable speed based on difficulty selection
        self.image = pygame.Surface((20, 20))
        self.image.fill((255, 0, 0))
        self.rect = self.image.get_rect(topleft=(self.x, self.y))

    def bfs_path(self, start, target, grid):
        queue = deque([[start]])
        visited = {start}
        
        while queue:
            path = queue.popleft()
            curr_x, curr_y = path[-1]
            
            if (curr_x, curr_y) == target:
                return path
                
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nx, ny = curr_x + dx, curr_y + dy
                
                if 0 <= nx < len(grid[0]) and 0 <= ny < len(grid):
                    if grid[ny][nx] != 1 and (nx, ny) not in visited:
                        visited.add((nx, ny))
                        queue.append(path + [(nx, ny)])
        return None

    def update(self, player_rect, grid):
        enemy_grid = (int(self.rect.centerx / TILE_SIZE), int(self.rect.centery / TILE_SIZE))
        player_grid = (int(player_rect.centerx / TILE_SIZE), int(player_rect.centery / TILE_SIZE))
        
        path = self.bfs_path(enemy_grid, player_grid, grid)
        
        if path and len(path) > 1:
            next_cell = path[1]
            target_x = next_cell[0] * TILE_SIZE + 6
            target_y = next_cell[1] * TILE_SIZE + 6
            
            if self.x < target_x:
                self.x += min(self.speed, target_x - self.x)
            elif self.x > target_x:
                self.x -= min(self.speed, self.x - target_x)
                
            if self.y < target_y:
                self.y += min(self.speed, target_y - self.y)
            elif self.y > target_y:
                self.y -= min(self.speed, self.y - target_y)
                
            self.rect.topleft = (self.x, self.y)

    def draw(self, surface):
        surface.blit(self.image, self.rect)