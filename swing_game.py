import pygame
import math
import random

pygame.init()

# Screen
W, H = 900, 600
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Swing Master")
clock = pygame.time.Clock()

# Colors
SKY = (135, 206, 250)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 50, 50)
BLUE = (50, 150, 255)
YELLOW = (255, 220, 0)

# Player
player_x, player_y = 200, 300
player_vx, player_vy = 5, 0
player_r = 15
GRAVITY = 0.4

# Swing
hooked = False
hook_x, hook_y = 0, 0
rope_length = 0

# Hooks
hooks = []
for i in range(8):
    x = 300 + i * 200
    y = random.randint(150, 350)
    hooks.append([x, y])

# Camera
camera_x = 0

# Game
score = 0
game_over = False
font = pygame.font.Font(None, 48)
small_font = pygame.font.Font(None, 36)

def reset_game():
    global player_x, player_y, player_vx, player_vy, hooked, hooks, camera_x, score, game_over
    player_x, player_y = 200, 300
    player_vx, player_vy = 5, 0
    hooked = False
    hooks = []
    for i in range(8):
        x = 300 + i * 200
        y = random.randint(150, 350)
        hooks.append([x, y])
    camera_x = 0
    score = 0
    game_over = False

# Game loop
running = True
while running:
    clock.tick(60)
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN and not game_over:
            if not hooked:
                # Find nearest hook
                mx, my = event.pos
                mx += camera_x
                closest = None
                min_dist = 200
                for hook in hooks:
                    dist = math.sqrt((hook[0] - player_x)**2 + (hook[1] - player_y)**2)
                    if dist < min_dist:
                        min_dist = dist
                        closest = hook
                if closest:
                    hooked = True
                    hook_x, hook_y = closest
                    rope_length = min_dist
                    player_vx = 0
                    player_vy = 0
            else:
                hooked = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r and game_over:
                reset_game()
    
    if not game_over:
        if hooked:
            # Swing physics
            dx = player_x - hook_x
            dy = player_y - hook_y
            angle = math.atan2(dy, dx)
            
            # Tension
            dist = math.sqrt(dx**2 + dy**2)
            tension = (dist - rope_length) * 0.5
            player_vx -= tension * math.cos(angle)
            player_vy -= tension * math.sin(angle)
            
            # Gravity tangent
            player_vx += GRAVITY * math.sin(angle) * 0.5
            player_vy -= GRAVITY * math.cos(angle) * 0.5
            
            # Damping
            player_vx *= 0.99
            player_vy *= 0.99
        else:
            # Free fall
            player_vy += GRAVITY
            player_vx *= 0.995
        
        # Update position
        player_x += player_vx
        player_y += player_vy
        
        # Camera follow
        if player_x - camera_x > W // 2:
            camera_x = player_x - W // 2
        
        # Add new hooks
        if hooks[-1][0] - camera_x < W + 300:
            x = hooks[-1][0] + 200
            y = random.randint(150, 350)
            hooks.append([x, y])
        
        # Remove old hooks
        hooks = [h for h in hooks if h[0] > camera_x - 100]
        
        # Score
        score = max(score, int((player_x - 200) / 10))
        
        # Check death
        if player_y > H + 50 or player_y < -50:
            game_over = True
    
    # Draw
    screen.fill(SKY)
    
    # Ground indicator
    pygame.draw.line(screen, (100, 200, 100), (0, H - 50), (W, H - 50), 3)
    
    # Draw hooks
    for hook in hooks:
        sx = hook[0] - camera_x
        if -50 < sx < W + 50:
            pygame.draw.circle(screen, BLACK, (int(sx), hook[1]), 8)
            pygame.draw.circle(screen, YELLOW, (int(sx), hook[1]), 5)
    
    # Draw rope
    if hooked:
        px = player_x - camera_x
        hx = hook_x - camera_x
        pygame.draw.line(screen, WHITE, (hx, hook_y), (int(px), int(player_y)), 2)
    
    # Draw player
    px = player_x - camera_x
    pygame.draw.circle(screen, RED, (int(px), int(player_y)), player_r)
    pygame.draw.circle(screen, BLACK, (int(px), int(player_y)), player_r, 2)
    
    # Draw UI
    score_text = small_font.render(f"Score: {score}", True, BLACK)
    screen.blit(score_text, (10, 10))
    
    if not hooked and not game_over:
        hint = small_font.render("Click to Hook!", True, BLACK)
        screen.blit(hint, (W//2 - 100, 50))
    
    # Game over
    if game_over:
        over_text = font.render("GAME OVER!", True, RED)
        score_text2 = small_font.render(f"Final Score: {score}", True, BLACK)
        restart_text = small_font.render("Press R to Restart", True, BLACK)
        screen.blit(over_text, (W//2 - 150, H//2 - 80))
        screen.blit(score_text2, (W//2 - 120, H//2 - 20))
        screen.blit(restart_text, (W//2 - 140, H//2 + 30))
    
    pygame.display.flip()

pygame.quit()