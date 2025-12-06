"""
CANDY CATCHER
A very simple Pygame project for beginners

Controls:
- LEFT / RIGHT arrows: Move basket
- R: Restart (when game over)
- ESC or Q: Quit
"""

import pygame
import random
import sys

# -----------------------------
# 1. Pygame setup
# -----------------------------
pygame.init()

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Candy Catcher")
clock = pygame.time.Clock()

# Colors (R, G, B)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (80, 120, 255)
PINK = (255, 150, 200)
RED = (255, 80, 80)

font_big = pygame.font.Font(None, 72)
font_small = pygame.font.Font(None, 32)

# -----------------------------
# 2. Game data
# -----------------------------

# Player (basket)
player_width = 100
player_height = 20
player_x = SCREEN_WIDTH // 2 - player_width // 2
player_y = SCREEN_HEIGHT - 80
player_speed = 8

# Candy list: each candy is a pygame.Rect
candies = []
candy_width = 30
candy_height = 30
candy_speed_min = 3
candy_speed_max = 6

# For each candy, we also store its vertical speed in a dict: {"rect": Rect, "speed": int}
candy_list = []

score = 0
missed = 0
max_missed = 5
game_over = False

# Timer for spawning candies
spawn_timer = 0
spawn_interval = 40  # frames


# -----------------------------
# 3. Helper functions
# -----------------------------

def spawn_candy():
    """Create one new candy at a random x position at the top."""
    x = random.randint(0, SCREEN_WIDTH - candy_width)
    y = -candy_height
    speed = random.randint(candy_speed_min, candy_speed_max)
    rect = pygame.Rect(x, y, candy_width, candy_height)
    candy_list.append({"rect": rect, "speed": speed})


def reset_game():
    """Reset all game variables."""
    global player_x, score, missed, game_over, candy_list, spawn_timer
    player_x = SCREEN_WIDTH // 2 - player_width // 2
    score = 0
    missed = 0
    game_over = False
    candy_list = []
    spawn_timer = 0


# -----------------------------
# 4. Main loop
# -----------------------------
def main():
    global player_x, game_over, score, missed, spawn_timer

    running = True

    while running:
        clock.tick(FPS)

        # --- Event handling ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE or event.key == pygame.K_q:
                    running = False
                if game_over and event.key == pygame.K_r:
                    reset_game()

        # Get key state for continuous movement
        keys = pygame.key.get_pressed()
        if not game_over:
            if keys[pygame.K_LEFT]:
                player_x -= player_speed
            if keys[pygame.K_RIGHT]:
                player_x += player_speed

        # Keep player inside screen
        if player_x < 0:
            player_x = 0
        if player_x > SCREEN_WIDTH - player_width:
            player_x = SCREEN_WIDTH - player_width

        # --- Update game state ---
        if not game_over:
            # Spawn candies
            spawn_timer += 1
            if spawn_timer >= spawn_interval:
                spawn_timer = 0
                spawn_candy()

            # Player rectangle
            player_rect = pygame.Rect(player_x, player_y, player_width, player_height)

            # Update candies
            for candy in candy_list[:]:
                candy["rect"].y += candy["speed"]

                # Check if caught
                if candy["rect"].colliderect(player_rect):
                    score += 1
                    candy_list.remove(candy)

                # Check if missed (went below screen)
                elif candy["rect"].y > SCREEN_HEIGHT:
                    missed += 1
                    candy_list.remove(candy)
                    if missed >= max_missed:
                        game_over = True

        # --- Drawing ---
        screen.fill((30, 30, 60))  # dark blue background

        # Draw player basket
        pygame.draw.rect(screen, BLUE, (player_x, player_y, player_width, player_height))

        # Draw candies (as pink circles)
        for candy in candy_list:
            rect = candy["rect"]
            center = (rect.x + rect.width // 2, rect.y + rect.height // 2)
            pygame.draw.circle(screen, PINK, center, rect.width // 2)

        # Draw score and missed count
        score_text = font_small.render(f"Score: {score}", True, WHITE)
        screen.blit(score_text, (10, 10))

        missed_text = font_small.render(f"Missed: {missed}/{max_missed}", True, WHITE)
        screen.blit(missed_text, (10, 40))

        # Game over overlay
        if game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(180)
            overlay.fill(BLACK)
            screen.blit(overlay, (0, 0))

            go_text = font_big.render("GAME OVER", True, RED)
            screen.blit(
                go_text,
                (SCREEN_WIDTH // 2 - go_text.get_width() // 2,
                 SCREEN_HEIGHT // 2 - 80)
            )

            final_text = font_small.render(f"Final Score: {score}", True, WHITE)
            screen.blit(
                final_text,
                (SCREEN_WIDTH // 2 - final_text.get_width() // 2,
                 SCREEN_HEIGHT // 2)
            )

            info_text = font_small.render("Press R to Restart, Q/ESC to Quit", True, WHITE)
            screen.blit(
                info_text,
                (SCREEN_WIDTH // 2 - info_text.get_width() // 2,
                 SCREEN_HEIGHT // 2 + 60)
            )

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
