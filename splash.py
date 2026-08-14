import tkinter as tk
from tkinter import ttk
import math
import random
from login_gui import LoginGUI

# Enable Windows High-DPI Scaling Awareness for razor-sharp HD typography
try:
    import ctypes
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except:
        pass


class SplashScreen:

    def __init__(self):

        self.root = tk.Tk()
        self.root.title("Threat Vision")

        # Full Screen Dark Mode Setup
        self.root.state("zoomed")
        self.root.configure(bg="#080C14")
        self.root.overrideredirect(True)

        self.value = 0
        self.radar_angle = 0
        self.ripples = []  # Sonar ripple waves list

        # Custom Palette Config
        self.colors = {
            "bg": "#000000",
            "panel": "#0D1321",
            "border": "#1E2D4A",
            "text_primary": "#E2E8F0",
            "text_secondary": "#8A9BB4",
            "cyan": "#00F0FF",
            "low": "#00FF87",
            "high": "#FF2A5F"
        }

        # Centralized Cyber Card Container (Re-engineered as a Custom Canvas Blueprint)
        self.container_canvas = tk.Canvas(
            self.root,
            bg=self.colors["panel"],
            highlightthickness=0
        )
        self.container_canvas.place(relx=0.5, rely=0.5, anchor="center", width=1050, height=640)
        self.setup_container_blueprint()

        # ================= HD TITLE & TYPOGRAPHY =================
        self.title = tk.Label(
            self.container_canvas,
            text="🛡 ThreatVision",
            font=("Segoe UI", 42, "bold"),
            fg=self.colors["cyan"],
            bg=self.colors["panel"]
        )
        self.container_canvas.create_window(525, 60, window=self.title)

        self.subtitle = tk.Label(
            self.container_canvas,
            text="COGNITIVE THREAT INTELLIGENCE & MALWARE ANALYSIS MATRIX",
            font=("Segoe UI Semibold", 9),
            fg=self.colors["text_secondary"],
            bg=self.colors["panel"]
        )
        self.container_canvas.create_window(525, 115, window=self.subtitle)

        # ================= SPLIT VIEW (BOOT CONSOLE vs SONAR RADAR) =================
        split_frame = tk.Frame(self.container_canvas, bg=self.colors["panel"])
        self.container_canvas.create_window(525, 310, window=split_frame, width=970, height=310)

        # 1. Left Boot Console Panel
        console_frame = tk.Frame(
            split_frame,
            bg="#050811",
            highlightbackground=self.colors["border"],
            highlightcolor=self.colors["border"],
            highlightthickness=1
        )
        console_frame.pack(side="left", fill="both", expand=True, padx=(0, 20))
        
        console_title = tk.Frame(console_frame, bg="#0D1321", height=25)
        console_title.pack(fill="x")
        console_title.pack_propagate(False)
        tk.Label(console_title, text="● SYSTEM BOOT DIAGNOSTICS & DECRYPTION", font=("Consolas", 8, "bold"), fg=self.colors["text_secondary"], bg="#0D1321").pack(side="left", padx=10)

        self.console_box = tk.Text(
            console_frame,
            bg="#050811",
            fg=self.colors["low"],
            font=("Consolas", 9, "bold"),
            relief="flat",
            bd=0,
            padx=10,
            pady=10,
            state="disabled",
            wrap="word"
        )
        self.console_box.pack(fill="both", expand=True)

        # 2. Right Sonar Radar Panel
        radar_frame = tk.Frame(
            split_frame,
            bg="#050811",
            highlightbackground=self.colors["border"],
            highlightcolor=self.colors["border"],
            highlightthickness=1,
            width=320
        )
        radar_frame.pack(side="right", fill="both", padx=(20, 0))
        radar_frame.pack_propagate(False)

        radar_title = tk.Frame(radar_frame, bg="#0D1321", height=25)
        radar_title.pack(fill="x")
        radar_title.pack_propagate(False)
        tk.Label(radar_title, text="● ROTATIONAL SONAR WAVE SCANNER", font=("Consolas", 8, "bold"), fg=self.colors["text_secondary"], bg="#0D1321").pack(side="left", padx=10)

        self.radar_canvas = tk.Canvas(
            radar_frame,
            width=280,
            height=200,
            bg="#050811",
            highlightthickness=0
        )
        self.radar_canvas.pack(pady=10)
        self.setup_radar_grid()

        self.telemetry_label = tk.Label(
            radar_frame,
            text="MATRIX: INITIALIZING...",
            font=("Consolas", 8, "bold"),
            fg=self.colors["cyan"],
            bg="#050811"
        )
        self.telemetry_label.pack(pady=(0, 10))

        # ================= BOTTOM PANEL =================
        bottom_frame = tk.Frame(self.container_canvas, bg=self.colors["panel"])
        self.container_canvas.create_window(525, 520, window=bottom_frame, width=970, height=70)

        # Progress bar
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Splash.Horizontal.TProgressbar",
            troughcolor=self.colors["bg"],
            background=self.colors["cyan"],
            bordercolor=self.colors["border"],
            lightcolor=self.colors["cyan"],
            darkcolor=self.colors["cyan"],
            thickness=12
        )

        self.progress = ttk.Progressbar(
            bottom_frame,
            style="Splash.Horizontal.TProgressbar",
            orient="horizontal",
            mode="determinate",
            length=750
        )
        self.progress.pack(fill="x", pady=5)

        # Labels Container
        lbls_frame = tk.Frame(bottom_frame, bg=self.colors["panel"])
        lbls_frame.pack(fill="x")

        self.status = tk.Label(
            lbls_frame,
            text="INITIALIZING SYSTEM DEPLOYMENT...",
            font=("Consolas", 10, "bold"),
            fg=self.colors["cyan"],
            bg=self.colors["panel"]
        )
        self.status.pack(side="left")

        self.percent = tk.Label(
            lbls_frame,
            text="0%",
            font=("Consolas", 14, "bold"),
            fg=self.colors["text_primary"],
            bg=self.colors["panel"]
        )
        self.percent.pack(side="right")

        self.glow = tk.Label(
            self.container_canvas,
            text="● SYSTEM BOOT INITIALIZED",
            font=("Consolas", 9, "bold"),
            fg=self.colors["low"],
            bg=self.colors["panel"]
        )
        self.container_canvas.create_window(525, 580, window=self.glow)

        self.radar_id = None
        self.title_id = None
        self.pulse_id = None
        self.loading_id = None
        self.color_index = 0
        self.glow_direction = -1
        self.glow_alpha = 255

        # Trigger loader & animations
        self.animate_title()
        self.animate_radar()
        self.loading()
        self.pulse_glow_indicator()

        # Seed pre-loader messages
        self.write_console("[ OK ] STAGE 1: Boot Sector verification positive.\n")
        self.write_console("[ OK ] KERNEL: Cognitive engine mapping complete.\n")

        self.root.mainloop()

    # ================= CONTAINER BLUEPRINT SETUP =================
    def setup_container_blueprint(self):
        c = self.container_canvas
        w, h = 1050, 640
        # Draw cyber gridlines on background mesh
        grid_size = 40
        for x in range(0, w, grid_size):
            c.create_line(x, 0, x, h, fill="#0F1626", width=1)
        for y in range(0, h, grid_size):
            c.create_line(0, y, w, y, fill="#0F1626", width=1)

        # Outer Blueprint Cyber polygon border
        pts = [
            15, 2,
            w - 15, 2,
            w - 2, 15,
            w - 2, h - 15,
            w - 15, h - 2,
            15, h - 2,
            2, h - 15,
            2, 15
        ]
        c.create_polygon(pts, fill="", outline=self.colors["border"], width=1.5)
        c.create_polygon(pts, fill="", outline="#0B1321", width=0.5)

        # Neon corner ticks
        size = 20
        cyan = self.colors["cyan"]
        # Top-Left corner ticks
        c.create_line(10, 10, 10 + size, 10, fill=cyan, width=2)
        c.create_line(10, 10, 10, 10 + size, fill=cyan, width=2)
        # Top-Right corner ticks
        c.create_line(w - 10, 10, w - 10 - size, 10, fill=cyan, width=2)
        c.create_line(w - 10, 10, w - 10, 10 + size, fill=cyan, width=2)
        # Bottom-Left corner ticks
        c.create_line(10, h - 10, 10 + size, h - 10, fill=cyan, width=2)
        c.create_line(10, h - 10, 10, h - 10 - size, fill=cyan, width=2)
        # Bottom-Right corner ticks
        c.create_line(w - 10, h - 10, w - 10 - size, h - 10, fill=cyan, width=2)
        c.create_line(w - 10, h - 10, w - 10, h - 10 - size, fill=cyan, width=2)

        # Draw coordinate label tags in the mesh background
        c.create_text(60, 20, text="[SECURE_BOOT_NODE_0x89F]", font=("Consolas", 8, "bold"), fill=self.colors["border"])
        c.create_text(w - 70, 20, text="SYS_VER: 2.0.4K", font=("Consolas", 8, "bold"), fill=self.colors["border"])

    # ================= CONSOLE WRITING UTILITY =================
    def write_console(self, text):
        self.console_box.config(state="normal")
        self.console_box.insert(tk.END, text)
        self.console_box.see(tk.END)
        self.console_box.config(state="disabled")

    # ================= RADAR GRID DRAWING =================
    def setup_radar_grid(self):
        c = self.radar_canvas
        # Draw tech sonar design circles
        c.create_oval(30, 10, 250, 190, outline="#111F36", width=1.5)
        c.create_oval(70, 50, 210, 150, outline="#111F36", width=1, dash=(3, 3))
        c.create_oval(110, 70, 170, 130, outline="#111F36", width=1)
        # Radar scanlines
        c.create_line(140, 5, 140, 195, fill="#111F36", width=1)
        c.create_line(10, 100, 270, 100, fill="#111F36", width=1)
        
        # Scanner sweeps elements
        self.radar_sweep_trail = c.create_arc(
            30, 10, 250, 190,
            start=0, extent=-40,
            fill="#092F3A", outline=""
        )
        self.radar_sweep_line = c.create_line(
            140, 100, 140, 10,
            fill=self.colors["cyan"], width=2
        )

    # ================= DYNAMIC RADAR & SONAR RIPPLES =================
    def animate_radar(self):
        if not self.root.winfo_exists(): return
        self.radar_angle = (self.radar_angle - 5) % 360
        rad = math.radians(self.radar_angle)
        x = 140 + 110 * math.cos(rad)
        y = 100 - 90 * math.sin(rad)
        
        self.radar_canvas.coords(self.radar_sweep_line, 140, 100, x, y)
        self.radar_canvas.itemconfigure(
            self.radar_sweep_trail,
            start=self.radar_angle,
            extent=-35
        )

        # Procedural ripple wave spawning (sonar pulse)
        if self.radar_angle % 90 == 0:
            ripple_id = self.radar_canvas.create_oval(
                135, 95, 145, 105,
                outline=self.colors["cyan"], width=1.5
            )
            self.ripples.append({"id": ripple_id, "radius": 5, "alpha": 255})

        # Update existing ripples
        active_ripples = []
        for rip in self.ripples:
            rip["radius"] += 3.5
            r = rip["radius"]
            rip["alpha"] -= 6  # Fade color out as it moves
            
            if rip["alpha"] > 0 and r < 110:
                self.radar_canvas.coords(
                    rip["id"],
                    140 - r, 100 - (r * 0.8),
                    140 + r, 100 + (r * 0.8)
                )
                green_blue_intensity = f"{int(rip['alpha'] * 0.9):02x}"
                hex_color = f"#00{green_blue_intensity}{green_blue_intensity}"
                self.radar_canvas.itemconfigure(rip["id"], outline=hex_color)
                active_ripples.append(rip)
            else:
                self.radar_canvas.delete(rip["id"])
        
        self.ripples = active_ripples
        self.id_radar = self.radar_id = self.root.after(30, self.animate_radar)

    # ================= TITLE GLOW ANIMATION =================
    def animate_title(self):
        if not self.root.winfo_exists(): return
        colors = [
            self.colors["cyan"],
            "#4AE3F2",
            "#84F6FF",
            "#4AE3F2"
        ]
        self.color_index = (self.color_index + 1) % len(colors)
        self.title.config(fg=colors[self.color_index])
        self.id_title = self.title_id = self.root.after(500, self.animate_title)

    # ================= PULSING MONITOR STATUS =================
    def pulse_glow_indicator(self):
        if not self.root.winfo_exists(): return
        if self.glow_direction == -1:
            self.glow_alpha -= 15
            if self.glow_alpha <= 100:
                self.glow_direction = 1
        else:
            self.glow_alpha += 15
            if self.glow_alpha >= 255:
                self.glow_direction = -1

        hex_val = f"{self.glow_alpha:02x}"
        self.glow.config(fg=f"#00{hex_val}55")
        self.id_glow = self.pulse_id = self.root.after(50, self.pulse_glow_indicator)

    # ================= BOOTING SCANNER SYSTEM =================
    def loading(self):
        if self.value <= 100:
            self.progress["value"] = self.value
            self.percent.config(text=f"{self.value}%")

            # Dynamic boot diagnostics logs & telemetry metrics
            if self.value % 5 == 0:
                address = f"0x{random.randint(0x100000, 0x9FFFFF):06X}"
                # Generate high-fidelity cipher decryption logs
                bar_len = int((self.value // 10))
                filled_bar = "■" * bar_len + "□" * (10 - bar_len)
                messages = [
                    f"[ DECRYPT ] BLOCK {address} [ {filled_bar} ]\n",
                    f"[ SECURE  ] SYN APPLIED ADDR {address} ... OK\n",
                    f"[ STACK   ] VECTOR SYN: {random.randint(10,99)} {random.randint(10,99)} {random.randint(10,99)} {random.randint(10,99)}\n",
                    f"[ LOG     ] LINKED MODULE DEPLOYMENT AT ... {address}\n",
                ]
                self.write_console(random.choice(messages))
                
                # Update telemetry labels
                self.telemetry_label.config(
                    text=f"MEM_PTR: {address} // NODE: {(self.value*7)%1000:03d}"
                )

            if self.value < 15:
                self.status.config(text="LOADING CRITICAL SECURITY MODULES...")
            elif self.value < 30:
                self.status.config(text="INITIALIZING CRYPTO FILE DATABASES...")
            elif self.value < 45:
                self.status.config(text="LOADING COGNITIVE MALWARE THREAT ENGINES...")
            elif self.value < 60:
                self.status.config(text="CONNECTING DYNAMIC FILE HASH DETECTORS...")
            elif self.value < 75:
                self.status.config(text="PREPARING SANDBOX MEMORY ISOLATORS...")
            elif self.value < 90:
                self.status.config(text="COMPILING WORKSPACE OPERATIONAL TERMINALS...")
            else:
                self.status.config(text="LAUNCHING THREATVISION HYPER-HUD...")

            self.value += 1
            self.id_load = self.loading_id = self.root.after(30, self.loading)
        else:
            for anim_id in [getattr(self, 'id_radar', None), getattr(self, 'id_title', None), getattr(self, 'id_glow', None), getattr(self, 'id_load', None)]:
                if anim_id: self.root.after_cancel(anim_id)
            if self.radar_id: self.root.after_cancel(self.radar_id)
            if self.title_id: self.root.after_cancel(self.title_id)
            if self.pulse_id: self.root.after_cancel(self.pulse_id)
            if self.loading_id: self.root.after_cancel(self.loading_id)
            self.root.destroy()
            LoginGUI()


if __name__ == "__main__":
    SplashScreen()