import pygame
import random

pygame.init()

# Screen
W, H = 500, 700
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Stack Tower")
clock = pygame.time.Clock()

# Colors
BG = (52, 73, 94)
COLORS = [
    (231, 76, 60), (46, 204, 113), (52, 152, 219),
    (155, 89, 182), (241, 196, 15), (230, 126, 34),
    (26, 188, 156), (236, 100, 75), (52, 73, 94)
]

# Game
blocks = []
current_block = None
direction = 1
speed = 3
camera_y = 0
score = 0
game_over = False
perfect_count = 0

font = pygame.font.Font(None, 72)
small_font = pygame.font.Font(None, 40)

def create_first_block():
    return {
        'x': W // 2 - 75,
        'y': H - 100,
        'width': 150,
        'height': 30,
        'color': random.choice(COLORS)
    }

def create_moving_block():
    global direction, speed
    last = blocks[-1]
    
    # Start from side
    if direction == 1:
        x = -150
    else:
        x = W
    
    return {
        'x': x,
        'y': last['y'] - 35,
        'width': last['width'],
        'height': 30,
        'color': random.choice(COLORS),
        'moving': True
    }

def reset_game():
    global blocks, current_block, direction, speed, camera_y, score, game_over, perfect_count
    blocks = [create_first_block()]
    current_block = create_moving_block()
    direction = 1
    speed = 3
    camera_y = 0
    score = 0
    game_over = False
    perfect_count = 0

# Initialize
reset_game()

# Game loop
running = True
while running:
    clock.tick(60)
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
            if game_over:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                    reset_game()
            else:
                # Place block
                if current_block:
                    last = blocks[-1]
                    current = current_block
                    
                    # Check overlap
                    left_edge = max(current['x'], last['x'])
                    right_edge = min(current['x'] + current['width'], 
                                   last['x'] + last['width'])
                    overlap = right_edge - left_edge
                    
                    if overlap <= 0:
                        # Missed completely
                        game_over = True
                    else:
                        # Calculate new block
                        new_block = {
                            'x': left_edge,
                            'y': current['y'],
                            'width': overlap,
                            'height': 30,
                            'color': current['color'],
                            'moving': False
                        }
                        blocks.append(new_block)
                        
                        # Check perfect stack
                        if abs(overlap - last['width']) < 5:
                            perfect_count += 1
                            score += 10 + perfect_count * 2
                        else:
                            perfect_count = 0
                            score += 10
                        
                        # Increase difficulty
                        if score % 50 == 0:
                            speed = min(8, speed + 0.5)
                        
                        # Camera follow
                        if len(blocks) > 5:
                            camera_y = blocks[-1]['y'] - H + 200
                        
                        # Create new moving block
                        direction *= -1
                        current_block = create_moving_block()
    
    if not game_over and current_block:
        # Move current block
        current_block['x'] += speed * direction
        
        # Reverse at edges
        if current_block['x'] > W or current_block['x'] + current_block['width'] < 0:
            direction *= -1
    
    # Draw
    screen.fill(BG)
    
    # Draw blocks
    for block in blocks:
        y_pos = block['y'] - camera_y
        if -50 < y_pos < H + 50:
            pygame.draw.rect(screen, block['color'], 
                           (block['x'], y_pos, block['width'], block['height']))
            # Shine effect
            pygame.draw.rect(screen, (255, 255, 255), 
                           (block['x'], y_pos, block['width'], 5), 0)
    
    # Draw current moving block
    if current_block and not game_over:
        y_pos = current_block['y'] - camera_y
        pygame.draw.rect(screen, current_block['color'],
                       (current_block['x'], y_pos, 
                        current_block['width'], current_block['height']))
        pygame.draw.rect(screen, (255, 255, 255),
                       (current_block['x'], y_pos, current_block['width'], 5), 0)
    
    # Draw score
    score_text = small_font.render(f"Score: {score}", True, (255, 255, 255))
    screen.blit(score_text, (10, 10))
    
    # Perfect combo
    if perfect_count > 0 and not game_over:
        combo_text = small_font.render(f"PERFECT x{perfect_count}!", True, (255, 215, 0))
        screen.blit(combo_text, (W // 2 - 100, 60))
    
    # Instructions
    if score == 0 and not game_over:
        hint = small_font.render("Click to Stack!", True, (200, 200, 200))
        screen.blit(hint, (W // 2 - 100, H // 2))
    
    # Game over
    if game_over:
        # Darken screen
        overlay = pygame.Surface((W, H))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))
        
        over_text = font.render("GAME OVER", True, (231, 76, 60))
        final_score = small_font.render(f"Final Score: {score}", True, (255, 255, 255))
        restart = small_font.render("Press R to Restart", True, (200, 200, 200))
        
        screen.blit(over_text, (W // 2 - 180, H // 2 - 100))
        screen.blit(final_score, (W // 2 - 120, H // 2 - 20))
        screen.blit(restart, (W // 2 - 140, H // 2 + 40))
    
    pygame.display.flip()

pygame.quit()