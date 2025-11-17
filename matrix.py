import curses
import random
import time
import psutil
import socket
import datetime
import subprocess

#SYMBOLS = list("☻♥♦♣♠•◘○♂♀♪♫☼►◄↕░▒▓‼¶⌂æÆ┐└┴┬├┼─╞╚╟╔╩╦╠═╬↑↓→←▲▼¢£¥ª▄▌▐▀αßπΣσ©™ØÞçµ¿º½¼«»≈⌡⌠≤≥≡∩εφ∞δΩΘ±²³¶√")
SYMBOLS = list("↑↓☻♥♦♣♠•◘○♂♀♪♫☼►◄↕░▒▓‼¶⌂æÆ☻♥♦♣♠┐└┴┬├┼─╞╚╟╔╩╦╠═╬↑↓☻♥♦♣♠→←▲▼¢£¥ª▄▌▐▀☻♥♦♣♠αßπΣσ©™ØÞçµ¿º½¼«»≈⌡☻♥♦♣♠⌠≤≥≡∩εφ∞δΩΘ±²³¶√☻♥♦♣♠")
CUSTOM_MESSAGE = "↑ ▲ FAT Warez ▼ ↓"

def get_ip():
    try:
        ip = subprocess.check_output(["hostname", "-I"]).decode().strip().split()[0]
        return ip
    except:
        return "127.0.0.1"

def get_metrics():
    now = datetime.datetime.now()
    date = f"DATE {now.strftime('%Y-%m-%d')}"
    time_str = f"TIME {now.strftime('%H:%M:%S')}"

    cpu = f"CPU {psutil.getloadavg()[0]:.2f}"
    mem = f"MEM {psutil.virtual_memory().percent:.0f}%"
    uptime = f"UP {datetime.timedelta(seconds=int(time.time() - psutil.boot_time()))}"
    ip = f"IP {get_ip()}"

    disk = f"DISK / {psutil.disk_usage('/').percent:.0f}%"
    load = "LOAD " + " ".join(f"{x:.2f}" for x in psutil.getloadavg())

    temps = psutil.sensors_temperatures()
    if temps:
        for name, entries in temps.items():
            if entries:
                temp = f"TEMP {entries[0].current:.0f}°C"
                break
        else:
            temp = "TEMP N/A"
    else:
        temp = "TEMP N/A"

    net = psutil.net_io_counters()
    txrx = f"NET ↑{net.bytes_sent//1024//1024}MB ↓{net.bytes_recv//1024//1024}MB"

    return [date, time_str, cpu, mem, uptime, ip, disk, load, temp, txrx]

class Stream:
    def __init__(self, x, height, content=None, color=1, speed=0.3):
        self.x = x
        self.height = height
        self.y = random.uniform(-height, 0)
        self.speed = speed
        self.color = color
        self.length = len(content) if content else random.randint(6, 12)
        self.content = content or ''.join(random.choices(SYMBOLS, k=self.length))

    def update(self, stdscr, speed_multiplier):
        self.y += self.speed * speed_multiplier
        for i in range(self.length):
            row = int(self.y) - i
            if 0 <= row < self.height:
                char = self.content[i % len(self.content)]
                try:
                    stdscr.addstr(row, self.x, char, curses.color_pair(self.color))
                except curses.error:
                    pass

    def is_offscreen(self):
        return self.y - self.length > self.height

def matrix(stdscr):
    curses.curs_set(0)
    stdscr.nodelay(True)
    curses.start_color()
    curses.use_default_colors()

    curses.init_pair(1, curses.COLOR_GREEN, -1)  #symbols (green)
    curses.init_pair(2, curses.COLOR_YELLOW, -1) #symbols (yellow)
    curses.init_pair(3, curses.COLOR_WHITE, -1)  #metrics
    curses.init_pair(4, curses.COLOR_CYAN, -1)   #custom message

    height, width = stdscr.getmaxyx()
    streams = []
    tick = 0

    density_levels = [1, 3, 6]
    speed_levels = [0.5, 1.0, 1.5]
    density_labels = ["Low", "Medium", "High"]
    speed_labels = ["Slow", "Normal", "Fast"]
    density_index = 1
    speed_index = 1
    diagnostics_enabled = True

    help_duration = 10
    help_start_time = time.time()
    feedback = ""
    feedback_time = 0

    while True:
        stdscr.erase()

        if time.time() - help_start_time < help_duration:
            help_text = [
                "Matrix Rain Controls:",
                "  d = toggle density",
                "  s = toggle speed",
                "  m = toggle diagnostics",
                "  q = quit",
            ]
            for i, line in enumerate(help_text):
                stdscr.addstr(i, 2, line, curses.color_pair(2))

        if feedback and time.time() - feedback_time < 2:
            stdscr.addstr(0, 2, feedback, curses.color_pair(3))

        if tick % 2 == 0:
            for _ in range(density_levels[density_index]):
                x = random.randint(0, width - 1)
                color = random.choice([1, 2])
                speed = random.uniform(0.2, 0.6)
                streams.append(Stream(x, height, color=color, speed=speed))

        if diagnostics_enabled:
            if tick % 20 == 0:
                for word in get_metrics():
                    x = random.randint(0, width - 1)
                    streams.append(Stream(x, height, content=word[::-1], color=3, speed=0.1))
            if tick % 50 == 0:
                x = random.randint(0, width - len(CUSTOM_MESSAGE))
                streams.append(Stream(x, height, content=CUSTOM_MESSAGE[::-1], color=4, speed=0.1))

        for stream in streams:
            stream.update(stdscr, speed_levels[speed_index])

        streams = [s for s in streams if not s.is_offscreen()]

        stdscr.refresh()
        time.sleep(0.05)
        tick += 1

        key = stdscr.getch()
        if key == ord('q'):
            break
        elif key == ord('d'):
            density_index = (density_index + 1) % len(density_levels)
            feedback = f"Density: {density_labels[density_index]}"
            feedback_time = time.time()
        elif key == ord('s'):
            speed_index = (speed_index + 1) % len(speed_levels)
            feedback = f"Speed: {speed_labels[speed_index]}"
            feedback_time = time.time()
        elif key == ord('m'):
            diagnostics_enabled = not diagnostics_enabled
            feedback = f"Diagnostics: {'On' if diagnostics_enabled else 'Off'}"
            feedback_time = time.time()

if __name__ == "__main__":
    curses.wrapper(matrix)
