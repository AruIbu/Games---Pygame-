import pygame
import random
import time

# Initialize Pygame
pygame.init()

# Game settings
WIDTH, HEIGHT = 700, 750
ROWS, COLS = 4, 4
CARD_SIZE = 140
MARGIN = 20
TOP_MARGIN = 100

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (52, 152, 219)
GREEN = (46, 204, 113)
RED = (231, 76, 60)
PURPLE = (155, 89, 182)
DARK_GRAY = (52, 73, 94)
LIGHT_GRAY = (189, 195, 199)
YELLOW = (241, 196, 15)
ORANGE = (230, 126, 34)
PINK = (255, 118, 188)

# Setup window
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Memory Matching Game")
font = pygame.font.Font(None, 50)
small_font = pygame.font.Font(None, 40)
tiny_font = pygame.font.Font(None, 30)

# Card objects with colors (8 pairs)
objects = [
    ('STAR', YELLOW),
    ('HEART', PINK),
    ('BALL', ORANGE),
    ('CAR', BLUE),
    ('TREE', GREEN),
    ('MOON', YELLOW),
    ('SUN', ORANGE),
    ('FISH', BLUE)
]
values = objects * 2
random.shuffle(values)

# Card states
revealed = [False] * 16
matched = [False] * 16

# Game variables
first_card = None
second_card = None
wait_time = 0
lives = 5
start_time = time.time()
game_over = False
won = False

# Main game loop
running = True
clock = pygame.time.Clock()

while running:
    # Calculate elapsed time
    if not game_over and not won:
        elapsed_time = int(time.time() - start_time)
    
    screen.fill(DARK_GRAY)
    
    # Draw top panel
    pygame.draw.rect(screen, PURPLE, (0, 0, WIDTH, TOP_MARGIN))
    
    # Draw timer
    time_text = small_font.render(f"Time: {elapsed_time}s", True, WHITE)
    screen.blit(time_text, (20, 30))
    
    # Draw lives
    lives_text = small_font.render(f"Lives: ", True, WHITE)
    screen.blit(lives_text, (WIDTH - 250, 30))
    
    for i in range(lives):
        pygame.draw.circle(screen, RED, (WIDTH - 150 + i * 35, 50), 12)
    
    # Handle events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        # Click to reveal cards
        if event.type == pygame.MOUSEBUTTONDOWN and wait_time == 0 and not game_over and not won:
            if first_card is None or second_card is None:
                x, y = event.pos
                
                # Adjust for top margin
                if y > TOP_MARGIN:
                    col = x // (CARD_SIZE + MARGIN)
                    row = (y - TOP_MARGIN) // (CARD_SIZE + MARGIN)
                    index = row * COLS + col
                    
                    # Check valid card click
                    if 0 <= index < 16 and not revealed[index] and not matched[index]:
                        revealed[index] = True
                        
                        if first_card is None:
                            first_card = index
                        elif second_card is None and index != first_card:
                            second_card = index
                            wait_time = 45  # Wait 0.75 seconds
    
    # Check for matches
    if wait_time > 0:
        wait_time -= 1
        if wait_time == 0 and first_card is not None and second_card is not None:
            if values[first_card] == values[second_card]:
                matched[first_card] = True
                matched[second_card] = True
            else:
                revealed[first_card] = False
                revealed[second_card] = False
                lives -= 1  # Lose a life
                
                if lives == 0:
                    game_over = True
            
            first_card = None
            second_card = None
    
    # Draw cards
    for i in range(16):
        row = i // COLS
        col = i % COLS
        x = col * (CARD_SIZE + MARGIN) + MARGIN
        y = row * (CARD_SIZE + MARGIN) + MARGIN + TOP_MARGIN
        
        # Choose color
        if matched[i]:
            color = GREEN
        elif revealed[i]:
            color = WHITE
        else:
            color = LIGHT_GRAY
        
        # Draw card with shadow
        pygame.draw.rect(screen, BLACK, (x + 5, y + 5, CARD_SIZE, CARD_SIZE), border_radius=15)
        pygame.draw.rect(screen, color, (x, y, CARD_SIZE, CARD_SIZE), border_radius=15)
        pygame.draw.rect(screen, DARK_GRAY, (x, y, CARD_SIZE, CARD_SIZE), 4, border_radius=15)
        
        # Show object if revealed
        if revealed[i] or matched[i]:
            obj_name, obj_color = values[i]
            text = font.render(obj_name, True, obj_color)
            text_rect = text.get_rect(center=(x + CARD_SIZE // 2, y + CARD_SIZE // 2))
            screen.blit(text, text_rect)
        else:
            # Draw question mark on hidden cards
            question = font.render("?", True, DARK_GRAY)
            question_rect = question.get_rect(center=(x + CARD_SIZE // 2, y + CARD_SIZE // 2))
            screen.blit(question, question_rect)
    
    # Check win condition
    if all(matched) and not won:
        won = True
    
    # Display win message
    if won:
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))
        
        win_text = font.render("YOU WIN!", True, GREEN)
        win_rect = win_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 50))
        screen.blit(win_text, win_rect)
        
        time_text = small_font.render(f"Time: {elapsed_time} seconds", True, WHITE)
        time_rect = time_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 30))
        screen.blit(time_text, time_rect)
    
    # Display game over message
    if game_over:
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))
        
        lose_text = font.render("GAME OVER!", True, RED)
        lose_rect = lose_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 30))
        screen.blit(lose_text, lose_rect)
        
        retry_text = small_font.render("No lives left!", True, WHITE)
        retry_rect = retry_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 30))
        screen.blit(retry_text, retry_rect)
    
    pygame.display.flip()
    clock.tick(60)

pygame.quit()