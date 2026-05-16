import pygame
import random
import math
from enum import Enum
from dataclasses import dataclass
from pathlib import Path

# Initialize Pygame
pygame.init()

# ========================
# GAME CONFIGURATION
# ========================
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
FPS = 60
BG_COLOR = (15, 15, 35)  # Dark blue-purple
ACCENT_COLOR = (0, 255, 200)  # Cyan for premium feel

# ========================
# ASSET PATHS
# ========================
ASSET_PATH = Path(__file__).parent
SHOOTER_IMAGE_PATH = ASSET_PATH / "shooter.png"
ALIEN_IMAGE_PATH = ASSET_PATH / "alien.png"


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
    enemy_fire_rate: float = 0.02


# ========================
# SPRITE CLASSES
# ========================
class Player(pygame.sprite.Sprite):
    """Player spaceship - premium styling with smooth movement"""
    
    def __init__(self, x, y, image_path):
        super().__init__()
        self.original_image = pygame.image.load(image_path).convert_alpha()
        # Scale to reasonable size - LARGER for visibility!
        self.original_image = pygame.transform.scale(self.original_image, (80, 80))
        self.image = self.original_image.copy()
        self.rect = self.image.get_rect(center=(x, y))
        
        self.speed = 7
        self.fire_cooldown = 0
        self.fire_rate = 8  # Lower is faster
        self.health = 100
        self.max_health = 100
        
    def update(self):
        """Update player position and cooldown"""
        keys = pygame.key.get_pressed()
        
        # Smooth movement with screen boundaries
        if keys[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] and self.rect.right < SCREEN_WIDTH:
            self.rect.x += self.speed
        if keys[pygame.K_UP] and self.rect.top > SCREEN_HEIGHT // 2:
            self.rect.y -= self.speed
        if keys[pygame.K_DOWN] and self.rect.bottom < SCREEN_HEIGHT:
            self.rect.y += self.speed
        
        # Update fire cooldown
        if self.fire_cooldown > 0:
            self.fire_cooldown -= 1
    
    def shoot(self):
        """Return bullet if ready to fire"""
        if self.fire_cooldown <= 0:
            self.fire_cooldown = self.fire_rate
            return Bullet(self.rect.centerx, self.rect.top, speed=-12, color=(0, 255, 150))
        return None
    
    def take_damage(self, amount):
        """Reduce health"""
        self.health = max(0, self.health - amount)
        return self.health > 0


class Alien(pygame.sprite.Sprite):
    """Enemy alien - with smart targeting behavior"""
    
    def __init__(self, x, y, image_path, speed_multiplier=1.0):
        super().__init__()
        self.original_image = pygame.image.load(image_path).convert_alpha()
        # Scale alien image - LARGE AND VISIBLE!
        self.original_image = pygame.transform.scale(self.original_image, (100, 100))
        self.image = self.original_image.copy()
        self.rect = self.image.get_rect(topleft=(x, y))
        
        self.base_speed = 2 * speed_multiplier
        self.horizontal_speed = random.choice([-self.base_speed, self.base_speed])
        self.vertical_speed = 0.5  # Gentle downward drift
        self.fire_chance = 0.005
        self.health = 30
        self.animate_counter = 0
        
    def update(self):
        """Update alien position with wave-like motion"""
        self.rect.x += self.horizontal_speed
        self.rect.y += self.vertical_speed
        
        # Bounce off screen edges
        if self.rect.left <= 0 or self.rect.right >= SCREEN_WIDTH:
            self.horizontal_speed *= -1
            self.rect.y += 20
        
        # Animate a subtle pulsing effect
        self.animate_counter += 1
        scale_factor = 1.0 + 0.05 * math.sin(self.animate_counter * 0.05)
        new_width = int(100 * scale_factor)
        new_height = int(100 * scale_factor)
        self.image = pygame.transform.scale(self.original_image, (new_width, new_height))
        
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
    """Projectile with customizable color and direction"""
    
    def __init__(self, x, y, speed, color):
        super().__init__()
        self.speed = speed
        self.color = color
        self.width = 4
        self.height = 15
        self.image = pygame.Surface((self.width, self.height))
        self.image.fill(color)
        self.rect = self.image.get_rect(center=(x, y))
        self.glow_radius = 10
        
    def update(self):
        """Move bullet vertically"""
        self.rect.y += self.speed
        # Remove if off-screen
        if self.rect.bottom < 0 or self.rect.top > SCREEN_HEIGHT:
            self.kill()


class Explosion(pygame.sprite.Sprite):
    """Simple explosion animation effect"""
    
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
        
        # Draw expanding circle with fading color
        progress = self.age / self.lifetime
        alpha = int(255 * (1 - progress))
        color = (255, int(200 * (1 - progress)), 0, alpha)
        
        self.image = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        pygame.draw.circle(
            self.image, color,
            (self.size, self.size),
            int(self.size * (1 + progress))
        )
        self.rect = self.image.get_rect(center=(self.x, self.y))


# ========================
# HUD COMPONENTS
# ========================
class HUD:
    """On-screen display for score, health, wave info"""
    
    def __init__(self, font_large, font_small):
        self.font_large = font_large
        self.font_small = font_small
        
    def draw(self, screen, config, player_health, max_health):
        """Draw all HUD elements"""
        # Score
        score_text = self.font_large.render(f"SCORE: {config.score}", True, ACCENT_COLOR)
        screen.blit(score_text, (20, 20))
        
        # Health bar
        bar_width = 200
        bar_height = 20
        bar_x = SCREEN_WIDTH - bar_width - 20
        bar_y = 20
        
        # Background
        pygame.draw.rect(screen, (50, 50, 50), (bar_x, bar_y, bar_width, bar_height))
        # Health fill
        health_width = (player_health / max_health) * bar_width
        health_color = (0, 255, 100) if player_health > 30 else (255, 100, 0)
        pygame.draw.rect(screen, health_color, (bar_x, bar_y, health_width, bar_height))
        # Border
        pygame.draw.rect(screen, ACCENT_COLOR, (bar_x, bar_y, bar_width, bar_height), 2)
        
        # Health text
        health_text = self.font_small.render(f"HEALTH: {int(player_health)}", True, ACCENT_COLOR)
        screen.blit(health_text, (bar_x, bar_y + bar_height + 5))
        
        # Wave info
        wave_text = self.font_small.render(f"WAVE: {config.wave}", True, ACCENT_COLOR)
        screen.blit(wave_text, (20, SCREEN_HEIGHT - 50))
        
        # Lives
        lives_text = self.font_small.render(f"LIVES: {config.lives}", True, ACCENT_COLOR)
        screen.blit(lives_text, (20, SCREEN_HEIGHT - 25))


# ========================
# MAIN GAME CLASS
# ========================
class SpaceInvadersGame:
    """Main game manager - orchestrates all gameplay"""
    
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("🚀 SPACE INVADERS - PREMIUM EDITION 🚀")
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 28)
        self.font_tiny = pygame.font.Font(None, 20)
        
        self.state = GameState.MENU
        self.config = GameConfig()
        self.hud = HUD(self.font_large, self.font_small)
        
        # Sprite groups
        self.all_sprites = pygame.sprite.Group()
        self.players = pygame.sprite.Group()
        self.aliens = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.explosions = pygame.sprite.Group()
        
        self.init_game()
        
    def init_game(self):
        """Initialize game state"""
        self.all_sprites.empty()
        self.players.empty()
        self.aliens.empty()
        self.bullets.empty()
        self.explosions.empty()
        
        # Create player
        if SHOOTER_IMAGE_PATH.exists():
            self.player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100, SHOOTER_IMAGE_PATH)
        else:
            print(f"Warning: Player image not found at {SHOOTER_IMAGE_PATH}")
            self.player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100, SHOOTER_IMAGE_PATH)
        
        self.players.add(self.player)
        self.all_sprites.add(self.player)
        
        # Create initial aliens
        self.spawn_aliens()
        self.state = GameState.PLAYING
        
    def spawn_aliens(self):
        """Create a new wave of aliens"""
        num_aliens = 5 + (self.config.wave - 1) * 2
        for i in range(num_aliens):
            x = random.randint(50, SCREEN_WIDTH - 50)
            y = random.randint(30, 150)
            if ALIEN_IMAGE_PATH.exists():
                alien = Alien(x, y, ALIEN_IMAGE_PATH, self.config.enemy_speed_multiplier)
            else:
                print(f"Warning: Alien image not found at {ALIEN_IMAGE_PATH}")
                alien = Alien(x, y, ALIEN_IMAGE_PATH, self.config.enemy_speed_multiplier)
            self.aliens.add(alien)
            self.all_sprites.add(alien)
    
    def handle_input(self):
        """Process user input"""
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
                
                elif event.key == pygame.K_p and self.state == GameState.PLAYING:
                    self.state = GameState.PAUSED
                elif event.key == pygame.K_p and self.state == GameState.PAUSED:
                    self.state = GameState.PLAYING
        
        return True
    
    def update(self):
        """Update game logic"""
        if self.state != GameState.PLAYING:
            return
        
        self.all_sprites.update()
        
        # Check alien-bullet collisions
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
        
        # Check player-alien collisions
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
        
        # Check player-bullet collisions
        hits = pygame.sprite.spritecollide(self.player, self.bullets, True)
        for bullet in hits:
            if not self.player.take_damage(15):
                self.state = GameState.GAME_OVER
        
        # Check if all aliens defeated
        if len(self.aliens) == 0:
            self.config.wave += 1
            self.config.enemy_speed_multiplier += 0.3
            self.state = GameState.WAVE_COMPLETE
        
        # Remove bullets that hit aliens (already killed)
        # Remove aliens that go off-screen
        for alien in self.aliens:
            if alien.rect.top > SCREEN_HEIGHT:
                alien.kill()
                self.config.lives -= 1
                if self.config.lives == 0:
                    self.state = GameState.GAME_OVER
    
    def draw(self):
        """Render everything"""
        self.screen.fill(BG_COLOR)
        
        # Draw stars background (optional premium effect)
        if not hasattr(self, 'stars'):
            self.stars = [(random.randint(0, SCREEN_WIDTH), 
                          random.randint(0, SCREEN_HEIGHT), 
                          random.randint(1, 3)) for _ in range(100)]
        
        for star in self.stars:
            pygame.draw.circle(self.screen, (200, 200, 200), (star[0], star[1]), star[2])
        
        # Draw all sprites
        self.all_sprites.draw(self.screen)
        
        # Draw HUD
        self.hud.draw(self.screen, self.config, self.player.health, self.player.max_health)
        
        # Draw state-specific overlay
        if self.state == GameState.PAUSED:
            self.draw_paused()
        elif self.state == GameState.MENU:
            self.draw_menu()
        elif self.state == GameState.GAME_OVER:
            self.draw_game_over()
        elif self.state == GameState.WAVE_COMPLETE:
            self.draw_wave_complete()
        
        pygame.display.flip()
    
    def draw_menu(self):
        """Draw main menu"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        title = self.font_large.render("⚡ SPACE INVADERS ⚡", True, ACCENT_COLOR)
        subtitle = self.font_small.render("PREMIUM EDITION", True, ACCENT_COLOR)
        instruction = self.font_small.render("Press SPACE to Start", True, (255, 255, 255))
        
        self.screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 150))
        self.screen.blit(subtitle, (SCREEN_WIDTH // 2 - subtitle.get_width() // 2, 220))
        self.screen.blit(instruction, (SCREEN_WIDTH // 2 - instruction.get_width() // 2, 550))
    
    def draw_paused(self):
        """Draw pause screen"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(150)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        paused_text = self.font_large.render("PAUSED", True, ACCENT_COLOR)
        resume_text = self.font_small.render("Press P to Resume", True, (255, 255, 255))
        
        self.screen.blit(paused_text, (SCREEN_WIDTH // 2 - paused_text.get_width() // 2, 300))
        self.screen.blit(resume_text, (SCREEN_WIDTH // 2 - resume_text.get_width() // 2, 400))
    
    def draw_game_over(self):
        """Draw game over screen"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        game_over_text = self.font_large.render("GAME OVER", True, (255, 100, 100))
        score_text = self.font_small.render(f"Final Score: {self.config.score}", True, ACCENT_COLOR)
        wave_text = self.font_small.render(f"Waves Reached: {self.config.wave}", True, ACCENT_COLOR)
        restart_text = self.font_small.render("Press SPACE to Restart", True, (255, 255, 255))
        
        self.screen.blit(game_over_text, (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, 200))
        self.screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, 300))
        self.screen.blit(wave_text, (SCREEN_WIDTH // 2 - wave_text.get_width() // 2, 360))
        self.screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, 500))
    
    def draw_wave_complete(self):
        """Draw wave complete screen"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        complete_text = self.font_large.render(f"WAVE {self.config.wave - 1} COMPLETE!", True, (100, 255, 100))
        next_text = self.font_small.render(f"Wave {self.config.wave} Starting...", True, ACCENT_COLOR)
        continue_text = self.font_small.render("Press SPACE to Continue", True, (255, 255, 255))
        
        self.screen.blit(complete_text, (SCREEN_WIDTH // 2 - complete_text.get_width() // 2, 250))
        self.screen.blit(next_text, (SCREEN_WIDTH // 2 - next_text.get_width() // 2, 340))
        self.screen.blit(continue_text, (SCREEN_WIDTH // 2 - continue_text.get_width() // 2, 450))
        
        # Auto-advance after 2 seconds
        if not hasattr(self, 'wave_complete_time'):
            self.wave_complete_time = pygame.time.get_ticks()
        
        if pygame.time.get_ticks() - self.wave_complete_time > 2000:
            self.spawn_aliens()
            self.state = GameState.PLAYING
            delattr(self, 'wave_complete_time')
    
    def run(self):
        """Main game loop"""
        running = True
        while running:
            running = self.handle_input()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()


# ========================
# ENTRY POINT
# ========================
if __name__ == "__main__":
    game = SpaceInvadersGame()
    game.run()
