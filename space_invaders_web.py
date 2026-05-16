"""
Web version of Space Invaders using Pygbag
To run: pygbag space_invaders_web.py
"""

import pygame
import random
import math
import asyncio
from enum import Enum
from dataclasses import dataclass

# Initialize Pygame
pygame.init()

# ========================
# GAME CONFIGURATION
# ========================
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
FPS = 60
BG_COLOR = (15, 15, 35)
ACCENT_COLOR = (0, 255, 200)


# ========================
# GAME STATE ENUM
# ========================
class GameState(Enum):
    MENU = 1
    PLAYING = 2
    PAUSED = 3
    GAME_OVER = 4
    WAVE_COMPLETE = 5


# ========================
# DATA CLASSES
# ========================
@dataclass
class GameConfig:
    wave: int = 1
    score: int = 0
    lives: int = 3
    enemy_speed_multiplier: float = 1.0


# ========================
# SPRITE CLASSES
# ========================
class Player(pygame.sprite.Sprite):
    """Player spaceship"""
    
    def __init__(self, x, y):
        super().__init__()
        # Create a simple spaceship shape if image fails
        self.image = pygame.Surface((60, 60), pygame.SRCALPHA)
        self.draw_player_shape(self.image)
        self.rect = self.image.get_rect(center=(x, y))
        
        self.speed = 7
        self.fire_cooldown = 0
        self.fire_rate = 8
        self.health = 100
        self.max_health = 100
    
    def draw_player_shape(self, surface):
        """Draw a triangular spaceship shape"""
        pygame.draw.polygon(surface, (0, 255, 150), [(30, 5), (55, 55), (30, 45), (5, 55)])
        
    def update(self):
        """Update player position"""
        keys = pygame.key.get_pressed()
        
        if keys[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] and self.rect.right < SCREEN_WIDTH:
            self.rect.x += self.speed
        if keys[pygame.K_UP] and self.rect.top > SCREEN_HEIGHT // 2:
            self.rect.y -= self.speed
        if keys[pygame.K_DOWN] and self.rect.bottom < SCREEN_HEIGHT:
            self.rect.y += self.speed
        
        if self.fire_cooldown > 0:
            self.fire_cooldown -= 1
    
    def shoot(self):
        """Return bullet if ready"""
        if self.fire_cooldown <= 0:
            self.fire_cooldown = self.fire_rate
            return Bullet(self.rect.centerx, self.rect.top, speed=-12, color=(0, 255, 150))
        return None
    
    def take_damage(self, amount):
        """Reduce health"""
        self.health = max(0, self.health - amount)
        return self.health > 0


class Alien(pygame.sprite.Sprite):
    """Enemy alien"""
    
    def __init__(self, x, y, speed_multiplier=1.0):
        super().__init__()
        self.image = pygame.Surface((50, 50), pygame.SRCALPHA)
        self.draw_alien_shape(self.image)
        self.rect = self.image.get_rect(topleft=(x, y))
        
        self.base_speed = 2 * speed_multiplier
        self.horizontal_speed = random.choice([-self.base_speed, self.base_speed])
        self.vertical_speed = 0.5
        self.fire_chance = 0.005
        self.health = 30
        self.animate_counter = 0
    
    def draw_alien_shape(self, surface):
        """Draw an alien octopus-like shape"""
        pygame.draw.circle(surface, (255, 100, 100), (25, 15), 12)
        pygame.draw.rect(surface, (255, 100, 100), (10, 25, 30, 20))
        pygame.draw.polygon(surface, (255, 0, 0), [(12, 45), (20, 50), (15, 48)])
        pygame.draw.polygon(surface, (255, 0, 0), [(38, 45), (30, 50), (35, 48)])
        
    def update(self):
        """Update alien position"""
        self.rect.x += self.horizontal_speed
        self.rect.y += self.vertical_speed
        
        if self.rect.left <= 0 or self.rect.right >= SCREEN_WIDTH:
            self.horizontal_speed *= -1
            self.rect.y += 20
        
        self.animate_counter += 1
        
    def shoot(self):
        """Return bullet if random roll succeeds"""
        if random.random() < self.fire_chance:
            return Bullet(self.rect.centerx, self.rect.bottom, speed=8, color=(255, 100, 100))
        return None
    
    def take_damage(self, amount):
        """Reduce health"""
        self.health -= amount
        return self.health > 0


class Bullet(pygame.sprite.Sprite):
    """Projectile"""
    
    def __init__(self, x, y, speed, color):
        super().__init__()
        self.speed = speed
        self.color = color
        self.image = pygame.Surface((4, 15))
        self.image.fill(color)
        self.rect = self.image.get_rect(center=(x, y))
        
    def update(self):
        """Move bullet"""
        self.rect.y += self.speed
        if self.rect.bottom < 0 or self.rect.top > SCREEN_HEIGHT:
            self.kill()


class Explosion(pygame.sprite.Sprite):
    """Explosion effect"""
    
    def __init__(self, x, y, size=20):
        super().__init__()
        self.x = x
        self.y = y
        self.size = size
        self.lifetime = 15
        self.age = 0
        self.image = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=(x, y))
        
    def update(self):
        self.age += 1
        if self.age >= self.lifetime:
            self.kill()
            return
        
        progress = self.age / self.lifetime
        alpha = int(255 * (1 - progress))
        color = (255, int(200 * (1 - progress)), 0, alpha)
        
        self.image = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        pygame.draw.circle(self.image, color, (self.size, self.size), int(self.size * (1 + progress)))
        self.rect = self.image.get_rect(center=(self.x, self.y))


# ========================
# MAIN GAME CLASS
# ========================
class SpaceInvadersGame:
    """Main game manager"""
    
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("SPACE INVADERS - WEB")
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 28)
        
        self.state = GameState.MENU
        self.config = GameConfig()
        
        # Sprite groups
        self.all_sprites = pygame.sprite.Group()
        self.players = pygame.sprite.Group()
        self.aliens = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.explosions = pygame.sprite.Group()
        
        # Generate stars
        self.stars = [(random.randint(0, SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT), random.randint(1, 3)) 
                      for _ in range(100)]
        
        self.init_game()
        
    def init_game(self):
        """Initialize game state"""
        self.all_sprites.empty()
        self.players.empty()
        self.aliens.empty()
        self.bullets.empty()
        self.explosions.empty()
        
        self.player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100)
        self.players.add(self.player)
        self.all_sprites.add(self.player)
        
        self.spawn_aliens()
        self.state = GameState.PLAYING
        
    def spawn_aliens(self):
        """Create a new wave"""
        num_aliens = 5 + (self.config.wave - 1) * 2
        for i in range(num_aliens):
            x = random.randint(50, SCREEN_WIDTH - 50)
            y = random.randint(30, 150)
            alien = Alien(x, y, self.config.enemy_speed_multiplier)
            self.aliens.add(alien)
            self.all_sprites.add(alien)
    
    def handle_input(self):
        """Process input"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if self.state == GameState.PLAYING:
                        bullet = self.player.shoot()
                        if bullet:
                            self.bullets.add(bullet)
                            self.all_sprites.add(bullet)
                    elif self.state == GameState.MENU:
                        self.state = GameState.PLAYING
                    elif self.state in [GameState.GAME_OVER, GameState.WAVE_COMPLETE]:
                        self.config = GameConfig()
                        self.init_game()
                
                elif event.key == pygame.K_p:
                    self.state = GameState.PAUSED if self.state == GameState.PLAYING else GameState.PLAYING
        
        return True
    
    def update(self):
        """Update logic"""
        if self.state != GameState.PLAYING:
            return
        
        self.all_sprites.update()
        
        # Bullet-alien collisions
        for bullet in self.bullets:
            hits = pygame.sprite.spritecollide(bullet, self.aliens, False)
            for alien in hits:
                bullet.kill()
                if not alien.take_damage(25):
                    alien.kill()
                    self.config.score += 100
                    explosion = Explosion(alien.rect.centerx, alien.rect.centery)
                    self.explosions.add(explosion)
                    self.all_sprites.add(explosion)
        
        # Player-alien collisions
        hits = pygame.sprite.spritecollide(self.player, self.aliens, True)
        for alien in hits:
            self.config.score += 50
            if not self.player.take_damage(25):
                self.state = GameState.GAME_OVER
            explosion = Explosion(alien.rect.centerx, alien.rect.centery)
            self.explosions.add(explosion)
            self.all_sprites.add(explosion)
        
        # Alien fire
        for alien in self.aliens:
            bullet = alien.shoot()
            if bullet:
                self.bullets.add(bullet)
                self.all_sprites.add(bullet)
        
        # Player-bullet collisions
        hits = pygame.sprite.spritecollide(self.player, self.bullets, True)
        for bullet in hits:
            if not self.player.take_damage(15):
                self.state = GameState.GAME_OVER
        
        # Check wave complete
        if len(self.aliens) == 0:
            self.config.wave += 1
            self.config.enemy_speed_multiplier += 0.3
            self.state = GameState.WAVE_COMPLETE
        
        # Remove aliens that escape
        for alien in self.aliens:
            if alien.rect.top > SCREEN_HEIGHT:
                alien.kill()
    
    def draw(self):
        """Render"""
        self.screen.fill(BG_COLOR)
        
        # Stars
        for star in self.stars:
            pygame.draw.circle(self.screen, (200, 200, 200), (star[0], star[1]), star[2])
        
        self.all_sprites.draw(self.screen)
        
        # HUD
        score_text = self.font_large.render(f"SCORE: {self.config.score}", True, ACCENT_COLOR)
        self.screen.blit(score_text, (20, 20))
        
        wave_text = self.font_small.render(f"WAVE: {self.config.wave}", True, ACCENT_COLOR)
        self.screen.blit(wave_text, (20, SCREEN_HEIGHT - 40))
        
        # Menu
        if self.state == GameState.MENU:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(200)
            overlay.fill((0, 0, 0))
            self.screen.blit(overlay, (0, 0))
            
            title = self.font_large.render("SPACE INVADERS", True, ACCENT_COLOR)
            instruction = self.font_small.render("Press SPACE to Start", True, (255, 255, 255))
            
            self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 200))
            self.screen.blit(instruction, (SCREEN_WIDTH // 2 - instruction.get_width() // 2, 400))
        
        elif self.state == GameState.GAME_OVER:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(200)
            overlay.fill((0, 0, 0))
            self.screen.blit(overlay, (0, 0))
            
            game_over = self.font_large.render("GAME OVER", True, (255, 100, 100))
            score = self.font_small.render(f"Score: {self.config.score}", True, ACCENT_COLOR)
            restart = self.font_small.render("Press SPACE to Restart", True, (255, 255, 255))
            
            self.screen.blit(game_over, (SCREEN_WIDTH // 2 - game_over.get_width() // 2, 200))
            self.screen.blit(score, (SCREEN_WIDTH // 2 - score.get_width() // 2, 300))
            self.screen.blit(restart, (SCREEN_WIDTH // 2 - restart.get_width() // 2, 400))
        
        pygame.display.flip()
    
    async def run(self):
        """Main game loop with async support for web"""
        running = True
        while running:
            running = self.handle_input()
            self.update()
            self.draw()
            self.clock.tick(FPS)
            await asyncio.sleep(0)


# ========================
# ENTRY POINT
# ========================
async def main():
    game = SpaceInvadersGame()
    await game.run()


if __name__ == "__main__":
    import sys
    if "browser" in sys.modules:
        # Running in browser via pygbag
        asyncio.run(main())
    else:
        # Running locally
        game = SpaceInvadersGame()
        game.run()
