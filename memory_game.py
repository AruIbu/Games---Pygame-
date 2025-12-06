import pygame
import random

# Initialize Pygame
pygame.init()

# Game settings
WIDTH, HEIGHT = 600, 600
ROWS, COLS = 4, 4
CARD_SIZE = 120
MARGIN = 20

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (70, 130, 220)
GREEN = (100, 200, 100)
RED = (220, 80, 80)

# Setup window
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Memory Game")
font = pygame.font.Font(None, 60)

# Create card values (8 pairs)
values = list(range(1, 9)) * 2
random.shuffle(values)

# Card states: False = hidden, True = revealed
revealed = [False] * 16
matched = [False] * 16

# Game variables
first_card = None
second_card = None
wait_time = 0

# Main game loop
running = True
clock = pygame.time.Clock()

while running:
    screen.fill(WHITE)
    
    # Handle events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        # Click to reveal cards
        if event.type == pygame.MOUSEBUTTONDOWN and wait_time == 0:
            if first_card is None or second_card is None:
                x, y = event.pos
                col = x // (CARD_SIZE + MARGIN)
                row = y // (CARD_SIZE + MARGIN)
                index = row * COLS + col
                
                # Check valid card click
                if 0 <= index < 16 and not revealed[index] and not matched[index]:
                    revealed[index] = True
                    
                    if first_card is None:
                        first_card = index
                    elif second_card is None and index != first_card:
                        second_card = index
                        wait_time = 60  # Wait 1 second
    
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
            first_card = None
            second_card = None
    
    # Draw cards
    for i in range(16):
        row = i // COLS
        col = i % COLS
        x = col * (CARD_SIZE + MARGIN) + MARGIN
        y = row * (CARD_SIZE + MARGIN) + MARGIN
        
        # Choose color
        if matched[i]:
            color = GREEN
        elif revealed[i]:
            color = BLUE
        else:
            color = RED
        
        # Draw card
        pygame.draw.rect(screen, color, (x, y, CARD_SIZE, CARD_SIZE))
        pygame.draw.rect(screen, BLACK, (x, y, CARD_SIZE, CARD_SIZE), 3)
        
        # Show number if revealed
        if revealed[i] or matched[i]:
            text = font.render(str(values[i]), True, WHITE)
            text_rect = text.get_rect(center=(x + CARD_SIZE // 2, y + CARD_SIZE // 2))
            screen.blit(text, text_rect)
    
    # Check win condition
    if all(matched):
        win_text = font.render("You Win!", True, GREEN)
        screen.blit(win_text, (WIDTH // 2 - 100, HEIGHT // 2 - 30))
    
    pygame.display.flip()
    clock.tick(60)

pygame.quit()