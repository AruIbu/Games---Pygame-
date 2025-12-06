import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# Screen dimensions
WIDTH = 800
HEIGHT = 600
GRID_SIZE = 20
GRID_WIDTH = WIDTH // GRID_SIZE
GRID_HEIGHT = HEIGHT // GRID_SIZE

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Rush - Eat, Grow, Don't Crash!")

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
DARK_GREEN = (0, 180, 0)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)
BLUE = (0, 150, 255)
PURPLE = (200, 0, 255)
ORANGE = (255, 165, 0)
GRAY = (100, 100, 100)

# Clock
clock = pygame.time.Clock()
FPS = 10

# Snake settings
snake = [(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
direction = (1, 0)  # Start moving right
next_direction = (1, 0)

# Food and power-ups
food_pos = None
power_ups = []
obstacles = []

# Game variables
score = 0
high_score = 0
game_over = False
speed_boost = False
speed_timer = 0
invincible = False
invincible_timer = 0

# Fonts
font = pygame.font.Font(None, 36)
small_font = pygame.font.Font(None, 24)
big_font = pygame.font.Font(None, 72)

def spawn_food():
    """Spawn food at random position avoiding snake and obstacles"""
    while True:
        pos = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
        if pos not in snake and pos not in obstacles:
            return pos

def spawn_power_up():
    """Spawn a random power-up"""
    power_type = random.choice(['speed', 'invincible', 'points'])
    while True:
        pos = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
        if pos not in snake and pos != food_pos and pos not in obstacles:
            return {'pos': pos, 'type': power_type, 'timer': 0}

def spawn_obstacle():
    """Spawn an obstacle"""
    while True:
        pos = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
        if pos not in snake and pos != food_pos and pos not in obstacles:
            return pos

def draw_grid():
    """Draw background grid"""
    for x in range(0, WIDTH, GRID_SIZE):
        pygame.draw.line(screen, (30, 30, 30), (x, 0), (x, HEIGHT))
    for y in range(0, HEIGHT, GRID_SIZE):
        pygame.draw.line(screen, (30, 30, 30), (0, y), (WIDTH, y))

def draw_snake():
    """Draw the snake with gradient effect"""
    for i, segment in enumerate(snake):
        color_intensity = 255 - (i * 3)
        color_intensity = max(color_intensity, 100)
        if invincible:
            color = (color_intensity, 0, 255)
        else:
            color = (0, color_intensity, 0)
        
        rect = pygame.Rect(segment[0] * GRID_SIZE, segment[1] * GRID_SIZE, 
                          GRID_SIZE - 2, GRID_SIZE - 2)
        pygame.draw.rect(screen, color, rect, border_radius=5)
        
        # Draw eyes on head
        if i == 0:
            eye_size = 4
            if direction == (1, 0):  # Right
                eye1 = (segment[0] * GRID_SIZE + 12, segment[1] * GRID_SIZE + 6)
                eye2 = (segment[0] * GRID_SIZE + 12, segment[1] * GRID_SIZE + 12)
            elif direction == (-1, 0):  # Left
                eye1 = (segment[0] * GRID_SIZE + 6, segment[1] * GRID_SIZE + 6)
                eye2 = (segment[0] * GRID_SIZE + 6, segment[1] * GRID_SIZE + 12)
            elif direction == (0, -1):  # Up
                eye1 = (segment[0] * GRID_SIZE + 6, segment[1] * GRID_SIZE + 6)
                eye2 = (segment[0] * GRID_SIZE + 12, segment[1] * GRID_SIZE + 6)
            else:  # Down
                eye1 = (segment[0] * GRID_SIZE + 6, segment[1] * GRID_SIZE + 12)
                eye2 = (segment[0] * GRID_SIZE + 12, segment[1] * GRID_SIZE + 12)
            
            pygame.draw.circle(screen, WHITE, eye1, eye_size)
            pygame.draw.circle(screen, WHITE, eye2, eye_size)
            pygame.draw.circle(screen, BLACK, eye1, eye_size - 2)
            pygame.draw.circle(screen, BLACK, eye2, eye_size - 2)

def draw_food():
    """Draw food as an apple"""
    x = food_pos[0] * GRID_SIZE + GRID_SIZE // 2
    y = food_pos[1] * GRID_SIZE + GRID_SIZE // 2
    pygame.draw.circle(screen, RED, (x, y), GRID_SIZE // 2 - 2)
    pygame.draw.circle(screen, (150, 0, 0), (x - 3, y - 3), 3)
    # Stem
    pygame.draw.line(screen, (101, 67, 33), (x, y - GRID_SIZE // 2 + 2), 
                    (x, y - GRID_SIZE // 2 - 3), 2)

def draw_power_up(power_up):
    """Draw different power-ups"""
    x = power_up['pos'][0] * GRID_SIZE + GRID_SIZE // 2
    y = power_up['pos'][1] * GRID_SIZE + GRID_SIZE // 2
    
    if power_up['type'] == 'speed':
        pygame.draw.polygon(screen, BLUE, [
            (x, y - 8), (x + 8, y + 8), (x, y + 4), (x - 8, y + 8)
        ])
    elif power_up['type'] == 'invincible':
        pygame.draw.polygon(screen, PURPLE, [
            (x, y - 8), (x + 8, y), (x + 5, y + 8), (x - 5, y + 8), (x - 8, y)
        ])
    elif power_up['type'] == 'points':
        pygame.draw.polygon(screen, YELLOW, [
            (x, y - 8), (x + 3, y - 2), (x + 8, y), (x + 3, y + 3),
            (x, y + 8), (x - 3, y + 3), (x - 8, y), (x - 3, y - 2)
        ])

def draw_obstacle(pos):
    """Draw obstacle"""
    rect = pygame.Rect(pos[0] * GRID_SIZE, pos[1] * GRID_SIZE, GRID_SIZE, GRID_SIZE)
    pygame.draw.rect(screen, GRAY, rect)
    pygame.draw.rect(screen, (150, 150, 150), rect, 2)

# Initialize game
food_pos = spawn_food()

# Game loop
running = True
while running:
    clock.tick(FPS if not speed_boost else FPS * 2)
    
    # Event handling
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if not game_over:
                if event.key == pygame.K_UP and direction != (0, 1):
                    next_direction = (0, -1)
                elif event.key == pygame.K_DOWN and direction != (0, -1):
                    next_direction = (0, 1)
                elif event.key == pygame.K_LEFT and direction != (1, 0):
                    next_direction = (-1, 0)
                elif event.key == pygame.K_RIGHT and direction != (-1, 0):
                    next_direction = (1, 0)
            else:
                if event.key == pygame.K_SPACE:
                    # Restart
                    snake = [(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
                    direction = (1, 0)
                    next_direction = (1, 0)
                    score = 0
                    game_over = False
                    food_pos = spawn_food()
                    power_ups = []
                    obstacles = []
                    speed_boost = False
                    invincible = False
    
    if not game_over:
        direction = next_direction
        
        # Move snake
        head = snake[0]
        new_head = ((head[0] + direction[0]) % GRID_WIDTH, 
                    (head[1] + direction[1]) % GRID_HEIGHT)
        
        # Check collision with self
        if new_head in snake[1:] and not invincible:
            game_over = True
            high_score = max(high_score, score)
        
        # Check collision with obstacles
        if new_head in obstacles and not invincible:
            game_over = True
            high_score = max(high_score, score)
        
        if not game_over:
            snake.insert(0, new_head)
            
            # Check food collision
            if new_head == food_pos:
                score += 10
                food_pos = spawn_food()
                
                # Spawn power-up randomly
                if random.random() < 0.3:
                    power_ups.append(spawn_power_up())
                
                # Add obstacles as game progresses
                if score % 50 == 0 and len(obstacles) < 10:
                    obstacles.append(spawn_obstacle())
            else:
                snake.pop()
            
            # Check power-up collision
            for power_up in power_ups[:]:
                if new_head == power_up['pos']:
                    if power_up['type'] == 'speed':
                        speed_boost = True
                        speed_timer = 150
                    elif power_up['type'] == 'invincible':
                        invincible = True
                        invincible_timer = 200
                    elif power_up['type'] == 'points':
                        score += 50
                    power_ups.remove(power_up)
            
            # Update power-up timers
            for power_up in power_ups[:]:
                power_up['timer'] += 1
                if power_up['timer'] > 300:  # Remove after 30 seconds
                    power_ups.remove(power_up)
            
            # Update effect timers
            if speed_boost:
                speed_timer -= 1
                if speed_timer <= 0:
                    speed_boost = False
            
            if invincible:
                invincible_timer -= 1
                if invincible_timer <= 0:
                    invincible = False
    
    # Drawing
    screen.fill(BLACK)
    draw_grid()
    
    if not game_over:
        draw_food()
        draw_snake()
        
        for power_up in power_ups:
            draw_power_up(power_up)
        
        for obstacle in obstacles:
            draw_obstacle(obstacle)
        
        # Draw UI
        score_text = font.render(f"Score: {score}", True, WHITE)
        screen.blit(score_text, (10, 10))
        
        if high_score > 0:
            high_score_text = small_font.render(f"High: {high_score}", True, YELLOW)
            screen.blit(high_score_text, (10, 50))
        
        # Draw active effects
        if speed_boost:
            speed_text = small_font.render("SPEED BOOST!", True, BLUE)
            screen.blit(speed_text, (WIDTH - 160, 10))
        
        if invincible:
            inv_text = small_font.render("INVINCIBLE!", True, PURPLE)
            screen.blit(inv_text, (WIDTH - 160, 40))
        
        # Controls
        controls = small_font.render("Arrow Keys to Move", True, WHITE)
        screen.blit(controls, (WIDTH // 2 - 100, HEIGHT - 25))
    else:
        # Game over screen
        game_over_text = big_font.render("GAME OVER!", True, RED)
        score_text = font.render(f"Score: {score}", True, WHITE)
        high_score_text = font.render(f"High Score: {high_score}", True, YELLOW)
        restart_text = font.render("Press SPACE to Restart", True, GREEN)
        
        screen.blit(game_over_text, (WIDTH // 2 - 220, HEIGHT // 2 - 120))
        screen.blit(score_text, (WIDTH // 2 - 80, HEIGHT // 2 - 20))
        screen.blit(high_score_text, (WIDTH // 2 - 120, HEIGHT // 2 + 20))
        screen.blit(restart_text, (WIDTH // 2 - 180, HEIGHT // 2 + 80))
    
    pygame.display.flip()

pygame.quit()
sys.exit()