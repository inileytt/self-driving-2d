import math
import pygame

WIDTH, HEIGHT = 900, 600
BG_COLOR = (235, 235, 225)
LINE_COLOR = (40, 40, 40)
CAR_COLOR = (220, 60, 50)
SENSOR_COLOR = (0, 120, 255)
FPS = 60
TURN_RATE = 4.0
START = (450, 115, 0)
SENSOR_ANGLES = [-40, -20, 0, 20, 40]
SENSOR_DISTANCE = 25
KP = 0.05
LOST_LIMIT = 30


class Car:
    def __init__(self, x, y, heading):
        self.x = x
        self.y = y
        self.heading = heading
        self.speed = 2.0

    def move(self, steer):
        steer = max(-1.0, min(1.0, steer))
        self.heading += steer * TURN_RATE
        rad = math.radians(self.heading)
        self.x += math.cos(rad) * self.speed
        self.y += math.sin(rad) * self.speed

    def draw(self, screen):
        rad = math.radians(self.heading)
        nose = (self.x + math.cos(rad) * 14, self.y + math.sin(rad) * 14)
        left = (self.x + math.cos(rad + 2.5) * 10, self.y + math.sin(rad + 2.5) * 10)
        right = (self.x + math.cos(rad - 2.5) * 10, self.y + math.sin(rad - 2.5) * 10)
        pygame.draw.polygon(screen, CAR_COLOR, [nose, left, right])


def make_track():
    track = pygame.Surface((WIDTH, HEIGHT))
    track.fill(BG_COLOR)
    pygame.draw.ellipse(track, LINE_COLOR, (100, 100, 700, 400), 30)
    return track


def sensor_points(car):
    points = []
    for angle in SENSOR_ANGLES:
        rad = math.radians(car.heading + angle)
        sx = car.x + math.cos(rad) * SENSOR_DISTANCE
        sy = car.y + math.sin(rad) * SENSOR_DISTANCE
        points.append((sx, sy))
    return points


def read_sensors(car, track):
    return [on_line(track, x, y) for (x, y) in sensor_points(car)]


last_steer = 0.0


def brain_bang(readings):
    global last_steer
    left, right = readings[0], readings[-1]
    if left and right:
        last_steer = 0.0
    elif left and not right:
        last_steer = -1.0
    elif right and not left:
        last_steer = 1.0
    return last_steer


def brain_p(readings):
    global last_steer
    seen = [angle for angle, on in zip(SENSOR_ANGLES, readings) if on]
    if not seen:
        return last_steer
    error = sum(seen) / len(seen)
    last_steer = KP * error
    return last_steer


def keyboard_steer():
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT]:
        return -1.0
    if keys[pygame.K_RIGHT]:
        return 1.0
    return 0.0


def on_line(track, x, y):
    if not (0 <= x < WIDTH and 0 <= y < HEIGHT):
        return False
    r, g, b, _ = track.get_at((int(x), int(y)))
    return r + g + b < 300


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Self-driving 2D car")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 26)
    big_font = pygame.font.SysFont(None, 48)

    track = make_track()
    car = Car(*START)
    autopilot = False
    use_p = False
    frames_off_line = 0
    steer = 0.0
    wobble = 0.0
    prev_steer = 0.0
    frames = 0
    lost_frames = 0
    laps = 0
    lap_start = pygame.time.get_ticks()
    last_lap = None
    prev_x = car.x

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_a:
                    autopilot = not autopilot
                elif event.key == pygame.K_b:
                    use_p = not use_p
                elif event.key == pygame.K_UP:
                    car.speed += 0.5
                elif event.key == pygame.K_DOWN:
                    car.speed = max(0, car.speed - 0.5)
                elif event.key == pygame.K_r:
                    car = Car(*START)
                    frames_off_line = 0
                    wobble = 0.0
                    prev_steer = 0.0
                    frames = 0
                    lost_frames = 0
                    laps = 0
                    lap_start = pygame.time.get_ticks()
                    last_lap = None
                    prev_x = car.x

        readings = read_sensors(car, track)
        if autopilot:
            steer = brain_p(readings) if use_p else brain_bang(readings)
        else:
            steer = keyboard_steer()

        if autopilot:
            if any(readings):
                lost_frames = 0
            else:
                lost_frames += 1
            if lost_frames >= LOST_LIMIT:
                car.speed = 0
        else:
            lost_frames = 0

        car.move(steer)

        if prev_x < START[0] <= car.x and car.y < 300:
            now = pygame.time.get_ticks()
            laps += 1
            last_lap = (now - lap_start) / 1000
            lap_start = now
        prev_x = car.x

        wobble += abs(steer - prev_steer)
        prev_steer = steer
        frames += 1

        if not on_line(track, car.x, car.y):
            frames_off_line += 1

        screen.blit(track, (0, 0))
        car.draw(screen)
        for (sx, sy) in sensor_points(car):
            pygame.draw.circle(screen, SENSOR_COLOR, (int(sx), int(sy)), 4)

        mode = "AUTOPILOT" if autopilot else "MANUAL"
        brain_name = "proportional" if use_p else "bang-bang"
        text = (f"{mode} ({brain_name})   steer {steer:+.2f}   "
                f"frames off line: {frames_off_line}")
        screen.blit(font.render(text, True, (20, 20, 20)), (12, 12))
        text2 = f"wobble: {wobble / frames:.3f}   speed: {car.speed:.1f}"
        screen.blit(font.render(text2, True, (20, 20, 20)), (12, 36))
        screen.blit(font.render(
            "[A] autopilot  [B] brain  [R] reset  [Up/Down] speed  [Esc] quit",
            True, (90, 90, 90)), (12, 60))
        lap_text = f"laps: {laps}   last lap: " + (f"{last_lap:.1f} s" if last_lap else "-")
        screen.blit(font.render(lap_text, True, (20, 20, 20)), (12, 84))
        if lost_frames >= LOST_LIMIT:
            screen.blit(big_font.render("LINE LOST: STOPPED", True, (200, 0, 0)), (300, 280))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
