import pygame
import random
import math

pygame.init()

# Screen
W, H = 600, 800
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Color Drop")
clock = pygame.time.Clock()

# Colors
BG = (20, 20, 30)
COLORS = [(255, 100, 100), (100, 255, 100), (100, 100, 255), (255, 255, 100)]

# Ball
ball_x, ball_y = W // 2, 150
ball_vy = 0
ball_r = 15
ball_color = random.choice(COLORS)
GRAVITY = 0.5
BOUNCE = -12

# Platforms
platforms = []
platform_y = 300
for i in range(10):
    color = random.choice(COLORS)
    gap_angle = random.randint(0, 3) * 90
    platforms.append([platform_y, color, gap_angle, 0])
    platform_y += 150

# Camera
camera_y = 0

# Game
score = 0
game_over = False
font = pygame.font.Font(None, 64)
small_font = pygame.font.Font(None, 40)

def reset_game():
    global ball_x, ball_y, ball_vy, ball_color, platforms, camera_y, score, game_over, platform_y
    ball_x, ball_y = W // 2, 150
    ball_vy = 0
    ball_color = random.choice(COLORS)
    platforms = []
    platform_y = 300
    for i in range(10):
        color = random.choice(COLORS)
        gap_angle = random.randint(0, 3) * 90
        platforms.append([platform_y, color, gap_angle, 0])
        platform_y += 150
    camera_y = 0
    score = 0
    game_over = False

def draw_platform(y, color, gap_angle, rotation):
    center_x, center_y = W // 2, y - camera_y
    if center_y < -100 or center_y > H + 100:
        return
    
    radius = 120
    thickness = 20
    segments = 4
    
    for i in range(segments):
        start_angle = (i * 90 + rotation) % 360
        if abs(start_angle - gap_angle) < 45:
            continue
        
        start_rad = math.radians(start_angle)
        end_rad = math.radians(start_angle + 85)
        
        points = []
        for angle in [start_rad, end_rad]:
            x1 = center_x + (radius - thickness) * math.cos(angle)
            y1 = center_y + (radius - thickness) * math.sin(angle)
            points.append((x1, y1))
        for angle in [end_rad, start_rad]:
            x2 = center_x + radius * math.cos(angle)
            y2 = center_y + radius * math.sin(angle)
            points.append((x2, y2))
        
        pygame.draw.polygon(screen, color, points)

def check_collision(ball_x, ball_y, plat_y, gap_angle, rotation):
    center_x = W // 2
    dx = ball_x - center_x
    dy = ball_y - plat_y
    dist = math.sqrt(dx**2 + dy**2)
    
    if 100 < dist < 125:
        angle = (math.degrees(math.atan2(dy, dx)) - rotation) % 360
        gap_start = (gap_angle - 45) % 360
        gap_end = (gap_angle + 45) % 360
        
        if gap_start < gap_end:
            if gap_start < angle < gap_end:
                return False
        else:
            if angle > gap_start or angle < gap_end:
                return False
        return True
    return False

# Game loop
running = True
while running:
    clock.tick(60)
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and not game_over:
                ball_vy = BOUNCE
            if event.key == pygame.K_r and game_over:
                reset_game()
        if event.type == pygame.MOUSEBUTTONDOWN and not game_over:
            ball_vy = BOUNCE
    
    if not game_over:
        # Move ball
        keys = pygame.mouse.get_pressed()
        mx = pygame.mouse.get_pos()[0]
        if keys[0]:
            ball_x += (mx - ball_x) * 0.15
        
        ball_vy += GRAVITY
        ball_y += ball_vy
        
        # Keep ball in bounds
        if ball_x < ball_r:
            ball_x = ball_r
        if ball_x > W - ball_r:
            ball_x = W - ball_r
        
        # Camera follow
        if ball_y - camera_y < 200:
            camera_y = ball_y - 200
        
        # Rotate platforms
        for plat in platforms:
            plat[3] = (plat[3] + 1) % 360
        
        # Check collisions
        for plat in platforms:
            if abs(ball_y - plat[0]) < 15:
                if check_collision(ball_x, ball_y, plat[0], plat[2], plat[3]):
                    if ball_color == plat[1]:
                        # Pass through same color
                        if ball_vy > 0:
                            score += 10
                            ball_color = random.choice(COLORS)
                    else:
                        game_over = True
        
        # Add new platforms
        if platforms[-1][0] - camera_y < H + 200:
            color = random.choice(COLORS)
            gap_angle = random.randint(0, 3) * 90
            platforms.append([platforms[-1][0] + 150, color, gap_angle, 0])
        
        # Remove old platforms
        platforms = [p for p in platforms if p[0] > camera_y - 200]
        
        # Check fall
        if ball_y - camera_y > H + 100:
            game_over = True
    
    # Draw
    screen.fill(BG)
    
    # Draw platforms
    for plat in platforms:
        draw_platform(plat[0], plat[1], plat[2], plat[3])
    
    # Draw ball
    by = ball_y - camera_y
    pygame.draw.circle(screen, ball_color, (int(ball_x), int(by)), ball_r)
    pygame.draw.circle(screen, (255, 255, 255), (int(ball_x), int(by)), ball_r, 2)
    
    # Draw score
    score_text = small_font.render(f"Score: {score}", True, (255, 255, 255))
    screen.blit(score_text, (10, 10))
    
    # Instructions
    if score == 0 and not game_over:
        hint1 = small_font.render("Click/Hold to Move", True, (200, 200, 200))
        hint2 = small_font.render("Match Colors!", True, (200, 200, 200))
        screen.blit(hint1, (W//2 - 130, H - 150))
        screen.blit(hint2, (W//2 - 100, H - 100))
    
    # Game over
    if game_over:
        over_text = font.render("GAME OVER", True, (255, 100, 100))
        final_score = small_font.render(f"Score: {score}", True, (255, 255, 255))
        restart = small_font.render("Press R to Restart", True, (200, 200, 200))
        screen.blit(over_text, (W//2 - 180, H//2 - 100))
        screen.blit(final_score, (W//2 - 80, H//2 - 30))
        screen.blit(restart, (W//2 - 150, H//2 + 30))
    
    pygame.display.flip()

pygame.quit()