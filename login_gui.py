import tkinter as tk
from tkinter import messagebox
import itertools
import time
import math
import random

from auth import register, login
from logger import write_log
from dashboard import Dashboard

# Enable Windows High-DPI Scaling Awareness for razor-sharp HD typography
try:
    import ctypes
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except:
        pass


class LoginGUI:

    def __init__(self):

        self.window = tk.Tk()
        self.window.title("Threat Vision Login System")
        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()
        self.window.geometry(f'{screen_width}x{screen_height}+0+0')
        self.window.configure(bg="#080C14")
        self.window.resizable(False, False)
        self.window.overrideredirect(True)

        # Custom Palette Config
        self.colors = {
            "bg": "#000000",
            "panel": "#0D1321",
            "border": "#1E2D4A",
            "border_focus": "#00F0FF",
            "text_primary": "#E2E8F0",
            "text_secondary": "#8A9BB4",
            "cyan": "#00F0FF",
            "low": "#00FF87",
            "high": "#FF2A5F"
        }

        # Custom Title Bar
        self.title_bar = tk.Frame(self.window, bg="#0D1321", relief="flat", bd=0, highlightthickness=1, highlightbackground=self.colors["border"])
        self.title_bar.pack(fill="x", side="top")
        
        self.title_label_bar = tk.Label(self.title_bar, text="🛡 THREATVISION MATRIX", font=("Segoe UI Semibold", 9), bg="#0D1321", fg=self.colors["cyan"])
        self.title_label_bar.pack(side="left", padx=10, pady=5)
        
        btn_frame = tk.Frame(self.title_bar, bg="#0D1321")
        btn_frame.pack(side="right")

        self.close_btn = tk.Button(btn_frame, text="✕", bg="#0D1321", fg=self.colors["high"], font=("Segoe UI", 10, "bold"), bd=0, command=self.shutdown_login, activebackground=self.colors["high"], activeforeground="white", cursor="hand2", width=3)
        self.close_btn.pack(side="right", padx=(2, 10))

        self.max_btn = tk.Button(btn_frame, text="□", bg="#0D1321", fg=self.colors["cyan"], font=("Segoe UI", 10, "bold"), bd=0, command=self.toggle_fullscreen, activebackground=self.colors["cyan"], activeforeground="black", cursor="hand2", width=3)
        self.max_btn.pack(side="right", padx=2)

        self.min_btn = tk.Button(btn_frame, text="—", bg="#0D1321", fg=self.colors["cyan"], font=("Segoe UI", 10, "bold"), bd=0, command=self.minimize_window, activebackground=self.colors["cyan"], activeforeground="black", cursor="hand2", width=3)
        self.min_btn.pack(side="right", padx=2)
        
        self.title_bar.bind("<Button-1>", self.start_move)
        self.title_label_bar.bind("<Button-1>", self.start_move)
        self.title_bar.bind("<B1-Motion>", self.do_move)
        self.title_label_bar.bind("<B1-Motion>", self.do_move)

        # -------- FADE IN --------
        self.window.attributes("-alpha", 0.0)
        self.fade_in()

        # -------- DYNAMIC GRID BACKGROUND --------
        self.bg_canvas = tk.Canvas(
            self.window,
            bg=self.colors["bg"],
            highlightthickness=0
        )
        self.bg_canvas.place(x=0, y=0, relwidth=1, relheight=1)
        
        self.title_bar.lift() # Fix title bar overlapping issue
        self.window.bind("<Map>", self.on_map)
        
        self.draw_grid_background()
        
        self.active_grid_items = []
        self.animate_grid_telemetry()

        # -------- HD TITLE & TYPOGRAPHY --------
        self.title_text = "Threat Vision  "
        self.title_label = tk.Label(
            self.window,
            text="",
            font=("Segoe UI", 32, "bold"),
            fg=self.colors["cyan"],
            bg=self.colors["bg"]
        )
        self.title_label.pack(pady=(45, 5))

        # Clock Telemetry
        self.clock = tk.Label(
            self.window,
            font=("Consolas", 11, "bold"),
            fg=self.colors["text_secondary"],
            bg=self.colors["bg"]
        )
        self.clock.place(relx=0.98, y=35, anchor="ne")

        # Online Status Telemetry
        self.status = tk.Label(
            self.window,
            text="● SYSTEM ONLINE",
            fg=self.colors["low"],
            bg=self.colors["bg"],
            font=("Consolas", 10, "bold")
        )
        self.status.pack(pady=5)

        self.subtitle = tk.Label(
            self.window,
            text="Threat Detection • Malware Analysis • Secure Authentication",
            font=("Segoe UI Semibold", 10),
            fg=self.colors["text_secondary"],
            bg=self.colors["bg"]
        )
        self.subtitle.pack(pady=(0, 10))

        # -------- FORM FRAME (Cyber Card Panel) --------
        self.form = tk.Frame(
            self.window,
            bg=self.colors["panel"],
            highlightbackground=self.colors["border"],
            highlightcolor=self.colors["border"],
            highlightthickness=1
        )
        self.form.pack(pady=15, ipadx=45, ipady=15)

        # Corner Brackets for Form Panel
        self.draw_corner_brackets(self.form)

        # ================= ANIMATED BIOMETRIC LASER SCANNER =================
        self.lock_canvas = tk.Canvas(
            self.form,
            width=100,
            height=100,
            bg=self.colors["panel"],
            highlightthickness=0
        )
        self.lock_canvas.pack(pady=(15, 5))
        self.setup_lock_rings()
        
        self.ring_angle = 0
        self.scanner_y = 30
        self.scanner_dir = 1.5
        
        self.animate_lock_rings()

        # Section Header
        tk.Label(
            self.form,
            text="COGNITIVE AUTHENTICATION PANEL",
            font=("Segoe UI Semibold", 9, "bold"),
            fg=self.colors["cyan"],
            bg=self.colors["panel"]
        ).pack(pady=(5, 15))

        # Username Input
        tk.Label(
            self.form,
            text="USERNAME",
            font=("Segoe UI Semibold", 9),
            fg=self.colors["text_secondary"],
            bg=self.colors["panel"]
        ).pack(anchor="w", padx=25, pady=(5, 5))

        # Cyber capsule box for Username
        self.username_canvas = tk.Canvas(
            self.form,
            width=300,
            height=38,
            bg=self.colors["panel"],
            highlightthickness=0
        )
        self.username_canvas.pack(pady=(0, 15), padx=25)
        
        self.username = tk.Entry(
            self.username_canvas,
            font=("Consolas", 12),
            bg="#050811",
            fg=self.colors["text_primary"],
            insertbackground=self.colors["cyan"],
            relief="flat",
            bd=0
        )
        self.username_bg_poly = self.draw_cyber_capsule(self.username_canvas, self.colors["border"])
        self.username_canvas.create_window(150, 19, window=self.username, width=270, height=22)
        self.bind_focus_effects(self.username, self.username_canvas, self.username_bg_poly)

        # Password Input
        tk.Label(
            self.form,
            text="PASSWORD",
            font=("Segoe UI Semibold", 9),
            fg=self.colors["text_secondary"],
            bg=self.colors["panel"]
        ).pack(anchor="w", padx=25, pady=(5, 5))

        # Cyber capsule box for Password
        self.password_canvas = tk.Canvas(
            self.form,
            width=300,
            height=38,
            bg=self.colors["panel"],
            highlightthickness=0
        )
        self.password_canvas.pack(pady=(0, 25), padx=25)

        self.password = tk.Entry(
            self.password_canvas,
            font=("Consolas", 12),
            show="*",
            bg="#050811",
            fg=self.colors["text_primary"],
            insertbackground=self.colors["cyan"],
            relief="flat",
            bd=0
        )
        self.password_bg_poly = self.draw_cyber_capsule(self.password_canvas, self.colors["border"])
        self.password_canvas.create_window(150, 19, window=self.password, width=270, height=22)
        self.bind_focus_effects(self.password, self.password_canvas, self.password_bg_poly)

        # -------- BUTTONS (Flat Styled Controls) --------
        self.btn_register = tk.Button(
            self.form,
            text="Register",
            width=26,
            bg="#1B2D4C",
            fg=self.colors["text_primary"],
            font=("Segoe UI Semibold", 11, "bold"),
            cursor="hand2",
            bd=0,
            relief="flat",
            activebackground=self.colors["cyan"],
            activeforeground=self.colors["bg"],
            command=self.register_user
        )
        self.btn_register.pack(pady=5)

        self.btn_login = tk.Button(
            self.form,
            text="Login",
            width=26,
            bg="#11352A",
            fg=self.colors["text_primary"],
            font=("Segoe UI Semibold", 11, "bold"),
            cursor="hand2",
            bd=0,
            relief="flat",
            activebackground=self.colors["low"],
            activeforeground=self.colors["bg"],
            command=self.login_user
        )
        self.btn_login.pack(pady=5)

        self.btn_exit = tk.Button(
            self.form,
            text="Exit",
            width=26,
            bg="#4A1A25",
            fg=self.colors["text_primary"],
            font=("Segoe UI Semibold", 11, "bold"),
            cursor="hand2",
            bd=0,
            relief="flat",
            activebackground=self.colors["high"],
            activeforeground=self.colors["bg"],
            command=self.shutdown_login
        )
        self.btn_exit.pack(pady=5)

        # ================= CONNECTION HANDSHAKE CONSOLE =================
        self.handshake_terminal = tk.Text(
            self.window,
            bg="#050811",
            fg=self.colors["cyan"],
            font=("Consolas", 8, "bold"),
            relief="flat",
            bd=1,
            highlightbackground=self.colors["border"],
            highlightthickness=1,
            height=4,
            width=68
        )
        self.handshake_terminal.pack(pady=(5, 5))
        
        # Configure Handshake Terminal Colorized tags
        self.handshake_terminal.tag_config("sys", foreground=self.colors["cyan"])
        self.handshake_terminal.tag_config("info", foreground=self.colors["low"])
        self.handshake_terminal.tag_config("timestamp", foreground=self.colors["text_secondary"])
        
        self.simulate_handshake()

        # -------- ANIMATIONS --------
        self.lock_id = None
        self.handshake_id = None
        self.grid_id = None
        self.title_id = None
        self.glow_id = None
        self.clock_id = None
        self.fade_id = None
        self.index = 0
        self.color_cycle = itertools.cycle(["#00FFFF", "#4AE3F2", "#84F6FF", "#E2E8F0"])
        self.animate_title()
        self.button_hover_effects()
        self.update_clock()

        # Footer Version Indicator
        footer = tk.Label(
            self.window,
            text="ThreatVision Protection Platform // Version 2.0",
            fg=self.colors["text_secondary"],
            bg=self.colors["bg"],
            font=("Segoe UI Semibold", 9)
        )
        footer.pack(side="bottom", pady=10)

        self.window.mainloop()

    # ---------------- FADE IN (Glassmorphism) ----------------
    
    def close_app(self):

        if getattr(self, 'lock_id', None): self.window.after_cancel(self.lock_id)
        if getattr(self, 'handshake_id', None): self.window.after_cancel(self.handshake_id)
        if getattr(self, 'grid_id', None): self.window.after_cancel(self.grid_id)
        if getattr(self, 'title_id', None): self.window.after_cancel(self.title_id)
        if getattr(self, 'glow_id', None): self.window.after_cancel(self.glow_id)
        if getattr(self, 'clock_id', None): self.window.after_cancel(self.clock_id)
        if getattr(self, 'fade_id', None): self.window.after_cancel(self.fade_id)
        if getattr(self, 'lock_id', None): self.window.after_cancel(self.lock_id)
        if getattr(self, 'handshake_id', None): self.window.after_cancel(self.handshake_id)
    def fade_in(self):
        alpha = self.window.attributes("-alpha")
        if alpha < 1.0:
            alpha += 0.05
            self.window.attributes("-alpha", min(alpha, 1.0))
            self.fade_id = self.window.after(30, self.fade_in)
            
    def close_app(self):

        if getattr(self, 'lock_id', None): self.window.after_cancel(self.lock_id)
        if getattr(self, 'handshake_id', None): self.window.after_cancel(self.handshake_id)
        if getattr(self, 'grid_id', None): self.window.after_cancel(self.grid_id)
        if getattr(self, 'title_id', None): self.window.after_cancel(self.title_id)
        if getattr(self, 'glow_id', None): self.window.after_cancel(self.glow_id)
        if getattr(self, 'clock_id', None): self.window.after_cancel(self.clock_id)
        if getattr(self, 'fade_id', None): self.window.after_cancel(self.fade_id)
        self.window.destroy()

    # ---------------- WINDOW DRAG & STATE CONTROLS ----------------
    def start_move(self, event):
        self.x = event.x
        self.y = event.y

    def do_move(self, event):
        deltax = event.x - self.x
        deltay = event.y - self.y
        x = self.window.winfo_x() + deltax
        y = self.window.winfo_y() + deltay
        self.window.geometry(f"+{x}+{y}")

    def toggle_fullscreen(self):
        self.is_fullscreen = getattr(self, "is_fullscreen", True)
        if self.is_fullscreen:
            self.window.geometry("820x760")
            center_x = int(self.window.winfo_screenwidth()/2 - 820/2)
            center_y = int(self.window.winfo_screenheight()/2 - 760/2)
            self.window.geometry(f"+{center_x}+{center_y}")
            self.is_fullscreen = False
        else:
            screen_width = self.window.winfo_screenwidth()
            screen_height = self.window.winfo_screenheight()
            self.window.geometry(f'{screen_width}x{screen_height}+0+0')
            self.is_fullscreen = True

    def minimize_window(self):
        self.window.overrideredirect(False)
        self.window.iconify()

    def on_map(self, event):
        if str(event.widget) == str(self.window):
            if self.window.wm_state() == 'normal':
                self.window.overrideredirect(True)

    # ---------------- DRAW TECH HUD CORNER BRACKETS ----------------
    def draw_corner_brackets(self, parent):
        size = 12
        color = self.colors["cyan"]
        bg = parent.cget("bg")
        # Top Left
        tk.Label(parent, text="┌", font=("Consolas", size), fg=color, bg=bg).place(relx=0.005, rely=0.005)
        # Top Right
        tk.Label(parent, text="┐", font=("Consolas", size), fg=color, bg=bg).place(relx=0.995, rely=0.005, anchor="ne")
        # Bottom Left
        tk.Label(parent, text="└", font=("Consolas", size), fg=color, bg=bg).place(relx=0.005, rely=0.995, anchor="sw")
        # Bottom Right
        tk.Label(parent, text="┘", font=("Consolas", size), fg=color, bg=bg).place(relx=0.995, rely=0.995, anchor="se")

    # ---------------- BIOMETRIC SCANNER DRAWING & LOCK RINGS ----------------
    def setup_lock_rings(self):
        c = self.lock_canvas
        # Concentric background circles
        c.create_oval(15, 15, 85, 85, outline="#111B2E", width=1.5)
        c.create_oval(25, 25, 75, 75, outline="#111B2E", width=1, dash=(2, 2))
        
        # Center fingerprint vector lines simulation
        c.create_arc(35, 35, 65, 65, start=45, extent=90, style="arc", outline=self.colors["text_secondary"], width=1)
        c.create_arc(42, 42, 58, 58, start=135, extent=90, style="arc", outline=self.colors["text_secondary"], width=1)
        c.create_arc(48, 48, 52, 52, start=90, extent=180, style="arc", outline=self.colors["text_secondary"], width=1)

        # Padre padlock center text
        self.lock_lbl = c.create_text(50, 50, text="🔒", font=("Segoe UI", 12), fill=self.colors["text_secondary"])

        # Rotational arcs
        self.outer_ring = c.create_arc(
            10, 10, 90, 90,
            start=0, extent=80,
            style="arc", outline=self.colors["cyan"], width=2
        )
        self.inner_ring = c.create_arc(
            20, 20, 80, 80,
            start=180, extent=100,
            style="arc", outline=self.colors["low"], width=1.5
        )

        # Scanning neon laser line
        self.laser_line = c.create_line(30, 30, 70, 30, fill=self.colors["low"], width=2)

    # ---------------- ANIMATE SCANNER RADAR & BIOMETRIC BEAM ----------------
    def animate_lock_rings(self):
        if not self.window.winfo_exists(): return
        # 1. Rotational arcs update
        self.ring_angle = (self.ring_angle + 3) % 360
        self.lock_canvas.itemconfigure(self.outer_ring, start=self.ring_angle)
        self.lock_canvas.itemconfigure(self.inner_ring, start=-self.ring_angle * 1.5)
        
        # 2. Padre icon color pulsing
        color = self.colors["low"] if self.ring_angle % 60 < 30 else self.colors["cyan"]
        self.lock_canvas.itemconfigure(self.lock_lbl, fill=color)

        # 3. Biometric laser sweep bounce animation (height 30 to 70)
        self.scanner_y += self.scanner_dir
        if self.scanner_y >= 70 or self.scanner_y <= 30:
            self.scanner_dir = -self.scanner_dir
        
        self.lock_canvas.coords(self.laser_line, 30, self.scanner_y, 70, self.scanner_y)
        # Laser pulse effect
        laser_color = self.colors["low"] if int(self.scanner_y) % 2 == 0 else self.colors["cyan"]
        self.lock_canvas.itemconfigure(self.laser_line, fill=laser_color)

        self.id_lock = self.lock_id = self.window.after(35, self.animate_lock_rings)

    # ---------------- DYNAMIC SOCKET LOGS HANDSHAKE FEED ----------------
    def simulate_handshake(self):
        if not self.window.winfo_exists():
            return
        ts = lambda: f"[{time.strftime('%H:%M:%S')}]"
        
        msgs = [
            "[ SYS ] Socket mapping: node port 443 listening.\n",
            "[ SYS ] Key exchange verified: active SSL layer positive.\n",
            "[ INFO] Node authentication latency: 14ms (grid secure).\n",
            "[ SYS ] Awaiting secure key handshake validation...\n",
            "[ INFO] Firewall database synced: ruleset 0x89F0A.\n",
            "[ SYS ] Node handshake buffer initialized successfully.\n"
        ]
        chosen_msg = random.choice(msgs)
        formatted_msg = f"{ts()} {chosen_msg}"
        
        self.handshake_terminal.config(state="normal")
        if "[ SYS ]" in chosen_msg:
            self.handshake_terminal.insert(tk.END, formatted_msg, "sys")
        else:
            self.handshake_terminal.insert(tk.END, formatted_msg, "info")
            
        self.handshake_terminal.see(tk.END)
        self.handshake_terminal.config(state="disabled")
        self.id_handshake = self.handshake_id = self.window.after(3000, self.simulate_handshake)

    # ---------------- DRAW CYBERPOLYGON CAPSULE CONTAINER ----------------
    def draw_cyber_capsule(self, canvas, border_color):
        pts = [
            12, 2,        # Top-left start
            288, 2,       # Top-right start
            298, 12,      # Top-right cut
            298, 26,      # Bottom-right cut
            288, 36,      # Bottom-right end
            12, 36,       # Bottom-left end
            2, 26,        # Bottom-left cut
            2, 12         # Top-left cut
        ]
        canvas.create_polygon(pts, fill="#050811", outline="")
        poly = canvas.create_polygon(pts, fill="", outline=border_color, width=1.5)
        return poly

    # ---------------- DRAW GRID BACKGROUND & COORDINATES ----------------
    def draw_grid_background(self):
        w = self.window.winfo_screenwidth()
        h = self.window.winfo_screenheight()
        grid_size = 40
        for x in range(0, w, grid_size):
            self.bg_canvas.create_line(x, 0, x, h, fill="#0E1524", width=1)
        for y in range(0, h, grid_size):
            self.bg_canvas.create_line(0, y, w, y, fill="#0E1524", width=1)
        
        # Center tech circles
        self.bg_canvas.create_oval(w//2 - 250, h//2 - 250, w//2 + 250, h//2 + 250, outline="#111B2E", width=1)
        self.bg_canvas.create_oval(w//2 - 150, h//2 - 150, w//2 + 150, h//2 + 150, outline="#111B2E", width=1, dash=(3,3))

    # ---------------- ANIMATED MATRIX COORDINATES GRID TELEMETRY ----------------
    def animate_grid_telemetry(self):
        if not self.window.winfo_exists():
            return
        
        # Spawns dynamic, fading grid intersection address keys
        if random.random() < 0.35:
            grid_cols = [160, 320, 480, 640]
            grid_rows = [160, 320, 480]
            cx = random.choice(grid_cols)
            cy = random.choice(grid_rows)
            hex_val = f"0x{random.randint(0x10, 0xFF):02X}"
            tid = self.bg_canvas.create_text(
                cx + 14, cy + 8,
                text=f"NODE_{hex_val}",
                font=("Consolas", 6, "bold"),
                fill=self.colors["cyan"]
            )
            self.active_grid_items.append({"id": tid, "alpha": 255})
            
        # Update/Fade out coordinates color
        active = []
        for item in self.active_grid_items:
            item["alpha"] -= 18
            if item["alpha"] > 0:
                intensity = f"{int(item['alpha'] * 0.9):02x}"
                hex_color = f"#00{intensity}{intensity}"
                self.bg_canvas.itemconfigure(item["id"], fill=hex_color)
                active.append(item)
            else:
                self.bg_canvas.delete(item["id"])
                
        self.active_grid_items = active
        self.id_grid = self.grid_id = self.window.after(120, self.animate_grid_telemetry)

    # ---------------- TYPE TITLE ----------------
    def animate_title(self):
        if not self.window.winfo_exists(): return
        if self.index <= len(self.title_text):
            self.title_label.config(text=self.title_text[:self.index])
            self.index += 1
            self.id_title = self.title_id = self.window.after(60, self.animate_title)
        else:
            self.color_glow()

    # ---------------- COLOR GLOW ----------------
    def color_glow(self):
        if not self.window.winfo_exists():
            return
        self.title_label.config(fg=next(self.color_cycle))
        self.id_glow = self.glow_id = self.window.after(250, self.color_glow)

    # ---------------- SMOOTH COLOR INTERPOLATION ----------------
    def _interpolate_color(self, c1, c2, factor):
        c1 = c1.lstrip('#')
        c2 = c2.lstrip('#')
        r1, g1, b1 = int(c1[0:2], 16), int(c1[2:4], 16), int(c1[4:6], 16)
        r2, g2, b2 = int(c2[0:2], 16), int(c2[2:4], 16), int(c2[4:6], 16)
        r = int(r1 + (r2 - r1) * factor)
        g = int(g1 + (g2 - g1) * factor)
        b = int(b1 + (b2 - b1) * factor)
        return f"#{r:02x}{g:02x}{b:02x}"

    # ---------------- BUTTON HOVER ----------------
    def button_hover_effects(self):
        def setup_anim(btn, normal_bg, accent_color):
            btn.anim_state = 0.0
            btn.anim_target = 0.0
            btn.anim_id = None
            
            def animate():
                diff = btn.anim_target - btn.anim_state
                if abs(diff) < 0.05:
                    btn.anim_state = btn.anim_target
                else:
                    btn.anim_state += diff * 0.3
                    
                current_bg = self._interpolate_color(normal_bg, accent_color, btn.anim_state)
                current_fg = self._interpolate_color(accent_color, self.colors["bg"], btn.anim_state)
                
                btn.config(bg=current_bg, fg=current_fg)
                if btn.anim_state != btn.anim_target:
                    btn.anim_id = self.window.after(16, animate)
                    
            def on_enter(e):
                btn.anim_target = 1.0
                if btn.anim_id:
                    self.window.after_cancel(btn.anim_id)
                animate()
                
            def on_leave(e):
                btn.anim_target = 0.0
                if btn.anim_id:
                    self.window.after_cancel(btn.anim_id)
                animate()
                
            def on_press(e):
                btn.config(bg="#FFFFFF", fg=self.colors["bg"])
                
            def on_release(e):
                btn.config(bg=accent_color, fg=self.colors["bg"])

            btn.bind("<Enter>", on_enter)
            btn.bind("<Leave>", on_leave)
            btn.bind("<ButtonPress-1>", on_press)
            btn.bind("<ButtonRelease-1>", on_release)
            
        setup_anim(self.btn_register, "#1B2D4C", self.colors["cyan"])
        setup_anim(self.btn_login, "#11352A", self.colors["low"])
        setup_anim(self.btn_exit, "#4A1A25", self.colors["high"])

    # ---------------- FOCUS GLOW ----------------
    def bind_focus_effects(self, entry, canvas, poly_id):
        def on_focus_in(e):
            canvas.itemconfigure(poly_id, outline=self.colors["border_focus"], width=2)

        def on_focus_out(e):
            canvas.itemconfigure(poly_id, outline=self.colors["border"], width=1.5)

        entry.bind("<FocusIn>", on_focus_in)
        entry.bind("<FocusOut>", on_focus_out)

    
    def shutdown_login(self):
        for anim_id in [getattr(self, 'id_lock', None), getattr(self, 'id_handshake', None), getattr(self, 'id_grid', None), getattr(self, 'id_title', None), getattr(self, 'id_glow', None), getattr(self, 'id_clock', None)]:
            if anim_id:
                try: self.window.after_cancel(anim_id)
                except: pass
        if getattr(self, 'lock_id', None): self.window.after_cancel(self.lock_id)
        if getattr(self, 'handshake_id', None): self.window.after_cancel(self.handshake_id)
        if getattr(self, 'grid_id', None): self.window.after_cancel(self.grid_id)
        if getattr(self, 'title_id', None): self.window.after_cancel(self.title_id)
        if getattr(self, 'glow_id', None): self.window.after_cancel(self.glow_id)
        if getattr(self, 'clock_id', None): self.window.after_cancel(self.clock_id)
        if getattr(self, 'fade_id', None): self.window.after_cancel(self.fade_id)
        self.window.destroy()

    # ---------------- CLOCK UPDATE ----------------
    def update_clock(self):
        if not self.window.winfo_exists(): return
        current = time.strftime("%I:%M:%S %p")
        self.clock.config(text=current)
        self.id_clock = self.clock_id = self.window.after(1000, self.update_clock)

    # ---------------- REGISTER ----------------
    def register_user(self):
        user = self.username.get()
        pwd = self.password.get()

        if register(user, pwd):
            write_log(user, "Registered")
            messagebox.showinfo("Success", "Registered Successfully")
        else:
            messagebox.showerror("Error", "User already exists")

    # ---------------- LOGIN ----------------
    def login_user(self):
        user = self.username.get()
        pwd = self.password.get()

        if login(user, pwd):
            write_log(user, "Logged In")
            messagebox.showinfo("Success", "Login Successful")
            if getattr(self, 'lock_id', None): self.window.after_cancel(self.lock_id)
            if getattr(self, 'handshake_id', None): self.window.after_cancel(self.handshake_id)
            if getattr(self, 'grid_id', None): self.window.after_cancel(self.grid_id)
            if getattr(self, 'title_id', None): self.window.after_cancel(self.title_id)
            if getattr(self, 'glow_id', None): self.window.after_cancel(self.glow_id)
            if getattr(self, 'clock_id', None): self.window.after_cancel(self.clock_id)
            if getattr(self, 'fade_id', None): self.window.after_cancel(self.fade_id)
            self.window.destroy()
            Dashboard(user)
        else:
            messagebox.showerror("Error", "Invalid Credentials")