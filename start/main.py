import pygame
import time
import os
import sys
import pyperclip
import random
import threading
import keyboard  # pip install keyboard
from ffpyplayer.player import MediaPlayer
import math

def block_system_keys():
    keyboard.block_key('windows')
    keyboard.block_key('left windows')
    keyboard.block_key('right windows')
    keyboard.block_key('alt')
    keyboard.block_key('tab')
    keyboard.block_key('esc')
    keyboard.block_key('ctrl')

def fade_to_black(screen, duration=3.0):
    width, height = screen.get_size()
    fade_surface = pygame.Surface((width, height))
    fade_surface.fill((0, 0, 0))
    for alpha in range(0, 256):
        fade_surface.set_alpha(alpha)
        screen.blit(fade_surface, (0, 0))
        pygame.display.flip()
        pygame.time.delay(int(duration * 1000 / 255))

def play_video(video_path, screen):
    player = MediaPlayer(video_path)
    clock = pygame.time.Clock()

    while True:
        frame, val = player.get_frame()
        for event in pygame.event.get():
            pass  # Игнорируем все события

        if val == 'eof':
            break
        if frame is None:
            continue
        img, t = frame
        w, h = img.get_size()
        data = img.to_bytearray()[0]
        frame_surface = pygame.image.frombuffer(data, (w, h), 'RGB')
        frame_surface = pygame.transform.scale(frame_surface, screen.get_size())
        screen.blit(frame_surface, (0, 0))
        pygame.display.flip()
        clock.tick(30)
    player.close_player()

class BloodStream:
    def __init__(self, x, y, speed):
        self.base_x = x
        self.x = x
        self.top_y = y  # Верхняя точка линии (движущаяся)
        self.length = 0  # Длина линии (растёт вниз)
        self.speed = speed
        self.thickness = random.uniform(3, 6)  # Начальная толщина линии
        self.max_thickness = random.uniform(10, 20)
        self.phase = random.uniform(0, 2*math.pi)  # Фаза для колебаний
        self.color_base = (150, 0, 0)

    def update(self, screen_height, time_passed):
        # Увеличиваем длину линии вниз, не выходя за экран
        if self.top_y + self.length + self.speed < screen_height:
            self.length += self.speed
        else:
            self.length = screen_height - self.top_y

        # Постепенно утолщаем линию до max_thickness
        if self.thickness < self.max_thickness:
            self.thickness += 0.05

        # Горизонтальное колебание для эффекта "дрожания" крови
        self.x = self.base_x + math.sin(time_passed + self.phase) * 2

    def draw(self, surface):
        # Цвет с небольшими вариациями для реалистичности
        r = min(255, max(100, self.color_base[0] + random.randint(-30, 30)))
        g = min(50, max(0, self.color_base[1] + random.randint(-10, 10)))
        b = min(50, max(0, self.color_base[2] + random.randint(-10, 10)))
        color = (r, g, b)

        start_pos = (int(self.x), int(self.top_y))
        end_pos = (int(self.x), int(self.top_y + self.length))
        pygame.draw.line(surface, color, start_pos, end_pos, int(self.thickness))

        # Рисуем каплю внизу линии (круг)
        drop_radius = int(self.thickness * 0.6)
        pygame.draw.circle(surface, color, (int(self.x), int(self.top_y + self.length)), drop_radius)

def password_screen(screen):
    import datetime

    font_big = pygame.font.SysFont(None, 80)
    font_small = pygame.font.SysFont(None, 48)
    font_input = pygame.font.SysFont(None, 60)
    timer_start = datetime.datetime.now()
    timer_duration = datetime.timedelta(hours=24)
    input_text = ""
    active = True
    correct_password = "lomax7t90kj_@"
    input_box = pygame.Rect(screen.get_width()//2 - 200, screen.get_height()//2, 400, 60)
    button_rect = pygame.Rect(screen.get_width()//2 - 100, screen.get_height()//2 + 100, 200, 60)
    color_inactive = pygame.Color('gray15')
    color_active = pygame.Color('lightskyblue3')
    color_button = pygame.Color('gray30')
    color_button_hover = pygame.Color('gray60')
    input_color = color_inactive
    input_active = False

    streams = []
    streams_count = 70
    screen_width = screen.get_width()
    screen_height = screen.get_height()

    ui_left = input_box.left - 20
    ui_right = input_box.right + 20

    for _ in range(streams_count):
        while True:
            x = random.randint(0, screen_width)
            if not (ui_left < x < ui_right):
                break
        y = random.uniform(-200, 0)
        speed = random.uniform(1, 3)
        streams.append(BloodStream(x, y, speed))

    clock = pygame.time.Clock()
    total_time = 0

    while active:
        dt = clock.tick(30) / 1000  # секунды с последнего кадра
        total_time += dt

        now = datetime.datetime.now()
        remaining = timer_duration - (now - timer_start)
        if remaining.total_seconds() <= 0:
            fade_to_black(screen, duration=3.0)
            pygame.quit()
            os.system("shutdown /s /t 1" if os.name == "nt" else "shutdown now")
            sys.exit()

        hours, rem = divmod(remaining.seconds, 3600)
        minutes, seconds = divmod(rem, 60)
        millis = remaining.microseconds // 1000
        timer_str = f"{hours:02}:{minutes:02}:{seconds:02}.{millis:03}"

        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN:
                if input_active:
                    if event.key == pygame.K_v and (pygame.key.get_mods() & pygame.KMOD_CTRL):
                        pasted = pyperclip.paste()
                        input_text += pasted[:32 - len(input_text)]
                    elif event.key == pygame.K_c and (pygame.key.get_mods() & pygame.KMOD_CTRL):
                        pyperclip.copy(input_text)
                    elif event.key == pygame.K_RETURN:
                        if input_text == correct_password:
                            active = False
                            break
                        else:
                            pygame.display.flip()
                            pygame.time.delay(500)
                            pygame.quit()
                            os.system("shutdown /s /t 1" if os.name == "nt" else "shutdown now")
                            sys.exit()
                    elif event.key == pygame.K_BACKSPACE:
                        input_text = input_text[:-1]
                    else:
                        if len(input_text) < 32 and event.unicode.isprintable():
                            input_text += event.unicode
                else:
                    if event.key == pygame.K_TAB:
                        input_active = True
                        input_color = color_active
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if input_box.collidepoint(event.pos):
                    input_active = True
                    input_color = color_active
                else:
                    input_active = False
                    input_color = color_inactive
                if button_rect.collidepoint(event.pos):
                    if input_text == correct_password:
                        active = False
                        break
                    else:
                        pygame.display.flip()
                        pygame.time.delay(500)
                        pygame.quit()
                        os.system("shutdown /s /t 1" if os.name == "nt" else "shutdown now")
                        sys.exit()

        for stream in streams:
            stream.update(screen_height, total_time)

        screen.fill((0, 0, 0))

        for stream in streams:
            stream.draw(screen)

        timer_surface = font_big.render(timer_str, True, (255, 0, 0))
        timer_rect = timer_surface.get_rect(center=(screen.get_width()//2, screen.get_height()//2 - 150))
        screen.blit(timer_surface, timer_rect)
        label_surface = font_small.render("Введите пароль", True, (255, 255, 255))
        label_rect = label_surface.get_rect(center=(screen.get_width()//2, screen.get_height()//2 - 40))
        screen.blit(label_surface, label_rect)
        pygame.draw.rect(screen, input_color, input_box, 3)
        input_surface = font_input.render(input_text, True, (255, 255, 255))
        screen.blit(input_surface, (input_box.x + 10, input_box.y + 10))
        mouse_pos = pygame.mouse.get_pos()
        btn_color = color_button_hover if button_rect.collidepoint(mouse_pos) else color_button
        pygame.draw.rect(screen, btn_color, button_rect)
        btn_text = font_small.render("Подтвердить", True, (255, 255, 255))
        btn_text_rect = btn_text.get_rect(center=button_rect.center)
        screen.blit(btn_text, btn_text_rect)

        pygame.display.flip()

    pygame.quit()
    sys.exit(0)

def main():
    threading.Thread(target=block_system_keys, daemon=True).start()

    pygame.init()
    info = pygame.display.Info()
    width, height = info.current_w, info.current_h
    screen = pygame.display.set_mode((width, height), pygame.FULLSCREEN)
    pygame.display.set_caption("Затемнение и видео")
    screen.fill((255, 255, 255))
    pygame.display.flip()
    time.sleep(1)
    fade_to_black(screen, duration=4.0)

    video_path = "sracy.mp4"  # Укажи свой файл

    if os.path.exists(video_path):
        play_video(video_path, screen)
    else:
        print(f"Видео не найдено: {video_path}")
        time.sleep(3)

    screen.fill((0, 0, 0))
    pygame.display.flip()
    password_screen(screen)

if __name__ == "__main__":
    main()
