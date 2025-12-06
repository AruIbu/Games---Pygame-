import pygame
import random

pygame.init()
screen = pygame.display.set_mode((600, 600))
pygame.display.set_caption("Color Match - Press the RIGHT Key!")
clock = pygame.time.Clock()

# Colors
colors = {'RED': (255, 50, 50), 'BLUE': (50, 100, 255), 'GREEN': (50, 255, 50), 
          'YELLOW': (255, 255, 50), 'PURPLE': (200, 50, 255), 'ORANGE': (255, 150, 50)}
color_names = list(colors.keys())

# Game state
score = 0
time_left = 30
display_color = random.choice(color_names)
text_color = random.choice(color_names)
font = pygame.font.Font(None, 80)
small_font = pygame.font.Font(None, 40)

running = True
timer = 0
game_over = False

while running:
    clock.tick(60)
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and not game_over:
            correct = (display_color == text_color)
            
            if (event.key == pygame.K_RIGHT and correct) or (event.key == pygame.K_LEFT and not correct):
                score += 1
                display_color = random.choice(color_names)
                text_color = random.choice(color_names)
            else:
                score = max(0, score - 1)
        
        if event.type == pygame.KEYDOWN and game_over and event.key == pygame.K_SPACE:
            score = 0
            time_left = 30
            game_over = False
            display_color = random.choice(color_names)
            text_color = random.choice(color_names)
    
    if not game_over:
        timer += 1
        if timer >= 60:
            timer = 0
            time_left -= 1
            if time_left <= 0:
                game_over = True
    
    # Draw
    screen.fill((40, 40, 60))
    
    if not game_over:
        # Main word
        word = font.render(display_color, True, colors[text_color])
        screen.blit(word, (300 - word.get_width()//2, 250))
        
        # Instructions
        inst = small_font.render("Does the COLOR match the WORD?", True, (255, 255, 255))
        screen.blit(inst, (300 - inst.get_width()//2, 150))
        
        left = small_font.render("← NO", True, (255, 100, 100))
        right = small_font.render("YES →", True, (100, 255, 100))
        screen.blit(left, (100, 400))
        screen.blit(right, (420, 400))
        
        # Score and time
        score_text = small_font.render(f"Score: {score}", True, (255, 255, 255))
        time_text = small_font.render(f"Time: {time_left}", True, (255, 255, 100))
        screen.blit(score_text, (20, 20))
        screen.blit(time_text, (480, 20))
    else:
        # Game over
        over = font.render("GAME OVER!", True, (255, 100, 100))
        final = small_font.render(f"Final Score: {score}", True, (255, 255, 255))
        restart = small_font.render("Press SPACE to Restart", True, (100, 255, 100))
        
        screen.blit(over, (300 - over.get_width()//2, 200))
        screen.blit(final, (300 - final.get_width()//2, 300))
        screen.blit(restart, (300 - restart.get_width()//2, 400))
    
    pygame.display.flip()

pygame.quit()