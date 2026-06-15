import time
import socket
import json
import Quartz
import numpy as np

LAMP_IP = "192.168.0.169"
LAMP_PORT = 55443
INTERVAL = 0.3      # секунд между командами (~3 fps, можно попробовать 0.2 или 0.15)
TOP_STRIP = 0.20
SMOOTHING = 0.3     # меньше = резче реакция
BRIGHTNESS = 90
KEEPALIVE_INTERVAL = 30  # секунд — отправляем keepalive если цвет не менялся

class Lamp:
    def __init__(self, ip, port=55443):
        self.ip = ip
        self.port = port
        self.sock = None
        self._id = 1
        self._last_rgb = None
        self._last_sent = 0

    def connect(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.settimeout(5)
        self.sock.connect((self.ip, self.port))
        self.sock.settimeout(0.05)
        print(f"✅ Подключено к {self.ip}")

    def send(self, method, params):
        try:
            cmd = json.dumps({"id": self._id, "method": method, "params": params}) + "\r\n"
            self._id += 1
            self.sock.sendall(cmd.encode())
            try: self.sock.recv(4096)
            except: pass
        except Exception as e:
            print(f"\n⚠️  Переподключение: {e}")
            time.sleep(1)
            self.connect()

    def bg_rgb(self, r, g, b, force=False):
        now = time.time()
        rgb = (int(r), int(g), int(b))

        # Keepalive — если цвет не менялся давно, всё равно шлём команду
        if rgb == self._last_rgb and not force:
            if now - self._last_sent < KEEPALIVE_INTERVAL:
                return
        
        val = (rgb[0] << 16) | (rgb[1] << 8) | rgb[2]
        self.send("bg_set_rgb", [val, "smooth", int(INTERVAL * 1000)])
        self._last_rgb = rgb
        self._last_sent = now

    def bg_power(self, on=True):
        self.send("bg_set_power", ["on" if on else "off", "smooth", 500])

    def bg_bright(self, v):
        self.send("bg_set_bright", [v, "smooth", 500])

def grab_screen():
    image = Quartz.CGWindowListCreateImage(
        Quartz.CGRectInfinite,
        Quartz.kCGWindowListOptionOnScreenOnly,
        Quartz.kCGNullWindowID,
        0
    )
    width = Quartz.CGImageGetWidth(image)
    height = Quartz.CGImageGetHeight(image)
    data = Quartz.CGDataProviderCopyData(Quartz.CGImageGetDataProvider(image))
    arr = np.frombuffer(data, dtype=np.uint8).reshape((height, width, 4))
    rgb = arr[:, :, [2, 1, 0]]
    top = rgb[:int(height * TOP_STRIP), :, :]
    return top.reshape(-1, 3).astype(float).mean(axis=0)

def main():
    lamp = Lamp(LAMP_IP)
    lamp.connect()
    lamp.bg_power(True)
    time.sleep(0.5)
    lamp.bg_bright(BRIGHTNESS)
    time.sleep(0.5)

    prev = np.array([128.0, 128.0, 128.0])
    print("🎨 Ambilight запущен. Ctrl+C для остановки.\n")

    try:
        while True:
            t = time.time()
            color = grab_screen()
            color = prev + (color - prev) * (1 - SMOOTHING)
            prev = color

            r, g, b = color
            print(f"\r🎨 RGB: {int(r):3d} {int(g):3d} {int(b):3d}", end="", flush=True)
            lamp.bg_rgb(r, g, b)

            elapsed = time.time() - t
            time.sleep(max(0, INTERVAL - elapsed))

    except KeyboardInterrupt:
        print("\n⏹ Стоп")
        lamp.bg_rgb(255, 180, 80, force=True)
        lamp.sock.close()

if __name__ == "__main__":
    main()
