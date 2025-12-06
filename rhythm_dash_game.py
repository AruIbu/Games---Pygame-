import pygame
import random
import math

pygame.init()

# Screen
W, H = 900, 600
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Rhythm Dash")
clock = pygame.time.Clock()

# Colors
BG = (20, 20, 40)
GROUND = (40, 40, 80)
PLAYER = (0, 255, 200)
SPIKE = (255, 50, 80)
BLOCK = (255, 180, 50)
PLATFORM = (100, 100, 255)

# Player
player_x, player_y = 150, H - 200
player_size = 30
vel_y = 0
on_ground = False
GRAVITY = 1.2
JUMP = -18

# Obstacles
obstacles = []
SCROLL_SPEED = 8

# Effects
particles = []
trail = []
bg_pulse = 0

# Game
score = 0
distance = 0
attempts = 1
game_over = False
font = pygame.font.Font(None, 64)
small_font = pygame.font.Font(None, 36)

# Level patterns
patterns = [
    ['spike'],
    ['spike', 'gap', 'spike'],
    ['block', 'gap', 'spike'],
    ['spike', 'spike'],
    ['block', 'spike'],
    ['platform'],
]

def create_particle(x, y, color):
    for _ in range(8):
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(2, 6)
        particles.append({
            'x': x,
            'y': y,
            'vx': math.cos(angle) * speed,
            'vy': math.sin(angle) * speed,
            'life': 30,
            'color': color
        })

def spawn_obstacle():
    pattern = random.choice(patterns)
    base_x = W + 50
    
    for i, obs_type in enumerate(pattern):
        x = base_x + i * 150
        
        if obs_type == 'spike':
            obstacles.append({
                'type': 'spike',
                'x': x,
                'y': H - 150,
                'size': 40
            })
        elif obs_type == 'block':
            obstacles.append({
                'type': 'block',
                'x': x,
                'y': H - 200,
                'width': 40,
                'height': 50
            })
        elif obs_type == 'platform':
            obstacles.append({
                'type': 'platform',
                'x': x,
                'y': H - 280,
                'width': 100,
                'height': 20
            })

def reset_game():
    global player_y, vel_y, on_ground, obstacles, score, distance, game_over, particles, trail, attempts
    player_y = H - 200
    vel_y = 0
    on_ground = False
    obstacles = []
    score = 0
    distance = 0
    game_over = False
    particles = []
    trail = []
    attempts += 1

# Initial obstacles
for i in range(3):
    spawn_obstacle()

# Game loop
running = True
while running:
    dt = clock.tick(60)
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if (event.key == pygame.K_SPACE or event.key == pygame.K_UP) and not game_over:
                if on_ground:
                    vel_y = JUMP
                    on_ground = False
                    create_particle(player_x, player_y + player_size, PLAYER)
            if event.key == pygame.K_r and game_over:
                reset_game()
        if event.type == pygame.MOUSEBUTTONDOWN and not game_over:
            if on_ground:
                vel_y = JUMP
                on_ground = False
                create_particle(player_x, player_y + player_size, PLAYER)
    
    if not game_over:
        # Player physics
        vel_y += GRAVITY
        player_y += vel_y
        
        # Ground collision
        ground_level = H - 200
        if player_y >= ground_level:
            player_y = ground_level
            vel_y = 0
            on_ground = True
        
        # Move obstacles
        for obs in obstacles:
            obs['x'] -= SCROLL_SPEED
        
        # Spawn new obstacles
        if obstacles and obstacles[-1]['x'] < W - 300:
            spawn_obstacle()
        
        # Remove off-screen obstacles
        obstacles = [obs for obs in obstacles if obs['x'] > -200]
        
        # Check collisions
        player_rect = pygame.Rect(player_x, player_y, player_size, player_size)
        
        for obs in obstacles:
            if obs['type'] == 'spike':
                # Triangle collision (approximate with rect)
                spike_rect = pygame.Rect(obs['x'], obs['y'], obs['size'], obs['size'])
                if player_rect.colliderect(spike_rect):
                    game_over = True
                    create_particle(player_x, player_y, SPIKE)
            
            elif obs['type'] == 'block':
                block_rect = pygame.Rect(obs['x'], obs['y'], obs['width'], obs['height'])
                if player_rect.colliderect(block_rect):
                    game_over = True
                    create_particle(player_x, player_y, BLOCK)
            
            elif obs['type'] == 'platform':
                platform_rect = pygame.Rect(obs['x'], obs['y'], obs['width'], obs['height'])
                # Land on platform
                if (player_rect.colliderect(platform_rect) and 
                    vel_y > 0 and 
                    player_y < obs['y'] + 10):
                    player_y = obs['y'] - player_size
                    vel_y = 0
                    on_ground = True
        
        # Update particles
        for p in particles[:]:
            p['x'] += p['vx']
            p['y'] += p['vy']
            p['vy'] += 0.3
            p['life'] -= 1
            if p['life'] <= 0:
                particles.remove(p)
        
        # Trail effect
        trail.append({'x': player_x, 'y': player_y, 'alpha': 255})
        trail = [t for t in trail if t['alpha'] > 0]
        for t in trail:
            t['alpha'] -= 15
        
        # Score
        distance += SCROLL_SPEED
        score = int(distance / 10)
        
        # Background pulse
        bg_pulse = (bg_pulse + 2) % 360
    
    # Draw
    pulse_color = int(20 + 10 * math.sin(math.radians(bg_pulse)))
    screen.fill((pulse_color, pulse_color, pulse_color + 40))
    
    # Ground
    pygame.draw.rect(screen, GROUND, (0, H - 150, W, 150))
    
    # Grid effect
    for i in range(0, W, 50):
        x = (i - (distance % 50)) 
        pygame.draw.line(screen, (60, 60, 100), (x, H - 150), (x, H), 1)
    
    # Trail
    for t in trail:
        alpha = max(0, t['alpha'])
        color = (*PLAYER, alpha)
        s = pygame.Surface((player_size, player_size), pygame.SRCALPHA)
        s.fill(color)
        screen.blit(s, (t['x'], t['y']))
    
    # Player
    pygame.draw.rect(screen, (255, 255, 255), 
                    (player_x - 2, player_y - 2, player_size + 4, player_size + 4), 3)
    pygame.draw.rect(screen, PLAYER, (player_x, player_y, player_size, player_size))
    
    # Obstacles
    for obs in obstacles:
        if obs['type'] == 'spike':
            # Draw triangle
            points = [
                (obs['x'] + obs['size'] // 2, obs['y']),
                (obs['x'], obs['y'] + obs['size']),
                (obs['x'] + obs['size'], obs['y'] + obs['size'])
            ]
            pygame.draw.polygon(screen, SPIKE, points)
            pygame.draw.polygon(screen, (255, 100, 120), points, 3)
        
        elif obs['type'] == 'block':
            pygame.draw.rect(screen, BLOCK, 
                           (obs['x'], obs['y'], obs['width'], obs['height']))
            pygame.draw.rect(screen, (255, 200, 100), 
                           (obs['x'], obs['y'], obs['width'], obs['height']), 3)
        
        elif obs['type'] == 'platform':
            pygame.draw.rect(screen, PLATFORM, 
                           (obs['x'], obs['y'], obs['width'], obs['height']))
            pygame.draw.rect(screen, (150, 150, 255), 
                           (obs['x'], obs['y'], obs['width'], obs['height']), 2)
    
    # Particles
    for p in particles:
        alpha = int(255 * (p['life'] / 30))
        size = int(6 * (p['life'] / 30))
        color = (*p['color'][:3], alpha)
        s = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, color, (size, size), size)
        screen.blit(s, (int(p['x']) - size, int(p['y']) - size))
    
    # UI
    score_text = small_font.render(f"{score}%", True, (255, 255, 255))
    screen.blit(score_text, (10, 10))
    
    attempt_text = small_font.render(f"Attempt {attempts}", True, (150, 150, 150))
    screen.blit(attempt_text, (10, 50))
    
    # Instructions
    if score < 10 and not game_over:
        hint = small_font.render("SPACE / Click to Jump", True, (200, 200, 200))
        screen.blit(hint, (W // 2 - 160, 20))
    
    # Game over
    if game_over:
        overlay = pygame.Surface((W, H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))
        
        over_text = font.render("CRASHED!", True, SPIKE)
        progress_text = small_font.render(f"Progress: {score}%", True, (255, 255, 255))
        restart = small_font.render("Press R to Restart", True, (200, 200, 200))
        
        screen.blit(over_text, (W // 2 - 150, H // 2 - 100))
        screen.blit(progress_text, (W // 2 - 100, H // 2 - 30))
        screen.blit(restart, (W // 2 - 140, H // 2 + 30))
    
    pygame.display.flip()

pygame.quit()