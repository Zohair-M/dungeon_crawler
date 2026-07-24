import pygame

class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.speed = 3
        
        # Player is slightly smaller (24x24) than the 32x32 path so they don't get stuck easily
        self.image = pygame.Surface((24, 24))
        self.image.fill((0, 255, 0))
        self.rect = self.image.get_rect(topleft=(self.x, self.y))

    def move_and_collide(self, walls):
        """Handles movement inputs and resolves wall collisions."""
        keys = pygame.key.get_pressed()
        
        # 1. Handle X-axis movement
        dx = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx = -self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx = self.speed
            
        self.x += dx
        self.rect.x = self.x
        
        # Check X collisions
        for wall in walls:
            if self.rect.colliderect(wall):
                if dx > 0: # Moving right, hit left side of wall
                    self.rect.right = wall.left
                if dx < 0: # Moving left, hit right side of wall
                    self.rect.left = wall.right
                self.x = self.rect.x # Sync coordinate back

        # 2. Handle Y-axis movement
        dy = 0
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy = -self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy = self.speed
            
        self.y += dy
        self.rect.y = self.y
        
        # Check Y collisions
        for wall in walls:
            if self.rect.colliderect(wall):
                if dy > 0: # Moving down, hit top of wall
                    self.rect.bottom = wall.top
                if dy < 0: # Moving up, hit bottom of wall
                    self.rect.top = wall.bottom
                self.y = self.rect.y # Sync coordinate back

    def draw(self, surface):
        surface.blit(self.image, self.rect)