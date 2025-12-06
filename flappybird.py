import pygame
import random

pygame.init()
screen = pygame.display.set_mode((400, 600))
pygame.display.set_caption("Flappy Dot - Tap to Fly!")
clock = pygame.time.Clock()

# Game variables
bird_y = 300
bird_vel = 0
gravity = 0.5
jump = -10
pipes = []
score = 0
game_over = False
started = False

font = pygame.font.Font(None, 50)

def create_pipe():
    gap = 150
    height = random.randint(150, 400)
    return {'x': 400, 'top': height - gap, 'bottom': height}

pipes.append(create_pipe())

running = True
while running:
    clock.tick(60)
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
            if not game_over:
                bird_vel = jump
                started = True
            else:
                # Restart
                bird_y = 300
                bird_vel = 0
                pipes = [create_pipe()]
                score = 0
                game_over = False
                started = False
    
    if started and not game_over:
        # Bird physics
        bird_vel += gravity
        bird_y += bird_vel
        
        # Move pipes
        for pipe in pipes:
            pipe['x'] -= 3
        
        # Add new pipe
        if pipes[-1]['x'] < 200:
            pipes.append(create_pipe())
        
        # Remove off-screen pipes
        if pipes[0]['x'] < -60:
            pipes.pop(0)
            score += 1
        
        # Check collision
        if bird_y < 0 or bird_y > 600:
            game_over = True
        
        for pipe in pipes:
            if 40 < pipe['x'] < 90:
                if bird_y < pipe['top'] or bird_y > pipe['bottom']:
                    game_over = True
    
    # Draw
    screen.fill((135, 206, 235))
    
    # Draw pipes
    for pipe in pipes:
        pygame.draw.rect(screen, (100, 200, 100), (pipe['x'], 0, 50, pipe['top']))
        pygame.draw.rect(screen, (100, 200, 100), (pipe['x'], pipe['bottom'], 50, 600))
        pygame.draw.rect(screen, (50, 150, 50), (pipe['x'], 0, 50, pipe['top']), 3)
        pygame.draw.rect(screen, (50, 150, 50), (pipe['x'], pipe['bottom'], 50, 600), 3)
    
    # Draw bird (glowing circle)
    pygame.draw.circle(screen, (255, 255, 100), (65, int(bird_y)), 18)
    pygame.draw.circle(screen, (255, 200, 0), (65, int(bird_y)), 15)
    
    # Draw score
    score_text = font.render(str(score), True, (255, 255, 255))
    screen.blit(score_text, (180, 50))
    
    if not started:
        start_text = font.render("TAP TO START", True, (255, 255, 255))
        screen.blit(start_text, (60, 250))
    
    if game_over:
        over_text = font.render("GAME OVER!", True, (255, 50, 50))
        restart_text = font.render("TAP TO RESTART", True, (255, 255, 255))
        screen.blit(over_text, (80, 250))
        screen.blit(restart_text, (40, 320))
    
    pygame.display.flip()

pygame.quit()