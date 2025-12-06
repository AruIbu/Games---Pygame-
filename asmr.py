import pygame
import random
import math

pygame.init()

W, H = 800, 900
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("ASMR Ball Drop")
clock = pygame.time.Clock()

# Balls
balls = []
pegs = []
score = 0
multiplier = 1

# Create pegs in triangle pattern
for row in range(12):
    for col in range(row + 3):
        x = W // 2 - (row * 30) + col * 60
        y = 150 + row * 60
        pegs.append({'x': x, 'y': y, 'hit': 0})

# Buckets at bottom
buckets = []
for i in range(9):
    multipliers = [5, 3, 2, 1.5, 1, 1.5, 2, 3, 5]
    buckets.append({
        'x': 100 + i * 75,
        'mult': multipliers[i]
    })

font = pygame.font.Font(None, 72)
small_font = pygame.font.Font(None, 48)

def spawn_ball():
    balls.append({
        'x': W // 2 + random.randint(-10, 10),
        'y': 50,
        'vx': 0,
        'vy': 0,
        'r': 12,
        'color': [random.randint(100, 255) for _ in range(3)],
        'trail': []
    })

running = True
spawn_timer = 0

while running:
    clock.tick(60)
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            spawn_ball()
    
    # Auto spawn
    spawn_timer += 1
    if spawn_timer > 30:
        spawn_ball()
        spawn_timer = 0
    
    # Physics
    for ball in balls[:]:
        ball['vy'] += 0.4  # gravity
        ball['x'] += ball['vx']
        ball['y'] += ball['vy']
        ball['vx'] *= 0.98  # friction
        
        # Trail
        ball['trail'].append((ball['x'], ball['y']))
        if len(ball['trail']) > 15:
            ball['trail'].pop(0)
        
        # Peg collision
        for peg in pegs:
            dx = ball['x'] - peg['x']
            dy = ball['y'] - peg['y']
            dist = math.sqrt(dx*dx + dy*dy)
            
            if dist < ball['r'] + 8:
                # Bounce
                angle = math.atan2(dy, dx)
                ball['vx'] = math.cos(angle) * 3
                ball['vy'] = math.sin(angle) * 3
                peg['hit'] = 20
        
        # Bucket collision
        if ball['y'] > H - 100:
            for bucket in buckets:
                if bucket['x'] < ball['x'] < bucket['x'] + 60:
                    score += int(100 * bucket['mult'])
                    multiplier = bucket['mult']
                    balls.remove(ball)
                    break
            else:
                if ball['y'] > H + 50:
                    balls.remove(ball)
    
    # Decay peg hits
    for peg in pegs:
        if peg['hit'] > 0:
            peg['hit'] -= 1
    
    # Draw
    screen.fill((15, 15, 25))
    
    # Glow effect
    for ball in balls:
        for i, (tx, ty) in enumerate(ball['trail']):
            alpha = int(255 * (i / len(ball['trail'])))
            size = int(ball['r'] * (i / len(ball['trail'])))
            s = pygame.Surface((size*4, size*4), pygame.SRCALPHA)
            color = (*ball['color'], alpha // 3)
            pygame.draw.circle(s, color, (size*2, size*2), size*2)
            screen.blit(s, (int(tx) - size*2, int(ty) - size*2))
    
    # Pegs
    for peg in pegs:
        glow = peg['hit']
        color = (100 + glow*5, 100 + glow*7, 200 + glow*2)
        size = 8 + glow // 4
        pygame.draw.circle(screen, color, (peg['x'], peg['y']), size)
        if glow > 0:
            pygame.draw.circle(screen, (255, 255, 255), (peg['x'], peg['y']), size + 5, 2)
    
    # Balls
    for ball in balls:
        # Outer glow
        s = pygame.Surface((ball['r']*6, ball['r']*6), pygame.SRCALPHA)
        pygame.draw.circle(s, (*ball['color'], 50), (ball['r']*3, ball['r']*3), ball['r']*3)
        screen.blit(s, (int(ball['x']) - ball['r']*3, int(ball['y']) - ball['r']*3))
        
        # Ball
        pygame.draw.circle(screen, ball['color'], (int(ball['x']), int(ball['y'])), ball['r'])
        pygame.draw.circle(screen, (255, 255, 255), (int(ball['x']), int(ball['y'])), ball['r'], 2)
    
    # Buckets
    for bucket in buckets:
        height = 80
        color = (50, 200, 50) if bucket['mult'] >= 3 else (200, 200, 50) if bucket['mult'] >= 2 else (150, 150, 150)
        pygame.draw.rect(screen, color, (bucket['x'], H - height, 60, height))
        pygame.draw.rect(screen, (255, 255, 255), (bucket['x'], H - height, 60, height), 3)
        
        mult_text = small_font.render(f"x{bucket['mult']}", True, (255, 255, 255))
        screen.blit(mult_text, (bucket['x'] + 5, H - 60))
    
    # Score
    score_text = font.render(f"{score}", True, (255, 255, 255))
    screen.blit(score_text, (20, 20))
    
    pygame.display.flip()

pygame.quit()