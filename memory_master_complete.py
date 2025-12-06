"""
Memory Master - Complete Card Matching Game
A professional memory game with animations, particles, and sound effects

Author: Workshop Instructor
Date: December 2025
"""

import pygame
import random
import sys
import time

# Initialize Pygame
pygame.init()
pygame.mixer.init()

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 700
FPS = 60

# Grid settings (can be modified for difficulty)
GRID_ROWS = 4
GRID_COLS = 4
CARD_SIZE = 100
CARD_MARGIN = 10

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (100, 150, 255)
GREEN = (100, 255, 150)
RED = (255, 100, 100)
GRAY = (128, 128, 128)
YELLOW = (255, 255, 100)
PURPLE = (200, 100, 255)
ORANGE = (255, 150, 100)
CYAN = (100, 255, 255)
PINK = (255, 100, 255)
LIGHT_BLUE = (173, 216, 230)

# Create screen
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Memory Master")
clock = pygame.time.Clock()

# Fonts
TITLE_FONT = pygame.font.Font(None, 72)
LARGE_FONT = pygame.font.Font(None, 64)
MEDIUM_FONT = pygame.font.Font(None, 48)
SMALL_FONT = pygame.font.Font(None, 36)
TINY_FONT = pygame.font.Font(None, 28)

# Simple sound effects using pygame.mixer.Sound and frequencies
def make_beep(frequency=440, duration=100):
    """Create a simple beep sound"""
    sample_rate = 22050
    period = int(sample_rate / frequency)
    amplitude = 2000
    samples = []
    
    for i in range(int(duration * sample_rate / 1000)):
        value = int(amplitude * ((i % period) / period * 2 - 1))
        samples.append([value, value])
    
    try:
        sound = pygame.sndarray.make_sound(samples)
        return sound
    except:
        return None

# Create simple sounds
try:
    FLIP_SOUND = make_beep(440, 50)
    MATCH_SOUND = make_beep(880, 100)
    WIN_SOUND = make_beep(1200, 200)
    NO_MATCH_SOUND = make_beep(220, 150)
except:
    FLIP_SOUND = None
    MATCH_SOUND = None
    WIN_SOUND = None
    NO_MATCH_SOUND = None

# Particle class for celebration effects
class Particle:
    def __init__(self, x, y, color=None):
        self.x = x
        self.y = y
        self.vx = random.randint(-8, 8)
        self.vy = random.randint(-12, -5)
        self.lifetime = random.randint(40, 80)
        self.max_lifetime = self.lifetime
        self.color = color or random.choice([RED, BLUE, GREEN, YELLOW, ORANGE, PINK, PURPLE])
        self.size = random.randint(3, 7)
    
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.5  # Gravity
        self.lifetime -= 1
    
    def draw(self, screen):
        if self.lifetime > 0:
            # Fade out as lifetime decreases
            alpha_factor = self.lifetime / self.max_lifetime
            size = int(self.size * alpha_factor)
            if size > 0:
                pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), size)

# Card class
class Card:
    def __init__(self, x, y, value, color):
        self.x = x
        self.y = y
        self.value = value  # The symbol/number on the card
        self.color = color  # Color representing the card
        self.rect = pygame.Rect(x, y, CARD_SIZE, CARD_SIZE)
        self.revealed = False  # Is the card face-up?
        self.matched = False   # Has it been matched?
        self.flip_progress = 0  # For animation (0 = face down, 1 = face up)
        self.match_glow = 0  # Glow effect when matched
    
    def draw(self, screen):
        # Glow effect for matched cards
        if self.match_glow > 0:
            glow_size = int(self.match_glow * 10)
            glow_surf = pygame.Surface((CARD_SIZE + glow_size * 2, CARD_SIZE + glow_size * 2))
            glow_surf.set_alpha(self.match_glow * 2)
            glow_surf.fill(YELLOW)
            screen.blit(glow_surf, (self.x - glow_size, self.y - glow_size))
            self.match_glow -= 2
        
        # Draw card with flip animation
        if self.matched:
            # Matched cards show face with green border
            pygame.draw.rect(screen, self.color, self.rect, border_radius=10)
            pygame.draw.rect(screen, GREEN, self.rect, 5, border_radius=10)
            
            # Draw value
            font = pygame.font.Font(None, 70)
            text = font.render(str(self.value), True, WHITE)
            text_rect = text.get_rect(center=self.rect.center)
            screen.blit(text, text_rect)
            
        elif self.revealed or self.flip_progress > 0:
            # Flip animation
            progress_width = int(CARD_SIZE * abs(1 - self.flip_progress * 2))
            flip_rect = pygame.Rect(
                self.x + (CARD_SIZE - progress_width) // 2,
                self.y,
                progress_width,
                CARD_SIZE
            )
            
            if self.flip_progress < 0.5:
                # First half - show back
                pygame.draw.rect(screen, GRAY, flip_rect, border_radius=10)
                # Pattern on back
                if progress_width > 20:
                    for i in range(3):
                        for j in range(3):
                            small_rect = pygame.Rect(
                                flip_rect.x + (progress_width // 4) * (i + 0.5),
                                flip_rect.y + (CARD_SIZE // 4) * (j + 0.5),
                                8, 8
                            )
                            pygame.draw.rect(screen, WHITE, small_rect, border_radius=2)
            else:
                # Second half - show face
                pygame.draw.rect(screen, self.color, flip_rect, border_radius=10)
                # Draw value
                if progress_width > 30:
                    font = pygame.font.Font(None, 70)
                    text = font.render(str(self.value), True, WHITE)
                    text_rect = text.get_rect(center=self.rect.center)
                    screen.blit(text, text_rect)
        else:
            # Face down
            pygame.draw.rect(screen, GRAY, self.rect, border_radius=10)
            # Pattern on back
            for i in range(3):
                for j in range(3):
                    small_rect = pygame.Rect(
                        self.rect.x + (CARD_SIZE // 4) * (i + 0.5),
                        self.rect.y + (CARD_SIZE // 4) * (j + 0.5),
                        8, 8
                    )
                    pygame.draw.rect(screen, WHITE, small_rect, border_radius=2)
        
        # Draw border
        pygame.draw.rect(screen, BLACK, self.rect, 3, border_radius=10)
    
    def flip(self):
        """Start flipping the card"""
        if not self.matched:
            self.revealed = not self.revealed
            if FLIP_SOUND:
                FLIP_SOUND.play()
    
    def update_flip(self):
        """Update flip animation"""
        if self.revealed and self.flip_progress < 1:
            self.flip_progress = min(1, self.flip_progress + 0.15)
        elif not self.revealed and self.flip_progress > 0:
            self.flip_progress = max(0, self.flip_progress - 0.15)

# Generate pairs of cards
def create_cards(rows=GRID_ROWS, cols=GRID_COLS):
    cards = []
    
    # Define colors for card pairs
    colors = [BLUE, GREEN, RED, YELLOW, ORANGE, PURPLE, CYAN, PINK,
              (100, 200, 150), (200, 100, 150), (150, 200, 100), (200, 150, 100),
              (100, 150, 200), (150, 100, 200), (200, 200, 100), (100, 200, 200)]
    
    # Calculate total pairs needed
    total_cards = rows * cols
    pairs_needed = total_cards // 2
    
    # Create list of values (each appears twice)
    values = []
    for i in range(pairs_needed):
        values.append(i + 1)  # Start from 1
        values.append(i + 1)
    
    # Shuffle
    random.shuffle(values)
    
    # Calculate grid start position (center the grid)
    grid_width = cols * (CARD_SIZE + CARD_MARGIN) - CARD_MARGIN
    grid_height = rows * (CARD_SIZE + CARD_MARGIN) - CARD_MARGIN
    start_x = (SCREEN_WIDTH - grid_width) // 2
    start_y = (SCREEN_HEIGHT - grid_height) // 2 + 30
    
    # Create cards in grid
    idx = 0
    for row in range(rows):
        for col in range(cols):
            x = start_x + col * (CARD_SIZE + CARD_MARGIN)
            y = start_y + row * (CARD_SIZE + CARD_MARGIN)
            value = values[idx]
            color = colors[value % len(colors)]
            cards.append(Card(x, y, value, color))
            idx += 1
    
    return cards

# Game class to manage state
class Game:
    def __init__(self):
        self.state = "start"  # "start", "playing", "won"
        self.cards = []
        self.selected_cards = []
        self.moves = 0
        self.matches_found = 0
        self.check_timer = 0
        self.particles = []
        self.start_time = None
        self.elapsed_time = 0
        self.grid_rows = GRID_ROWS
        self.grid_cols = GRID_COLS
        self.best_moves = float('inf')
        self.best_time = float('inf')
    
    def start_game(self, rows=GRID_ROWS, cols=GRID_COLS):
        """Start a new game"""
        self.state = "playing"
        self.grid_rows = rows
        self.grid_cols = cols
        self.cards = create_cards(rows, cols)
        self.selected_cards = []
        self.moves = 0
        self.matches_found = 0
        self.check_timer = 0
        self.particles = []
        self.start_time = time.time()
        self.elapsed_time = 0
    
    def handle_click(self, pos):
        """Handle mouse click on cards"""
        # Don't allow clicks during match checking
        if self.check_timer > 0:
            return
        
        # Don't allow more than 2 cards selected
        if len(self.selected_cards) >= 2:
            return
        
        # Check which card was clicked
        for card in self.cards:
            if card.rect.collidepoint(pos) and not card.revealed and not card.matched:
                card.flip()
                self.selected_cards.append(card)
                
                # If two cards selected, start checking
                if len(self.selected_cards) == 2:
                    self.moves += 1
                    self.check_timer = 40  # Wait before checking (40 frames = ~0.67 seconds)
                
                break
    
    def update(self):
        """Update game state"""
        if self.state != "playing":
            return
        
        # Update elapsed time
        if self.start_time:
            self.elapsed_time = time.time() - self.start_time
        
        # Update flip animations
        for card in self.cards:
            card.update_flip()
        
        # Update particles
        for particle in self.particles[:]:
            particle.update()
            if particle.lifetime <= 0:
                self.particles.remove(particle)
        
        # Check for matches
        if self.check_timer > 0:
            self.check_timer -= 1
            if self.check_timer == 0:
                # Time to check if cards match
                if len(self.selected_cards) == 2:
                    card1, card2 = self.selected_cards
                    if card1.value == card2.value:
                        # Match!
                        card1.matched = True
                        card2.matched = True
                        card1.match_glow = 100
                        card2.match_glow = 100
                        self.matches_found += 1
                        
                        if MATCH_SOUND:
                            MATCH_SOUND.play()
                        
                        # Create celebration particles
                        for _ in range(15):
                            self.particles.append(Particle(card1.rect.centerx, card1.rect.centery))
                            self.particles.append(Particle(card2.rect.centerx, card2.rect.centery))
                        
                        # Check win condition
                        total_pairs = (self.grid_rows * self.grid_cols) // 2
                        if self.matches_found == total_pairs:
                            self.state = "won"
                            if WIN_SOUND:
                                WIN_SOUND.play()
                            
                            # Update best scores
                            if self.moves < self.best_moves:
                                self.best_moves = self.moves
                            if self.elapsed_time < self.best_time:
                                self.best_time = self.elapsed_time
                            
                            # Create massive celebration
                            for _ in range(100):
                                x = random.randint(100, SCREEN_WIDTH - 100)
                                y = random.randint(100, SCREEN_HEIGHT - 100)
                                self.particles.append(Particle(x, y))
                    else:
                        # No match - flip back
                        if NO_MATCH_SOUND:
                            NO_MATCH_SOUND.play()
                        card1.flip()
                        card2.flip()
                    
                    self.selected_cards = []
    
    def draw_start_screen(self):
        """Draw the start screen"""
        screen.fill(LIGHT_BLUE)
        
        # Title with shadow
        shadow_text = TITLE_FONT.render("Memory Master", True, BLACK)
        screen.blit(shadow_text, (SCREEN_WIDTH // 2 - 237, 102))
        title_text = TITLE_FONT.render("Memory Master", True, BLUE)
        screen.blit(title_text, (SCREEN_WIDTH // 2 - 240, 100))
        
        # Instructions
        instructions = [
            "🎮 How to Play:",
            "",
            "• Click cards to flip them over",
            "• Find matching pairs",
            "• Match all pairs to win!",
            "• Try to use the fewest moves",
            "",
            "Press SPACE to Start",
            "Press ESC to Quit"
        ]
        
        y = 220
        for line in instructions:
            if line.startswith("🎮"):
                text = MEDIUM_FONT.render(line, True, PURPLE)
            elif line == "":
                y += 10
                continue
            elif line.startswith("Press"):
                text = SMALL_FONT.render(line, True, GREEN)
            else:
                text = SMALL_FONT.render(line, True, BLACK)
            
            x = SCREEN_WIDTH // 2 - text.get_width() // 2
            screen.blit(text, (x, y))
            y += 45
        
        # Draw sample cards at bottom
        sample_y = SCREEN_HEIGHT - 150
        colors = [RED, BLUE, GREEN, YELLOW]
        for i, color in enumerate(colors):
            x = SCREEN_WIDTH // 2 - 180 + i * 90
            card_rect = pygame.Rect(x, sample_y, 70, 70)
            pygame.draw.rect(screen, color, card_rect, border_radius=8)
            pygame.draw.rect(screen, BLACK, card_rect, 3, border_radius=8)
    
    def draw_playing_screen(self):
        """Draw the main game screen"""
        screen.fill(WHITE)
        
        # Draw title
        title_text = MEDIUM_FONT.render("Memory Master", True, BLUE)
        screen.blit(title_text, (SCREEN_WIDTH // 2 - 150, 10))
        
        # Draw all cards
        for card in self.cards:
            card.draw(screen)
        
        # Draw particles on top
        for particle in self.particles:
            particle.draw(screen)
        
        # Draw stats in top left
        moves_text = SMALL_FONT.render(f"Moves: {self.moves}", True, BLACK)
        screen.blit(moves_text, (20, 20))
        
        total_pairs = (self.grid_rows * self.grid_cols) // 2
        matches_text = SMALL_FONT.render(f"Matches: {self.matches_found}/{total_pairs}", True, BLACK)
        screen.blit(matches_text, (20, 55))
        
        # Draw timer in top right
        time_text = SMALL_FONT.render(f"Time: {int(self.elapsed_time)}s", True, BLACK)
        screen.blit(time_text, (SCREEN_WIDTH - 170, 20))
        
        # Draw best scores if available
        if self.best_moves < float('inf'):
            best_moves_text = TINY_FONT.render(f"Best: {self.best_moves} moves", True, GRAY)
            screen.blit(best_moves_text, (20, 90))
    
    def draw_win_screen(self):
        """Draw the win screen"""
        screen.fill(LIGHT_BLUE)
        
        # Draw particles
        for particle in self.particles:
            particle.draw(screen)
        
        # Big win message
        win_text = LARGE_FONT.render("🎉 YOU WON! 🎉", True, GREEN)
        screen.blit(win_text, (SCREEN_WIDTH // 2 - 220, 120))
        
        # Stats
        moves_text = MEDIUM_FONT.render(f"Moves: {self.moves}", True, BLACK)
        screen.blit(moves_text, (SCREEN_WIDTH // 2 - 110, 220))
        
        time_text = MEDIUM_FONT.render(f"Time: {int(self.elapsed_time)}s", True, BLACK)
        screen.blit(time_text, (SCREEN_WIDTH // 2 - 100, 270))
        
        # Rating based on moves
        total_pairs = (self.grid_rows * self.grid_cols) // 2
        optimal_moves = total_pairs + 2  # Rough estimate of good performance
        
        if self.moves <= optimal_moves:
            rating = "PERFECT! ⭐⭐⭐"
            rating_color = YELLOW
        elif self.moves <= optimal_moves * 1.5:
            rating = "GREAT! ⭐⭐"
            rating_color = ORANGE
        else:
            rating = "GOOD! ⭐"
            rating_color = GREEN
        
        rating_text = MEDIUM_FONT.render(rating, True, rating_color)
        screen.blit(rating_text, (SCREEN_WIDTH // 2 - 130, 330))
        
        # Best scores
        if self.best_moves < float('inf'):
            best_text = SMALL_FONT.render(f"Your Best: {self.best_moves} moves, {int(self.best_time)}s", True, PURPLE)
            screen.blit(best_text, (SCREEN_WIDTH // 2 - 220, 400))
        
        # Instructions
        inst1 = SMALL_FONT.render("Press R to Play Again", True, BLACK)
        inst2 = SMALL_FONT.render("Press ESC to Return to Menu", True, BLACK)
        screen.blit(inst1, (SCREEN_WIDTH // 2 - 170, 500))
        screen.blit(inst2, (SCREEN_WIDTH // 2 - 230, 545))
    
    def draw(self):
        """Draw the appropriate screen based on state"""
        if self.state == "start":
            self.draw_start_screen()
        elif self.state == "playing":
            self.draw_playing_screen()
        elif self.state == "won":
            self.draw_win_screen()

# Main game loop
def main():
    game = Game()
    running = True
    
    while running:
        clock.tick(FPS)
        
        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if game.state == "playing":
                        # Pause or return to menu (simplified - just return to start)
                        game.state = "start"
                    else:
                        running = False
                
                elif event.key == pygame.K_SPACE and game.state == "start":
                    game.start_game()
                
                elif event.key == pygame.K_r and game.state == "won":
                    game.start_game(game.grid_rows, game.grid_cols)
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if game.state == "playing":
                    game.handle_click(event.pos)
        
        # Update
        game.update()
        
        # Draw
        game.draw()
        
        pygame.display.flip()
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
