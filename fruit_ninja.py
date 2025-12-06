import pygame
import random
import math

# Initialize Pygame
pygame.init()

# Constants
WIDTH, HEIGHT = 800, 600
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 68, 68)
ORANGE = (255, 136, 0)
YELLOW = (255, 221, 0)
GREEN = (76, 209, 55)
PURPLE = (155, 89, 182)
PINK = (255, 107, 157)

# Fruit types with colors
FRUITS = [
    {'name': 'apple', 'color': RED, 'points': 1},
    {'name': 'orange', 'color': ORANGE, 'points': 1},
    {'name': 'lemon', 'color': YELLOW, 'points': 1},
    {'name': 'watermelon', 'color': PINK, 'points': 2},
    {'name': 'banana', 'color': YELLOW, 'points': 1},
    {'name': 'grape', 'color': PURPLE, 'points': 2},
]

class Fruit:
    def __init__(self, x, fruit_type, is_bomb=False):
        self.x = x
        self.y = HEIGHT
        self.fruit_type = fruit_type
        self.is_bomb = is_bomb
        self.radius = 30
        self.velocity_y = random.randint(-18, -12)
        self.velocity_x = random.randint(-3, 3)
        self.rotation = 0
        self.rotation_speed = random.randint(-10, 10)
        self.sliced = False
        self.gravity = 0.5
        
    def update(self):
        self.velocity_y += self.gravity
        self.y += self.velocity_y
        self.x += self.velocity_x
        self.rotation += self.rotation_speed
        
    def draw(self, screen):
        if self.is_bomb:
            # Draw bomb
            pygame.draw.circle(screen, BLACK, (int(self.x), int(self.y)), self.radius)
            pygame.draw.circle(screen, RED, (int(self.x), int(self.y)), self.radius - 5)
            # Fuse
            pygame.draw.line(screen, BLACK, (int(self.x), int(self.y) - self.radius),
                           (int(self.x), int(self.y) - self.radius - 10), 3)
        else:
            # Draw fruit
            pygame.draw.circle(screen, self.fruit_type['color'], 
                             (int(self.x), int(self.y)), self.radius)
            # Add shine effect
            pygame.draw.circle(screen, WHITE, 
                             (int(self.x - 10), int(self.y - 10)), 8)
    
    def is_off_screen(self):
        return self.y > HEIGHT + 50 or self.x < -50 or self.x > WIDTH + 50
    
    def check_collision(self, mouse_x, mouse_y):
        distance = math.sqrt((self.x - mouse_x)**2 + (self.y - mouse_y)**2)
        return distance < self.radius + 20

class Slice:
    def __init__(self, x, y, color):
        self.particles = []
        for _ in range(10):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2, 6)
            self.particles.append({
                'x': x,
                'y': y,
                'vx': math.cos(angle) * speed,
                'vy': math.sin(angle) * speed,
                'life': 30,
                'color': color
            })
    
    def update(self):
        for particle in self.particles:
            particle['x'] += particle['vx']
            particle['y'] += particle['vy']
            particle['vy'] += 0.3
            particle['life'] -= 1
        self.particles = [p for p in self.particles if p['life'] > 0]
    
    def draw(self, screen):
        for particle in self.particles:
            size = max(1, particle['life'] // 5)
            pygame.draw.circle(screen, particle['color'], 
                             (int(particle['x']), int(particle['y'])), size)
    
    def is_done(self):
        return len(self.particles) == 0

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Fruit Ninja")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 48)
        self.small_font = pygame.font.Font(None, 32)
        self.reset_game()
        
    def reset_game(self):
        self.score = 0
        self.lives = 3
        self.fruits = []
        self.slices = []
        self.game_over = False
        self.spawn_timer = 0
        self.combo = 0
        self.combo_timer = 0
        self.mouse_trail = []
        
    def spawn_fruit(self):
        x = random.randint(50, WIDTH - 50)
        is_bomb = random.random() < 0.15  # 15% chance of bomb
        fruit_type = random.choice(FRUITS)
        self.fruits.append(Fruit(x, fruit_type, is_bomb))
    
    def update(self):
        # Spawn fruits
        self.spawn_timer += 1
        if self.spawn_timer > 45:
            self.spawn_fruit()
            self.spawn_timer = 0
        
        # Update fruits
        for fruit in self.fruits[:]:
            fruit.update()
            if fruit.is_off_screen() and not fruit.sliced:
                if not fruit.is_bomb:
                    self.lives -= 1
                    if self.lives <= 0:
                        self.game_over = True
                self.fruits.remove(fruit)
        
        # Update slices
        for slice_effect in self.slices[:]:
            slice_effect.update()
            if slice_effect.is_done():
                self.slices.remove(slice_effect)
        
        # Update combo timer
        if self.combo_timer > 0:
            self.combo_timer -= 1
        else:
            self.combo = 0
        
        # Update mouse trail
        mouse_pos = pygame.mouse.get_pos()
        self.mouse_trail.append(mouse_pos)
        if len(self.mouse_trail) > 15:
            self.mouse_trail.pop(0)
    
    def draw(self):
        # Background gradient
        for y in range(HEIGHT):
            color_value = 200 - int(y / HEIGHT * 100)
            pygame.draw.line(self.screen, (color_value, color_value + 30, color_value + 50), 
                           (0, y), (WIDTH, y))
        
        # Draw mouse trail
        if len(self.mouse_trail) > 1:
            for i in range(len(self.mouse_trail) - 1):
                alpha = i / len(self.mouse_trail)
                thickness = int(alpha * 5) + 1
                pygame.draw.line(self.screen, (255, 255, 255), 
                               self.mouse_trail[i], self.mouse_trail[i + 1], thickness)
        
        # Draw fruits
        for fruit in self.fruits:
            if not fruit.sliced:
                fruit.draw(self.screen)
        
        # Draw slices
        for slice_effect in self.slices:
            slice_effect.draw(self.screen)
        
        # Draw score
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (10, 10))
        
        # Draw lives
        lives_text = self.font.render(f"Lives: {self.lives}", True, WHITE)
        self.screen.blit(lives_text, (10, 60))
        
        # Draw combo
        if self.combo > 1:
            combo_text = self.font.render(f"COMBO x{self.combo}!", True, YELLOW)
            self.screen.blit(combo_text, (WIDTH // 2 - 100, 100))
        
        # Game over screen
        if self.game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(200)
            overlay.fill(BLACK)
            self.screen.blit(overlay, (0, 0))
            
            game_over_text = self.font.render("GAME OVER!", True, RED)
            final_score_text = self.font.render(f"Final Score: {self.score}", True, WHITE)
            restart_text = self.small_font.render("Press SPACE to restart", True, WHITE)
            
            self.screen.blit(game_over_text, 
                           (WIDTH // 2 - game_over_text.get_width() // 2, HEIGHT // 2 - 60))
            self.screen.blit(final_score_text, 
                           (WIDTH // 2 - final_score_text.get_width() // 2, HEIGHT // 2))
            self.screen.blit(restart_text, 
                           (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 60))
    
    def handle_slice(self, mouse_x, mouse_y):
        if self.game_over:
            return
            
        for fruit in self.fruits[:]:
            if not fruit.sliced and fruit.check_collision(mouse_x, mouse_y):
                fruit.sliced = True
                
                if fruit.is_bomb:
                    # Hit a bomb - lose a life
                    self.lives -= 1
                    self.combo = 0
                    self.slices.append(Slice(fruit.x, fruit.y, RED))
                    if self.lives <= 0:
                        self.game_over = True
                else:
                    # Sliced a fruit
                    points = fruit.fruit_type['points']
                    self.combo += 1
                    self.combo_timer = 60
                    self.score += points * self.combo
                    self.slices.append(Slice(fruit.x, fruit.y, fruit.fruit_type['color']))
                
                self.fruits.remove(fruit)
    
    def run(self):
        running = True
        mouse_pressed = False
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    mouse_pressed = True
                elif event.type == pygame.MOUSEBUTTONUP:
                    mouse_pressed = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE and self.game_over:
                        self.reset_game()
            
            # Handle slicing
            if mouse_pressed:
                mouse_x, mouse_y = pygame.mouse.get_pos()
                self.handle_slice(mouse_x, mouse_y)
            
            if not self.game_over:
                self.update()
            
            self.draw()
            pygame.display.flip()
            self.clock.tick(FPS)
        
        pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.run()