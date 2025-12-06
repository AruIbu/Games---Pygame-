import pygame
import random
import math
import sys

# Initialize Pygame
pygame.init()

# Screen dimensions
WIDTH = 800
HEIGHT = 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Balloon Pop - Click to Pop!")

# Colors
SKY_BLUE = (135, 206, 250)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# Balloon colors
BALLOON_COLORS = [
    (255, 100, 100),  # Red
    (100, 150, 255),  # Blue
    (255, 200, 100),  # Yellow
    (150, 255, 150),  # Green
    (255, 150, 255),  # Pink
    (255, 180, 100),  # Orange
    (200, 150, 255),  # Purple
]

# Clock
clock = pygame.time.Clock()
FPS = 60

# Game variables
balloons = []
particles = []
score = 0
time_left = 30
game_over = False
timer = 0

# Fonts
font = pygame.font.Font(None, 48)
big_font = pygame.font.Font(None, 72)

class Balloon:
    def __init__(self):
        self.x = random.randint(50, WIDTH - 50)
        self.y = HEIGHT + 50
        self.size = random.randint(40, 70)
        self.color = random.choice(BALLOON_COLORS)
        self.speed = random.uniform(1.5, 3.5)
        self.sway = random.uniform(-0.5, 0.5)
        self.sway_offset = random.uniform(0, math.pi * 2)
        self.popped = False
    
    def update(self):
        if not self.popped:
            self.y -= self.speed
            self.x += math.sin(self.sway_offset) * self.sway
            self.sway_offset += 0.05
    
    def draw(self):
        if not self.popped:
            # Balloon body (oval shape)
            pygame.draw.ellipse(screen, self.color, 
                              (self.x - self.size//2, self.y - self.size, 
                               self.size, self.size * 1.2))
            
            # Shine effect
            shine_color = tuple(min(c + 80, 255) for c in self.color)
            pygame.draw.ellipse(screen, shine_color, 
                              (self.x - self.size//4, self.y - self.size + 10, 
                               self.size//3, self.size//3))
            
            # String
            pygame.draw.line(screen, BLACK, 
                           (self.x, self.y + self.size//5), 
                           (self.x, self.y + self.size//5 + 30), 2)
            
            # Knot at bottom
            pygame.draw.circle(screen, self.color, 
                             (self.x, self.y + self.size//5 + 30), 4)
    
    def is_clicked(self, pos):
        distance = math.sqrt((pos[0] - self.x)**2 + (pos[1] - self.y)**2)
        return distance < self.size // 2

class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        angle = random.uniform(0, math.pi * 2)
        speed = random.uniform(2, 8)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.color = color
        self.size = random.randint(3, 8)
        self.life = 30
    
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.3  # Gravity
        self.life -= 1
        self.size = max(1, self.size - 0.2)
    
    def draw(self):
        if self.life > 0:
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), int(self.size))

def create_pop_effect(x, y, color):
    """Create particle explosion when balloon pops"""
    for _ in range(15):
        particles.append(Particle(x, y, color))

def draw_clouds():
    """Draw simple background clouds"""
    clouds = [(100, 100, 80, 40), (500, 150, 100, 50), (650, 80, 90, 45)]
    for cloud in clouds:
        x, y, w, h = cloud
        pygame.draw.ellipse(screen, WHITE, (x, y, w, h))
        pygame.draw.ellipse(screen, WHITE, (x + 30, y - 10, w - 20, h))
        pygame.draw.ellipse(screen, WHITE, (x + 50, y, w - 30, h))

# Game loop
running = True
spawn_timer = 0

while running:
    clock.tick(FPS)
    
    # Event handling
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        if event.type == pygame.MOUSEBUTTONDOWN and not game_over:
            mouse_pos = pygame.mouse.get_pos()
            # Check if clicked on any balloon
            for balloon in balloons:
                if balloon.is_clicked(mouse_pos) and not balloon.popped:
                    balloon.popped = True
                    score += 10
                    create_pop_effect(balloon.x, balloon.y, balloon.color)
                    break
        
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and game_over:
                # Restart
                balloons = []
                particles = []
                score = 0
                time_left = 30
                game_over = False
                timer = 0
    
    if not game_over:
        # Update timer
        timer += 1
        if timer >= FPS:
            timer = 0
            time_left -= 1
            if time_left <= 0:
                game_over = True
        
        # Spawn balloons
        spawn_timer += 1
        if spawn_timer >= 40:  # Spawn every ~0.67 seconds
            spawn_timer = 0
            balloons.append(Balloon())
        
        # Update balloons
        for balloon in balloons[:]:
            balloon.update()
            # Remove if off screen
            if balloon.y < -100 or balloon.popped:
                if balloon in balloons:
                    balloons.remove(balloon)
        
        # Update particles
        for particle in particles[:]:
            particle.update()
            if particle.life <= 0:
                particles.remove(particle)
    
    # Drawing
    screen.fill(SKY_BLUE)
    draw_clouds()
    
    if not game_over:
        # Draw game elements
        for balloon in balloons:
            balloon.draw()
        
        for particle in particles:
            particle.draw()
        
        # Draw UI
        score_text = font.render(f"Score: {score}", True, WHITE)
        score_shadow = font.render(f"Score: {score}", True, BLACK)
        screen.blit(score_shadow, (12, 12))
        screen.blit(score_text, (10, 10))
        
        time_text = font.render(f"Time: {time_left}", True, WHITE)
        time_shadow = font.render(f"Time: {time_left}", True, BLACK)
        screen.blit(time_shadow, (WIDTH - 182, 12))
        screen.blit(time_text, (WIDTH - 180, 10))
        
        # Instruction
        inst = font.render("Click to Pop!", True, WHITE)
        inst_shadow = font.render("Click to Pop!", True, BLACK)
        screen.blit(inst_shadow, (WIDTH//2 - 117, HEIGHT - 52))
        screen.blit(inst, (WIDTH//2 - 115, HEIGHT - 50))
    else:
        # Game over screen
        game_over_text = big_font.render("TIME'S UP!", True, WHITE)
        game_over_shadow = big_font.render("TIME'S UP!", True, BLACK)
        screen.blit(game_over_shadow, (WIDTH//2 - 147, HEIGHT//2 - 122))
        screen.blit(game_over_text, (WIDTH//2 - 145, HEIGHT//2 - 120))
        
        score_text = font.render(f"Final Score: {score}", True, WHITE)
        score_shadow = font.render(f"Final Score: {score}", True, BLACK)
        screen.blit(score_shadow, (WIDTH//2 - 142, HEIGHT//2 - 22))
        screen.blit(score_text, (WIDTH//2 - 140, HEIGHT//2 - 20))
        
        restart_text = font.render("Press SPACE to Play Again", True, WHITE)
        restart_shadow = font.render("Press SPACE to Play Again", True, BLACK)
        screen.blit(restart_shadow, (WIDTH//2 - 237, HEIGHT//2 + 58))
        screen.blit(restart_text, (WIDTH//2 - 235, HEIGHT//2 + 60))
        
        # Keep showing particles for effect
        for particle in particles:
            particle.draw()
    
    pygame.display.flip()

pygame.quit()
sys.exit()