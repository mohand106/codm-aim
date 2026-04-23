from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.slider import Slider
from kivy.clock import Clock
import threading
import time
import subprocess
import math

class AimService:
    def __init__(self):
        self.running = False
        self.fov = 350
        
    def start(self):
        self.running = True
        self.aim_loop()
        
    def stop(self):
        self.running = False
        
    def get_screen(self):
        try:
            result = subprocess.run(['screencap', '-p'], capture_output=True, timeout=0.2)
            if result.returncode == 0 and len(result.stdout) > 5000:
                return result.stdout
        except:
            pass
        return None
    
    def detect_target(self, screen_data):
        if not screen_data:
            return None
        try:
            from PIL import Image
            import io
            img = Image.open(io.BytesIO(screen_data))
            small = img.resize((160, 356))
            pixels = small.load()
            w, h = small.size
            cx, cy = w // 2, h // 2
            best, best_dist = None, float('inf')
            for y in range(0, h, 3):
                for x in range(0, w, 3):
                    try:
                        r, g, b = pixels[x, y]
                        if (g > 100 and r < 100 and 40 < b < 100) or \
                           (100 < r < 180 and 50 < g < 100 and 30 < b < 80) or \
                           (40 < r < 110 and 40 < g < 100 and 30 < b < 80):
                            dist = math.sqrt((x - cx)**2 + (y - cy)**2) * 6.75
                            if dist < best_dist and dist <= self.fov:
                                best_dist = dist
                                best = {'x': int(x * 6.75), 'y': int(y * 6.75)}
                    except:
                        continue
            return best
        except:
            return None
    
    def aim_point(self, x, y):
        return (x, y - 25)
    
    def tap(self, x, y):
        try:
            current = time.time()
            if current - self.last_shot < 0.05:
                return
            subprocess.run(['input', 'tap', str(x), str(y)], capture_output=True, timeout=0.05)
            self.last_shot = current
        except:
            pass
    
    def aim_loop(self):
        frame = 0
        self.last_shot = 0
        while self.running:
            frame += 1
            if frame % 3 != 0:
                time.sleep(0.03)
                continue
            screen = self.get_screen()
            if screen:
                target = self.detect_target(screen)
                if target:
                    ax, ay = self.aim_point(target['x'], target['y'])
                    self.tap(ax, ay)
            time.sleep(0.03)

class CODMApp(App):
    def build(self):
        layout = BoxLayout(orientation='vertical', padding=20, spacing=15)
        
        title = Label(text="[b]CODM Auto Aim[/b]\n[color=88ff88]Season 4[/color]", font_size='22sp', markup=True)
        layout.add_widget(title)
        
        self.toggle_btn = Button(text="[size=24][b]▶ START[/b][/size]", markup=True, background_color=(0.2, 0.6, 0.2, 1))
        self.toggle_btn.bind(on_press=self.toggle)
        layout.add_widget(self.toggle_btn)
        
        fov_box = BoxLayout(orientation='horizontal')
        fov_box.add_widget(Label(text="FOV:"))
        self.fov_slider = Slider(min=200, max=500, value=350)
        self.fov_slider.bind(value=self.update_fov)
        self.fov_value = Label(text="350")
        fov_box.add_widget(self.fov_slider)
        fov_box.add_widget(self.fov_value)
        layout.add_widget(fov_box)
        
        self.status = Label(text="● STOPPED", font_size='14sp', color=(1, 0.3, 0.3, 1))
        layout.add_widget(self.status)
        
        self.service = None
        self.is_running = False
        
        Clock.schedule_once(self.request_perms, 1)
        
        return layout
    
    def request_perms(self, dt):
        try:
            from android.permissions import request_permissions, Permission
            request_permissions([Permission.SYSTEM_ALERT_WINDOW])
            self.status.text = "✓ READY"
            self.status.color = (0.3, 0.8, 0.3, 1)
        except:
            pass
    
    def update_fov(self, instance, value):
        self.fov_value.text = str(int(value))
        if self.service:
            self.service.fov = int(value)
    
    def toggle(self, instance):
        if not self.is_running:
            self.is_running = True
            self.toggle_btn.text = "[size=24][b]■ STOP[/b][/size]"
            self.toggle_btn.background_color = (0.6, 0.2, 0.2, 1)
            self.status.text = "🟢 ACTIVE"
            self.status.color = (0.3, 0.9, 0.3, 1)
            self.service = AimService()
            self.service.fov = int(self.fov_slider.value)
            self.thread = threading.Thread(target=self.service.start, daemon=True)
            self.thread.start()
        else:
            self.is_running = False
            if self.service:
                self.service.stop()
            self.toggle_btn.text = "[size=24][b]▶ START[/b][/size]"
            self.toggle_btn.background_color = (0.2, 0.6, 0.2, 1)
            self.status.text = "● STOPPED"
            self.status.color = (1, 0.3, 0.3, 1)
    
    def on_stop(self):
        if self.service:
            self.service.stop()

if __name__ == '__main__':
    CODMApp().run()