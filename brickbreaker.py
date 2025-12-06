import pygame
import random

pygame.init()
screen = pygame.display.set_mode((600, 700))
pygame.display.set_caption("Brick Breaker - Destroy All Bricks!")
clock = pygame.time.Clock()

# Paddle
paddle_x = 250
paddle_w = 100
paddle_h = 15
paddle_speed = 8

# Ball
ball_x = 300
ball_y = 400
ball_dx = 4 * random.choice([-1, 1])
ball_dy = -4
ball_size = 10

# Bricks
bricks = []
colors = [(255, 100, 100), (100, 255, 100), (100, 150, 255), (255, 255, 100), (255, 150, 255)]
for row in range(5):
    for col in range(10):
        brick = {'x': col * 60, 'y': row * 30 + 50, 'color': colors[row], 'alive': True}
        bricks.append(brick)

score = 0
game_over = False
won = False
font = pygame.font.Font(None, 40)

running = True
while running:
    clock.tick(60)
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and (game_over or won):
            if event.key == pygame.K_SPACE:
                # Restart
                paddle_x = 250
                ball_x = 300
                ball_y = 400
                ball_dx = 4 * random.choice([-1, 1])
                ball_dy = -4
                score = 0
                game_over = False
                won = False
                for brick in bricks:
                    brick['alive'] = True
    
    if not game_over and not won:
        # Move paddle
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and paddle_x > 0:
            paddle_x -= paddle_speed
        if keys[pygame.K_RIGHT] and paddle_x < 600 - paddle_w:
            paddle_x += paddle_speed
        
        # Move ball
        ball_x += ball_dx
        ball_y += ball_dy
        
        # Ball wall collision
        if ball_x <= ball_size or ball_x >= 600 - ball_size:
            ball_dx = -ball_dx
        if ball_y <= ball_size:
            ball_dy = -ball_dy
        
        # Ball paddle collision
        if (paddle_x < ball_x < paddle_x + paddle_w and 
            600 < ball_y < 620):
            ball_dy = -abs(ball_dy)
            # Add spin based on where ball hits paddle
            hit_pos = (ball_x - paddle_x) / paddle_w
            ball_dx = (hit_pos - 0.5) * 10
        
        # Ball falls off
        if ball_y > 700:
            game_over = True
        
        # Ball brick collision
        for brick in bricks:
            if brick['alive']:
                if (brick['x'] < ball_x < brick['x'] + 60 and 
                    brick['y'] < ball_y < brick['y'] + 30):
                    brick['alive'] = False
                    ball_dy = -ball_dy
                    score += 10
                    break
        
        # Check win
        if all(not brick['alive'] for brick in bricks):
            won = True
    
    # Draw
    screen.fill((20, 20, 40))
    
    # Draw bricks
    for brick in bricks:
        if brick['alive']:
            pygame.draw.rect(screen, brick['color'], (brick['x'], brick['y'], 58, 28))
            pygame.draw.rect(screen, (255, 255, 255), (brick['x'], brick['y'], 58, 28), 2)
    
    # Draw paddle
    pygame.draw.rect(screen, (100, 200, 255), (paddle_x, 600, paddle_w, paddle_h))
    pygame.draw.rect(screen, (150, 230, 255), (paddle_x, 600, paddle_w, paddle_h), 3)
    
    # Draw ball
    pygame.draw.circle(screen, (255, 255, 255), (int(ball_x), int(ball_y)), ball_size)
    pygame.draw.circle(screen, (200, 200, 255), (int(ball_x), int(ball_y)), ball_size - 2)
    
    # Draw score
    score_text = font.render(f"Score: {score}", True, (255, 255, 255))
    screen.blit(score_text, (10, 650))
    
    # Game over or win
    if game_over:
        over = font.render("GAME OVER!", True, (255, 100, 100))
        restart = font.render("Press SPACE to Restart", True, (255, 255, 255))
        screen.blit(over, (200, 300))
        screen.blit(restart, (130, 360))
    
    if won:
        win_text = font.render("YOU WIN!", True, (100, 255, 100))
        restart = font.render("Press SPACE to Play Again", True, (255, 255, 255))
        screen.blit(win_text, (220, 300))
        screen.blit(restart, (110, 360))
    
    pygame.display.flip()

pygame.quit()