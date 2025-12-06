import pygame
import random

pygame.init()

# Screen
W, H = 800, 600
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Endless Runner")
clock = pygame.time.Clock()

# Colors
SKY = (135, 206, 235)
GROUND = (100, 100, 100)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)

# Player
player_x, player_y = 100, H - 150
player_w, player_h = 40, 60
vel_y = 0
jumping = False
GRAVITY = 0.8
JUMP_POWER = -15

# Obstacles
obstacles = []
OBSTACLE_SPEED = 7
obstacle_timer = 0

# Coins
coins = []
COIN_SPEED = 7
coin_timer = 0

# Game
score = 0
game_over = False
font = pygame.font.Font(None, 48)
small_font = pygame.font.Font(None, 36)

def reset_game():
    global player_y, vel_y, jumping, obstacles, coins, score, game_over, OBSTACLE_SPEED, COIN_SPEED, obstacle_timer, coin_timer
    player_y = H - 150
    vel_y = 0
    jumping = False
    obstacles = []
    coins = []
    score = 0
    game_over = False
    OBSTACLE_SPEED = 7
    COIN_SPEED = 7
    obstacle_timer = 0
    coin_timer = 0

# Game loop
running = True
while running:
    clock.tick(60)
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and not jumping and not game_over:
                vel_y = JUMP_POWER
                jumping = True
            if event.key == pygame.K_r and game_over:
                reset_game()
    
    if not game_over:
        # Player physics
        vel_y += GRAVITY
        player_y += vel_y
        
        if player_y >= H - 150:
            player_y = H - 150
            jumping = False
            vel_y = 0
        
        # Spawn obstacles
        obstacle_timer += 1
        if obstacle_timer > 80:
            obstacles.append([W, H - 120, 40, 60])
            obstacle_timer = 0
        
        # Spawn coins
        coin_timer += 1
        if coin_timer > 50:
            y_pos = random.choice([H - 200, H - 250, H - 150])
            coins.append([W, y_pos, 20])
            coin_timer = 0
        
        # Move and remove obstacles
        for obs in obstacles[:]:
            obs[0] -= OBSTACLE_SPEED
            if obs[0] < -obs[2]:
                obstacles.remove(obs)
                score += 10
        
        # Move and collect coins
        for coin in coins[:]:
            coin[0] -= COIN_SPEED
            if coin[0] < -coin[2]:
                coins.remove(coin)
            # Collision with player
            if (player_x < coin[0] + coin[2] and player_x + player_w > coin[0] and
                player_y < coin[1] + coin[2] and player_y + player_h > coin[1]):
                coins.remove(coin)
                score += 5
        
        # Check collision with obstacles
        for obs in obstacles:
            if (player_x < obs[0] + obs[2] and player_x + player_w > obs[0] and
                player_y < obs[1] + obs[3] and player_y + player_h > obs[1]):
                game_over = True
        
        # Increase difficulty
        OBSTACLE_SPEED += 0.001
        COIN_SPEED += 0.001
    
    # Draw
    screen.fill(SKY)
    pygame.draw.rect(screen, GROUND, (0, H - 100, W, 100))
    
    # Draw player
    pygame.draw.rect(screen, GREEN, (player_x, player_y, player_w, player_h))
    
    # Draw obstacles
    for obs in obstacles:
        pygame.draw.rect(screen, RED, obs)
    
    # Draw coins
    for coin in coins:
        pygame.draw.circle(screen, YELLOW, (int(coin[0] + coin[2]/2), int(coin[1] + coin[2]/2)), coin[2]//2)
    
    # Draw score
    score_text = small_font.render(f"Score: {score}", True, WHITE)
    screen.blit(score_text, (10, 10))
    
    # Game over screen
    if game_over:
        over_text = font.render("GAME OVER!", True, RED)
        restart_text = small_font.render("Press R to Restart", True, WHITE)
        screen.blit(over_text, (W//2 - 150, H//2 - 50))
        screen.blit(restart_text, (W//2 - 140, H//2 + 10))
    
    pygame.display.flip()

pygame.quit()