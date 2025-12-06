import pygame
import random
import math

pygame.init()

# Screen
W, H = 800, 600
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Tunnel Rush")
clock = pygame.time.Clock()

# Colors
BG = (10, 10, 20)
NEON_COLORS = [
    (255, 0, 128),   # Pink
    (0, 255, 255),   # Cyan
    (255, 255, 0),   # Yellow
    (128, 0, 255),   # Purple
    (0, 255, 128)    # Green
]

# Player
player_x = 0
player_size = 20
PLAYER_SPEED = 8

# Obstacles
obstacles = []
obstacle_spawn_timer = 0
speed = 5

# Tunnel effect
tunnel_offset = 0
tunnel_rotation = 0

# Game
score = 0
distance = 0
game_over = False
font = pygame.font.Font(None, 56)
small_font = pygame.font.Font(None, 36)

def reset_game():
    global player_x, obstacles, speed, score, distance, game_over, obstacle_spawn_timer
    player_x = 0
    obstacles = []
    speed = 5
    score = 0
    distance = 0
    game_over = False
    obstacle_spawn_timer = 0

def create_obstacle():
    obs_type = random.choice(['vertical', 'horizontal', 'gap'])
    color = random.choice(NEON_COLORS)
    
    if obs_type == 'vertical':
        # Vertical bar
        x = random.choice([-200, -100, 0, 100, 200])
        obstacles.append({
            'type': 'vertical',
            'z': 1000,
            'x': x,
            'width': 40,
            'color': color
        })
    elif obs_type == 'horizontal':
        # Horizontal bar
        y = random.choice([-150, -50, 50, 150])
        obstacles.append({
            'type': 'horizontal',
            'z': 1000,
            'y': y,
            'height': 40,
            'color': color
        })
    else:
        # Gap in tunnel
        side = random.choice(['left', 'right', 'top', 'bottom'])
        obstacles.append({
            'type': 'gap',
            'z': 1000,
            'side': side,
            'color': color
        })

def draw_tunnel():
    # Draw tunnel walls with perspective
    segments = 20
    for i in range(segments):
        z = i * 50 + (tunnel_offset % 50)
        if z > 800:
            continue
        
        # Perspective calculation
        scale = 400 / (z + 200)
        size = int(300 * scale)
        
        if size < 10:
            continue
        
        alpha = int(255 * (1 - z / 1000))
        color = (30 + alpha // 4, 30 + alpha // 4, 50 + alpha // 4)
        
        # Draw tunnel ring
        center = (W // 2, H // 2)
        pygame.draw.circle(screen, color, center, size, 3)

def draw_obstacle(obs):
    z = obs['z']
    if z < 0 or z > 1000:
        return
    
    # Perspective
    scale = 400 / (z + 200)
    alpha = int(255 * (1 - z / 1000))
    color = tuple(int(c * alpha / 255) for c in obs['color'])
    
    if obs['type'] == 'vertical':
        x_screen = W // 2 + int(obs['x'] * scale)
        width = int(obs['width'] * scale)
        height = H
        pygame.draw.rect(screen, color, (x_screen - width // 2, 0, width, height))
    
    elif obs['type'] == 'horizontal':
        y_screen = H // 2 + int(obs['y'] * scale)
        height = int(obs['height'] * scale)
        width = W
        pygame.draw.rect(screen, color, (0, y_screen - height // 2, width, height))
    
    elif obs['type'] == 'gap':
        size = int(300 * scale)
        gap_size = int(120 * scale)
        center = (W // 2, H // 2)
        
        if obs['side'] == 'left':
            pygame.draw.rect(screen, color, (center[0] - size, center[1] - size, gap_size, size * 2))
        elif obs['side'] == 'right':
            pygame.draw.rect(screen, color, (center[0] + size - gap_size, center[1] - size, gap_size, size * 2))
        elif obs['side'] == 'top':
            pygame.draw.rect(screen, color, (center[0] - size, center[1] - size, size * 2, gap_size))
        elif obs['side'] == 'bottom':
            pygame.draw.rect(screen, color, (center[0] - size, center[1] + size - gap_size, size * 2, gap_size))

def check_collision(obs):
    z = obs['z']
    if z > 50 or z < -50:
        return False
    
    if obs['type'] == 'vertical':
        if abs(player_x - obs['x']) < obs['width']:
            return True
    elif obs['type'] == 'horizontal':
        # Player is always at y=0, so check if obstacle blocks center
        if abs(obs['y']) < obs['height']:
            return True
    elif obs['type'] == 'gap':
        margin = 100
        if obs['side'] == 'left' and player_x < -margin:
            return True
        elif obs['side'] == 'right' and player_x > margin:
            return True
        elif obs['side'] == 'top':
            return True  # Player is at center, top gap doesn't matter
        elif obs['side'] == 'bottom':
            return True
    
    return False

# Game loop
running = True
while running:
    dt = clock.tick(60) / 1000
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r and game_over:
                reset_game()
    
    if not game_over:
        # Player movement
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            player_x -= PLAYER_SPEED
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            player_x += PLAYER_SPEED
        
        # Keep player in bounds
        player_x = max(-250, min(250, player_x))
        
        # Spawn obstacles
        obstacle_spawn_timer += 1
        if obstacle_spawn_timer > 40:
            create_obstacle()
            obstacle_spawn_timer = 0
        
        # Move obstacles
        for obs in obstacles:
            obs['z'] -= speed
        
        # Remove old obstacles
        obstacles = [obs for obs in obstacles if obs['z'] > -100]
        
        # Check collisions
        for obs in obstacles:
            if check_collision(obs):
                game_over = True
        
        # Update tunnel
        tunnel_offset += speed
        distance += speed
        score = int(distance / 10)
        
        # Increase difficulty
        speed = min(12, 5 + score / 100)
    
    # Draw
    screen.fill(BG)
    
    # Draw tunnel
    draw_tunnel()
    
    # Draw obstacles
    for obs in obstacles:
        draw_obstacle(obs)
    
    # Draw player (always at center)
    player_screen_x = W // 2 + int(player_x * 400 / 200)
    pygame.draw.circle(screen, (255, 255, 255), (player_screen_x, H // 2), player_size)
    pygame.draw.circle(screen, (200, 200, 255), (player_screen_x, H // 2), player_size - 5)
    
    # Draw score
    score_text = small_font.render(f"Score: {score}", True, (255, 255, 255))
    screen.blit(score_text, (10, 10))
    speed_text = small_font.render(f"Speed: {speed:.1f}", True, (100, 255, 255))
    screen.blit(speed_text, (10, 50))
    
    # Instructions
    if score < 10 and not game_over:
        hint = small_font.render("Arrow Keys / A-D to Move", True, (150, 150, 150))
        screen.blit(hint, (W // 2 - 170, H - 50))
    
    # Game over
    if game_over:
        over_text = font.render("CRASHED!", True, (255, 50, 50))
        final_score = small_font.render(f"Final Score: {score}", True, (255, 255, 255))
        restart = small_font.render("Press R to Restart", True, (200, 200, 200))
        screen.blit(over_text, (W // 2 - 130, H // 2 - 80))
        screen.blit(final_score, (W // 2 - 110, H // 2 - 20))
        screen.blit(restart, (W // 2 - 140, H // 2 + 30))
    
    pygame.display.flip()

pygame.quit()