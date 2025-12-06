import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# Screen dimensions
WIDTH = 800
HEIGHT = 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Fruit Catcher - Catch the Good, Avoid the Bad!")

# Colors
SKY_BLUE = (135, 206, 235)
GREEN = (34, 139, 34)
BROWN = (139, 69, 19)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# Fruit colors
APPLE_RED = (220, 20, 60)
BANANA_YELLOW = (255, 225, 53)
ORANGE_ORANGE = (255, 140, 0)
BOMB_BLACK = (50, 50, 50)

# Clock
clock = pygame.time.Clock()
FPS = 60

# Basket settings
basket_width = 120
basket_height = 30
basket_x = WIDTH // 2 - basket_width // 2
basket_y = HEIGHT - 80
basket_speed = 8

# Fruit settings
fruits = []
fruit_types = ['apple', 'banana', 'orange', 'bomb']
fruit_size = 40
fall_speed = 4
spawn_timer = 0
spawn_delay = 40

# Game variables
score = 0
lives = 3
game_over = False
level = 1

# Fonts
font = pygame.font.Font(None, 36)
big_font = pygame.font.Font(None, 64)

def draw_basket(x, y):
    """Draw the basket"""
    # Basket body
    pygame.draw.rect(screen, BROWN, (x, y, basket_width, basket_height))
    pygame.draw.rect(screen, (101, 67, 33), (x, y, basket_width, basket_height), 3)
    # Basket pattern
    for i in range(0, basket_width, 15):
        pygame.draw.line(screen, (101, 67, 33), (x + i, y), (x + i, y + basket_height), 2)

def draw_fruit(x, y, fruit_type):
    """Draw different types of fruits"""
    if fruit_type == 'apple':
        pygame.draw.circle(screen, APPLE_RED, (x, y), fruit_size // 2)
        pygame.draw.circle(screen, (180, 20, 50), (x - 8, y - 5), fruit_size // 4)
        # Stem
        pygame.draw.line(screen, BROWN, (x, y - fruit_size // 2), (x, y - fruit_size // 2 - 8), 3)
    elif fruit_type == 'banana':
        pygame.draw.ellipse(screen, BANANA_YELLOW, (x - fruit_size // 2, y - fruit_size // 3, 
                                                      fruit_size, fruit_size // 1.5))
        pygame.draw.arc(screen, (200, 180, 40), (x - fruit_size // 2, y - fruit_size // 3, 
                                                  fruit_size, fruit_size // 1.5), 0.5, 2.5, 2)
    elif fruit_type == 'orange':
        pygame.draw.circle(screen, ORANGE_ORANGE, (x, y), fruit_size // 2)
        pygame.draw.circle(screen, (255, 165, 50), (x - 5, y - 5), 6)
    elif fruit_type == 'bomb':
        pygame.draw.circle(screen, BOMB_BLACK, (x, y), fruit_size // 2)
        pygame.draw.circle(screen, (100, 100, 100), (x, y), fruit_size // 2, 2)
        # Fuse
        pygame.draw.line(screen, (180, 0, 0), (x, y - fruit_size // 2), 
                        (x + 5, y - fruit_size // 2 - 10), 3)
        pygame.draw.circle(screen, (255, 100, 0), (x + 5, y - fruit_size // 2 - 10), 4)

def check_catch(bx, by, fx, fy):
    """Check if basket caught the fruit"""
    return (fx > bx and fx < bx + basket_width and 
            fy + fruit_size // 2 > by and fy < by + basket_height)

def draw_ground():
    """Draw ground/grass"""
    pygame.draw.rect(screen, GREEN, (0, HEIGHT - 50, WIDTH, 50))

def draw_clouds():
    """Draw simple clouds"""
    pygame.draw.ellipse(screen, WHITE, (100, 80, 80, 40))
    pygame.draw.ellipse(screen, WHITE, (140, 70, 70, 40))
    pygame.draw.ellipse(screen, WHITE, (600, 120, 90, 45))
    pygame.draw.ellipse(screen, WHITE, (640, 110, 80, 45))

# Game loop
running = True
while running:
    clock.tick(FPS)
    
    # Event handling
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and game_over:
                # Restart game
                game_over = False
                score = 0
                lives = 3
                level = 1
                fruits = []
                fall_speed = 4
                spawn_delay = 40
    
    if not game_over:
        # Move basket
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and basket_x > 0:
            basket_x -= basket_speed
        if keys[pygame.K_RIGHT] and basket_x < WIDTH - basket_width:
            basket_x += basket_speed
        
        # Spawn fruits
        spawn_timer += 1
        if spawn_timer >= spawn_delay:
            spawn_timer = 0
            fruit_x = random.randint(fruit_size, WIDTH - fruit_size)
            # 70% good fruits, 30% bombs
            if random.random() < 0.7:
                fruit_type = random.choice(['apple', 'banana', 'orange'])
            else:
                fruit_type = 'bomb'
            fruits.append([fruit_x, -fruit_size, fruit_type])
        
        # Update fruits
        for fruit in fruits[:]:
            fruit[1] += fall_speed
            
            # Check if caught
            if check_catch(basket_x, basket_y, fruit[0], fruit[1]):
                if fruit[2] == 'bomb':
                    lives -= 1
                    if lives <= 0:
                        game_over = True
                else:
                    score += 10
                    # Level up every 100 points
                    if score % 100 == 0:
                        level += 1
                        fall_speed = min(fall_speed + 0.5, 10)
                        spawn_delay = max(spawn_delay - 3, 20)
                fruits.remove(fruit)
            
            # Remove if off screen
            elif fruit[1] > HEIGHT:
                if fruit[2] != 'bomb':  # Lost a good fruit
                    lives -= 1
                    if lives <= 0:
                        game_over = True
                fruits.remove(fruit)
    
    # Drawing
    screen.fill(SKY_BLUE)
    draw_clouds()
    draw_ground()
    
    if not game_over:
        # Draw basket
        draw_basket(basket_x, basket_y)
        
        # Draw fruits
        for fruit in fruits:
            draw_fruit(fruit[0], fruit[1], fruit[2])
        
        # Draw UI
        score_text = font.render(f"Score: {score}", True, BLACK)
        lives_text = font.render(f"Lives: {lives}", True, BLACK)
        level_text = font.render(f"Level: {level}", True, BLACK)
        
        screen.blit(score_text, (10, 10))
        screen.blit(lives_text, (10, 50))
        screen.blit(level_text, (WIDTH - 150, 10))
        
        # Instructions
        inst = font.render("← → to Move", True, WHITE)
        screen.blit(inst, (WIDTH // 2 - 80, HEIGHT - 30))
    else:
        # Game over screen
        game_over_text = big_font.render("GAME OVER!", True, (200, 0, 0))
        score_text = font.render(f"Final Score: {score}", True, BLACK)
        level_text = font.render(f"Reached Level: {level}", True, BLACK)
        restart_text = font.render("Press SPACE to Restart", True, GREEN)
        
        screen.blit(game_over_text, (WIDTH // 2 - 180, HEIGHT // 2 - 100))
        screen.blit(score_text, (WIDTH // 2 - 120, HEIGHT // 2 - 20))
        screen.blit(level_text, (WIDTH // 2 - 140, HEIGHT // 2 + 20))
        screen.blit(restart_text, (WIDTH // 2 - 180, HEIGHT // 2 + 80))
    
    pygame.display.flip()

pygame.quit()
sys.exit()