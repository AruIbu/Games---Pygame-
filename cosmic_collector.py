"""
COSMIC COLLECTOR
A complete arcade-style game for teaching game development
Built with Pygame for educational purposes

Controls:
- Left/Right Arrow Keys: Move spaceship
- R: Restart game (when game over)
- Q: Quit (when game over)
- ESC: Quit anytime

Objective:
- Collect yellow stars for points
- Avoid red asteroids (lose health)
- Survive as long as possible!
"""

import pygame
import random
import sys

# Initialize Pygame
pygame.init()
pygame.mixer.init()

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BLUE = (100, 150, 255)
YELLOW = (255, 255, 100)
RED = (255, 100, 100)
GREEN = (100, 255, 100)
DARK_BLUE = (20, 20, 50)

# Create screen
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Cosmic Collector")
clock = pygame.time.Clock()

# Fonts
font_large = pygame.font.Font(None, 64)
font_medium = pygame.font.Font(None, 48)
font_small = pygame.font.Font(None, 32)
font_tiny = pygame.font.Font(None, 24)

# Sound setup (simple beep sounds - will work without files)
try:
    # Create simple sound effects programmatically
    collect_sound = pygame.mixer.Sound(buffer=bytearray([
        int(128 + 127 * ((i % 100) / 100)) for i in range(2000)
    ]))
    hit_sound = pygame.mixer.Sound(buffer=bytearray([
        int(128 + 127 * ((i % 50) / 50)) for i in range(3000)
    ]))
    collect_sound.set_volume(0.3)
    hit_sound.set_volume(0.3)
    sounds_enabled = True
except:
    sounds_enabled = False
    print("Running without sound effects")


class Player:
    """The player's spaceship"""
    
    def __init__(self):
        self.width = 60
        self.height = 40
        self.x = SCREEN_WIDTH // 2 - self.width // 2
        self.y = SCREEN_HEIGHT - 100
        self.speed = 6
        self.health = 3
        self.max_health = 3
        self.invincible = False
        self.invincible_timer = 0
        
    def move(self, keys):
        """Handle player movement"""
        if keys[pygame.K_LEFT] and self.x > 0:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] and self.x < SCREEN_WIDTH - self.width:
            self.x += self.speed
    
    def get_rect(self):
        """Return collision rectangle"""
        return pygame.Rect(self.x, self.y, self.width, self.height)
    
    def take_damage(self):
        """Reduce health and activate invincibility"""
        if not self.invincible:
            self.health -= 1
            self.invincible = True
            self.invincible_timer = 90  # 1.5 seconds at 60 FPS
            if sounds_enabled:
                hit_sound.play()
    
    def update(self):
        """Update player state"""
        if self.invincible:
            self.invincible_timer -= 1
            if self.invincible_timer <= 0:
                self.invincible = False
    
    def draw(self, screen):
        """Draw the spaceship"""
        # Flash when invincible
        if self.invincible and self.invincible_timer % 10 < 5:
            return
        
        # Spaceship body (triangle)
        points = [
            (self.x + self.width // 2, self.y),  # Top point
            (self.x, self.y + self.height),       # Bottom left
            (self.x + self.width, self.y + self.height)  # Bottom right
        ]
        pygame.draw.polygon(screen, BLUE, points)
        
        # Cockpit window
        pygame.draw.circle(screen, WHITE, 
                         (self.x + self.width // 2, self.y + 15), 8)
        
        # Engine glow
        pygame.draw.circle(screen, (255, 200, 100), 
                         (self.x + 15, self.y + self.height), 5)
        pygame.draw.circle(screen, (255, 200, 100), 
                         (self.x + self.width - 15, self.y + self.height), 5)


class FallingObject:
    """Objects that fall from the top of the screen"""
    
    def __init__(self, obj_type, difficulty=1):
        self.type = obj_type  # "star" or "asteroid"
        self.size = 20 if obj_type == "star" else 30
        self.x = random.randint(0, SCREEN_WIDTH - self.size)
        self.y = -self.size
        self.speed = random.randint(2, 3 + difficulty)
        
        if obj_type == "star":
            self.color = YELLOW
            self.points = 10
        else:
            self.color = RED
            self.points = 0
    
    def update(self):
        """Move object down"""
        self.y += self.speed
    
    def get_rect(self):
        """Return collision rectangle"""
        return pygame.Rect(self.x, self.y, self.size, self.size)
    
    def is_off_screen(self):
        """Check if object has left the screen"""
        return self.y > SCREEN_HEIGHT
    
    def draw(self, screen):
        """Draw the object"""
        center_x = self.x + self.size // 2
        center_y = self.y + self.size // 2
        
        if self.type == "star":
            # Draw a 5-pointed star
            radius = self.size // 2
            points = []
            for i in range(5):
                # Outer point
                angle = (i * 144 - 90) * 3.14159 / 180
                px = center_x + radius * pygame.math.Vector2(1, 0).rotate_rad(angle).x
                py = center_y + radius * pygame.math.Vector2(1, 0).rotate_rad(angle).y
                points.append((px, py))
                # Inner point
                angle = (i * 144 - 90 + 72) * 3.14159 / 180
                px = center_x + (radius * 0.4) * pygame.math.Vector2(1, 0).rotate_rad(angle).x
                py = center_y + (radius * 0.4) * pygame.math.Vector2(1, 0).rotate_rad(angle).y
                points.append((px, py))
            pygame.draw.polygon(screen, self.color, points)
            # Bright center
            pygame.draw.circle(screen, WHITE, (center_x, center_y), 4)
        else:
            # Draw asteroid (irregular circle)
            pygame.draw.circle(screen, self.color, (center_x, center_y), self.size // 2)
            # Add some detail
            pygame.draw.circle(screen, (200, 80, 80), 
                             (center_x - 5, center_y - 5), 5)
            pygame.draw.circle(screen, (200, 80, 80), 
                             (center_x + 4, center_y + 3), 4)


class Particle:
    """Visual effect particle for collecting stars"""
    
    def __init__(self, x, y, color=YELLOW):
        self.x = x
        self.y = y
        self.lifetime = 30
        self.max_lifetime = 30
        self.color = color
        self.vel_x = random.uniform(-3, 3)
        self.vel_y = random.uniform(-5, -2)
        self.size = random.randint(2, 5)
    
    def update(self):
        """Update particle position and lifetime"""
        self.lifetime -= 1
        self.x += self.vel_x
        self.y += self.vel_y
        self.vel_y += 0.2  # Gravity
    
    def draw(self, screen):
        """Draw the particle with fade out"""
        if self.lifetime > 0:
            alpha = int(255 * (self.lifetime / self.max_lifetime))
            color = tuple(min(255, c) for c in self.color)
            pygame.draw.circle(screen, color, (int(self.x), int(self.y)), self.size)


class Game:
    """Main game controller"""
    
    def __init__(self):
        self.reset()
        # Background stars
        self.bg_stars = [(random.randint(0, SCREEN_WIDTH), 
                         random.randint(0, SCREEN_HEIGHT),
                         random.randint(1, 3)) 
                        for _ in range(100)]
    
    def reset(self):
        """Reset game state"""
        self.player = Player()
        self.falling_objects = []
        self.particles = []
        self.score = 0
        self.high_score = 0
        self.game_over = False
        self.spawn_timer = 0
        self.spawn_interval = 40
        self.difficulty = 1
        self.combo = 0
        self.combo_timer = 0
    
    def spawn_object(self):
        """Spawn a new falling object"""
        # 70% stars, 30% asteroids
        obj_type = "star" if random.random() < 0.7 else "asteroid"
        self.falling_objects.append(FallingObject(obj_type, self.difficulty))
    
    def update_difficulty(self):
        """Increase difficulty as score increases"""
        if self.score > 0 and self.score % 100 == 0:
            self.difficulty = min(5, self.score // 100 + 1)
            if self.spawn_interval > 20:
                self.spawn_interval -= 2
    
    def handle_collisions(self):
        """Check and handle all collisions"""
        player_rect = self.player.get_rect()
        
        for obj in self.falling_objects[:]:
            if player_rect.colliderect(obj.get_rect()):
                if obj.type == "star":
                    # Collect star
                    self.score += obj.points + (self.combo * 2)
                    self.combo += 1
                    self.combo_timer = 120  # 2 seconds to keep combo
                    
                    # Create particles
                    for _ in range(8):
                        self.particles.append(Particle(obj.x + obj.size // 2, 
                                                      obj.y + obj.size // 2))
                    
                    if sounds_enabled:
                        collect_sound.play()
                    
                elif obj.type == "asteroid":
                    # Hit by asteroid
                    self.player.take_damage()
                    self.combo = 0  # Reset combo
                    
                    # Create red particles
                    for _ in range(12):
                        self.particles.append(Particle(obj.x + obj.size // 2, 
                                                      obj.y + obj.size // 2,
                                                      RED))
                    
                    if self.player.health <= 0:
                        self.game_over = True
                        if self.score > self.high_score:
                            self.high_score = self.score
                
                self.falling_objects.remove(obj)
    
    def update(self, keys):
        """Update game state"""
        if self.game_over:
            return
        
        # Update player
        self.player.move(keys)
        self.player.update()
        
        # Spawn objects
        self.spawn_timer += 1
        if self.spawn_timer >= self.spawn_interval:
            self.spawn_timer = 0
            self.spawn_object()
        
        # Update falling objects
        for obj in self.falling_objects[:]:
            obj.update()
            if obj.is_off_screen():
                self.falling_objects.remove(obj)
                # Missed a star? Reset combo
                if obj.type == "star":
                    self.combo = 0
        
        # Update particles
        for particle in self.particles[:]:
            particle.update()
            if particle.lifetime <= 0:
                self.particles.remove(particle)
        
        # Update combo timer
        if self.combo > 0:
            self.combo_timer -= 1
            if self.combo_timer <= 0:
                self.combo = 0
        
        # Check collisions
        self.handle_collisions()
        
        # Update difficulty
        self.update_difficulty()
    
    def draw(self, screen):
        """Draw everything"""
        # Background
        screen.fill(DARK_BLUE)
        
        # Background stars
        for star in self.bg_stars:
            pygame.draw.circle(screen, WHITE, (star[0], star[1]), star[2])
        
        # Particles
        for particle in self.particles:
            particle.draw(screen)
        
        # Falling objects
        for obj in self.falling_objects:
            obj.draw(screen)
        
        # Player
        self.player.draw(screen)
        
        # UI - Score
        score_text = font_medium.render(f"Score: {self.score}", True, WHITE)
        screen.blit(score_text, (10, 10))
        
        # UI - Health
        health_text = font_small.render("Health:", True, WHITE)
        screen.blit(health_text, (10, 60))
        for i in range(self.player.max_health):
            color = RED if i < self.player.health else (80, 80, 80)
            pygame.draw.circle(screen, color, (100 + i * 30, 75), 10)
        
        # UI - Combo
        if self.combo > 1:
            combo_text = font_small.render(f"COMBO x{self.combo}!", True, YELLOW)
            screen.blit(combo_text, (SCREEN_WIDTH - 180, 10))
        
        # UI - Difficulty
        diff_text = font_tiny.render(f"Level: {self.difficulty}", True, WHITE)
        screen.blit(diff_text, (SCREEN_WIDTH - 120, 60))
        
        # Game Over screen
        if self.game_over:
            # Semi-transparent overlay
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(180)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))
            
            # Game Over text
            game_over_text = font_large.render("GAME OVER!", True, RED)
            screen.blit(game_over_text, 
                       (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, 
                        SCREEN_HEIGHT // 2 - 100))
            
            # Final score
            score_final = font_medium.render(f"Final Score: {self.score}", True, WHITE)
            screen.blit(score_final, 
                       (SCREEN_WIDTH // 2 - score_final.get_width() // 2, 
                        SCREEN_HEIGHT // 2 - 20))
            
            # High score
            if self.high_score > 0:
                high_score_text = font_small.render(f"High Score: {self.high_score}", 
                                                    True, YELLOW)
                screen.blit(high_score_text, 
                           (SCREEN_WIDTH // 2 - high_score_text.get_width() // 2, 
                            SCREEN_HEIGHT // 2 + 30))
            
            # Instructions
            restart_text = font_small.render("Press R to Restart", True, GREEN)
            screen.blit(restart_text, 
                       (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, 
                        SCREEN_HEIGHT // 2 + 80))
            
            quit_text = font_small.render("Press Q to Quit", True, WHITE)
            screen.blit(quit_text, 
                       (SCREEN_WIDTH // 2 - quit_text.get_width() // 2, 
                        SCREEN_HEIGHT // 2 + 120))


def draw_start_screen(screen):
    """Draw the start screen"""
    screen.fill(DARK_BLUE)
    
    # Title
    title_text = font_large.render("COSMIC COLLECTOR", True, YELLOW)
    screen.blit(title_text, 
               (SCREEN_WIDTH // 2 - title_text.get_width() // 2, 150))
    
    # Instructions
    instructions = [
        "Use LEFT and RIGHT arrows to move",
        "Collect YELLOW stars for points",
        "Avoid RED asteroids",
        "Build combos by collecting stars quickly!",
        "",
        "Press SPACE to Start"
    ]
    
    y = 280
    for line in instructions:
        if line:
            color = YELLOW if "YELLOW" in line else RED if "RED" in line else WHITE
            text = font_small.render(line, True, color)
            screen.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, y))
        y += 40
    
    # Credits
    credit_text = font_tiny.render("Made for B.Sc DS Game Dev Workshop", True, WHITE)
    screen.blit(credit_text, 
               (SCREEN_WIDTH // 2 - credit_text.get_width() // 2, 550))


def main():
    """Main game loop"""
    game = Game()
    running = True
    show_start_screen = True
    
    while running:
        clock.tick(FPS)
        
        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.KEYDOWN:
                # Start screen
                if show_start_screen and event.key == pygame.K_SPACE:
                    show_start_screen = False
                    game.reset()
                
                # Game over screen
                if game.game_over:
                    if event.key == pygame.K_r:
                        game.reset()
                    elif event.key == pygame.K_q:
                        running = False
                
                # Quit anytime
                if event.key == pygame.K_ESCAPE:
                    running = False
        
        # Update
        if not show_start_screen:
            keys = pygame.key.get_pressed()
            game.update(keys)
        
        # Draw
        if show_start_screen:
            draw_start_screen(screen)
        else:
            game.draw(screen)
        
        pygame.display.flip()
    
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    print("=" * 50)
    print("COSMIC COLLECTOR - Game Development Workshop")
    print("=" * 50)
    print("\nControls:")
    print("  LEFT/RIGHT Arrows: Move spaceship")
    print("  SPACE: Start game")
    print("  R: Restart (when game over)")
    print("  Q: Quit (when game over)")
    print("  ESC: Quit anytime")
    print("\nObjective:")
    print("  Collect yellow stars for points!")
    print("  Avoid red asteroids!")
    print("  Build combos for bonus points!")
    print("\n" + "=" * 50)
    print()
    
    main()
