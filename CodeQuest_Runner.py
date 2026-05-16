import pygame
import sys
import random
import math

# --- Initialize pygame ---
pygame.init()

# --- Screen setup ---
WIDTH, HEIGHT = 800, 500
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("🌸 CodeQuest: Dream Runner 🌸")

# --- Colors ---
ROSE_PINK = (255, 182, 193)
LAVENDER = (230, 230, 250)
MIDNIGHT_BLUE = (25, 25, 112)
GREEN = (144, 238, 144)
YELLOW = (255, 255, 0)
WHITE = (255, 255, 255)
RED = (255, 99, 71)

# --- Fonts ---
font = pygame.font.SysFont("consolas", 28)
big_font = pygame.font.SysFont("consolas", 50)

# --- Game variables ---
stage = "quest"
level = 1
input_text = ""
message = ""

player = pygame.Rect(100, HEIGHT - 150, 50, 50)
obstacles = []
speed = 5
gravity = 1.5
jump_power = 22
jumping = False
velocity_y = 0
run_distance = 0
goal_distance = 2000  # around ~2 min per level

# --- Quests ---
quests = [
    {"question": "What keyword defines a function in Python?", "answer": "def"},
    {"question": "What is the output of len('Moonlight')?", "answer": "9"},
    {"question": "Which symbol is used for comments in Python?", "answer": "#"},
    {"question": "What is 5 ** 2 ?", "answer": "25"},
    {"question": "What data type stores multiple values?", "answer": "list"},
]


# --- Helper functions ---
def draw_gradient_background():
    for y in range(HEIGHT):
        color = [
            ROSE_PINK[i] + (LAVENDER[i] - ROSE_PINK[i]) * y // HEIGHT
            for i in range(3)
        ]
        pygame.draw.line(screen, color, (0, y), (WIDTH, y))


def draw_text_center(text, size, color, y):
    font_used = pygame.font.SysFont("consolas", size)
    txt = font_used.render(text, True, color)
    screen.blit(txt, (WIDTH // 2 - txt.get_width() // 2, y))


def draw_smiley(x, y):
    """Draw smiley with faint magical aura"""
    pygame.draw.circle(screen, (255, 255, 120), (x + 25, y + 25), 28)
    pygame.draw.circle(screen, YELLOW, (x + 25, y + 25), 24)
    pygame.draw.circle(screen, (0, 0, 0), (x + 15, y + 18), 3)
    pygame.draw.circle(screen, (0, 0, 0), (x + 35, y + 18), 3)
    pygame.draw.arc(screen, (0, 0, 0), (x + 12, y + 15, 26, 25), 3.6, 6.0, 2)
    # sparkle aura
    for _ in range(5):
        sx = x + random.randint(-10, 60)
        sy = y + random.randint(-10, 60)
        pygame.draw.circle(screen, WHITE, (sx, sy), 1)


def draw_runner():
    draw_gradient_background()
    pygame.draw.rect(screen, GREEN, (0, HEIGHT - 50, WIDTH, 50))
    draw_smiley(player.x, player.y)
    for obs in obstacles:
        pygame.draw.rect(screen, MIDNIGHT_BLUE, obs)
    progress = font.render(f"Distance: {run_distance}/{goal_distance}", True, WHITE)
    screen.blit(progress, (20, 20))
    pygame.display.update()


def draw_quest():
    draw_gradient_background()
    q = quests[level - 1]["question"]
    draw_text_center(f"🌟 Level {level}: Solve the Quest 🌟", 38, MIDNIGHT_BLUE, 100)
    draw_text_center(q, 28, WHITE, 250)
    ans_surface = font.render(">>> " + input_text, True, (90, 0, 90))
    screen.blit(ans_surface, (100, 400))
    msg_surface = font.render(message, True, RED)
    screen.blit(msg_surface, (100, 460))
    pygame.display.update()


def reset_runner():
    global player, obstacles, run_distance, velocity_y, jumping
    player = pygame.Rect(100, HEIGHT - 150, 50, 50)
    obstacles = []
    run_distance = 0
    velocity_y = 0
    jumping = False


def rainbow_celebration():
    """Draws magical rainbow sparkles after each level"""
    rainbow_colors = [
        (255, 0, 0), (255, 127, 0), (255, 255, 0),
        (0, 255, 0), (0, 0, 255), (75, 0, 130), (148, 0, 211)
    ]
    for t in range(100):
        draw_gradient_background()
        pygame.draw.rect(screen, GREEN, (0, HEIGHT - 50, WIDTH, 50))
        for i, color in enumerate(rainbow_colors):
            pygame.draw.arc(
                screen, color,
                (100, 300 - i * 15, 600, 400),
                math.pi, 2 * math.pi, 5
            )
        # sparkles
        for _ in range(30):
            sx = random.randint(0, WIDTH)
            sy = random.randint(0, HEIGHT - 100)
            pygame.draw.circle(screen, random.choice(rainbow_colors), (sx, sy), 2)
        draw_text_center("🌈 You completed this level! 🌈", 35, WHITE, 150)
        pygame.display.update()
        pygame.time.wait(20)


def handle_runner():
    global obstacles, run_distance, jumping, velocity_y, stage, level, message, speed

    velocity_y += gravity
    player.y += velocity_y
    if player.bottom >= HEIGHT - 50:
        player.bottom = HEIGHT - 50
        jumping = False

    # Proper obstacle spacing
    if len(obstacles) == 0 or obstacles[-1].x < WIDTH - random.randint(300, 450):
        obstacles.append(pygame.Rect(WIDTH, HEIGHT - 90, 50, 40))

    # Move obstacles
    for obs in obstacles:
        obs.x -= speed

    obstacles = [obs for obs in obstacles if obs.x > -50]

    for obs in obstacles:
        if player.colliderect(obs):
            message = "💥 Oops! Try again!"
            stage = "quest"
            reset_runner()
            return

    run_distance += speed
    if run_distance >= goal_distance:
        rainbow_celebration()
        level += 1
        if level > len(quests):
            stage = "end"
        else:
            stage = "quest"
            message = "🎉 Quest Unlocked!"
            speed += 0.8
        reset_runner()


# --- Main Loop ---
def main():
    global input_text, message, stage, jumping, velocity_y

    clock = pygame.time.Clock()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if stage == "quest" and event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    correct = quests[level - 1]["answer"]
                    if input_text.strip().lower() == correct.lower():
                        message = ""
                        stage = "runner"
                    else:
                        message = "❌ Wrong! Try again!"
                    input_text = ""
                elif event.key == pygame.K_BACKSPACE:
                    input_text = input_text[:-1]
                else:
                    input_text += event.unicode

            if stage == "runner" and event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and not jumping:
                    jumping = True
                    velocity_y = -jump_power

        if stage == "quest":
            draw_quest()
        elif stage == "runner":
            handle_runner()
            draw_runner()
        elif stage == "end":
            draw_gradient_background()
            draw_text_center("🌈 Congratulations Moonlight 🌈", 45, MIDNIGHT_BLUE, 200)
            draw_text_center("You completed your dreamy CodeQuest!", 35, WHITE, 300)
            pygame.display.update()

        clock.tick(30)


if __name__ == "__main__":
    main()