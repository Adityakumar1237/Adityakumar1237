import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import time
import math
import random
import matplotlib.pyplot as plt

from file_analyzer import analyze_file
from hash_analyzer import md5, sha1, sha256
from threat_engine import calculate_threat_score, risk_level
from logger import write_log
from report_generator import generate_report as create_pdf_report
from quarantine import move_to_quarantine

# Enable Windows High-DPI Scaling Awareness for razor-sharp HD typography
try:
    import ctypes
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except:
        pass


class Dashboard:

    def __init__(self, username):

        self.username = username
        self.selected_file = None
        self.analysis_history = {
            "LOW": 0,
            "MEDIUM": 0,
            "HIGH": 0
        }

        # MAIN WINDOW (High-tech Dark Theme)
        self.window = tk.Tk()
        self.window.title("ThreatVision Security Dashboard v2.0")
        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()
        self.window.geometry(f'{screen_width}x{screen_height}+0+0')
        self.window.minsize(1200, 750)
        self.window.configure(bg="#000000")  # Pure black background
        self.window.attributes("-alpha", 1.0) # Solid, no transparency
        self.window.overrideredirect(True)

        # Custom Palette Config (Professional SOC Theme)
        self.colors = {
            "bg": "#0B1120",           # Slate Dark
            "panel": "#1E293B",        # Slate Panel
            "border": "#334155",       # Slate Border
            "text_primary": "#F8FAFC", # Crisp White
            "text_secondary": "#94A3B8",# Muted Silver
            "cyan": "#38BDF8",         # Sky Blue (Primary)
            "low": "#10B981",          # Emerald Green (Safe)
            "medium": "#F59E0B",       # Amber (Warning)
            "high": "#E11D48"          # Rose Red (Critical)
        }

        # Custom Title Bar
        self.title_bar = tk.Frame(self.window, bg=self.colors["panel"], relief="flat", bd=0, highlightthickness=1, highlightbackground=self.colors["border"])
        self.title_bar.pack(fill="x", side="top")
        
        self.title_label_bar = tk.Label(self.title_bar, text="🛡 THREATVISION SECURITY DASHBOARD", font=("Segoe UI Semibold", 9), bg=self.colors["panel"], fg=self.colors["cyan"])
        self.title_label_bar.pack(side="left", padx=10, pady=5)
        
        btn_frame = tk.Frame(self.title_bar, bg=self.colors["panel"])
        btn_frame.pack(side="right")

        self.close_btn = tk.Button(btn_frame, text="✕", bg=self.colors["panel"], fg=self.colors["high"], font=("Segoe UI", 10, "bold"), bd=0, command=self.shutdown_dashboard, activebackground=self.colors["high"], activeforeground="white", cursor="hand2", width=3)
        self.close_btn.pack(side="right", padx=(2, 10))

        self.max_btn = tk.Button(btn_frame, text="□", bg=self.colors["panel"], fg=self.colors["cyan"], font=("Segoe UI", 10, "bold"), bd=0, command=self.toggle_fullscreen, activebackground=self.colors["cyan"], activeforeground="white", cursor="hand2", width=3)
        self.max_btn.pack(side="right", padx=2)

        self.min_btn = tk.Button(btn_frame, text="—", bg=self.colors["panel"], fg=self.colors["cyan"], font=("Segoe UI", 10, "bold"), bd=0, command=self.minimize_window, activebackground=self.colors["cyan"], activeforeground="white", cursor="hand2", width=3)
        self.min_btn.pack(side="right", padx=2)
        
        self.title_bar.bind("<Button-1>", self.start_move)
        self.title_label_bar.bind("<Button-1>", self.start_move)
        self.title_bar.bind("<B1-Motion>", self.do_move)
        self.title_label_bar.bind("<B1-Motion>", self.do_move)

        # ================= NODE NETWORK BACKGROUND =================
        self.bg_canvas = tk.Canvas(self.window, bg=self.colors["bg"], highlightthickness=0)
        self.bg_canvas.place(x=0, y=0, relwidth=1, relheight=1)
        
        self.title_bar.lift() # Fix title bar overlapping issue
        self.window.bind("<Map>", self.on_map)
        
        self.init_nodes()
        self.animate_nodes()

        self.radar_angle = 0
        self.radar_blips = []             # Active sonar target blips
        self.osc_points = [45] * 38       # Carrier wave points
        self.osc_points_2 = [45] * 38     # Threat signal wave points

        # ================= HEADER PANEL =================
        self.header = tk.Frame(
            self.window,
            bg=self.colors["panel"],
            height=90,
            highlightbackground=self.colors["border"],
            highlightcolor=self.colors["border"],
            highlightthickness=1
        )
        self.header.pack(fill="x", padx=15, pady=(15, 5))
        self.header.pack_propagate(False)

        # Title Container
        title_frame = tk.Frame(self.header, bg=self.colors["panel"])
        title_frame.pack(side="left", padx=25, fill="y")
        
        self.title_icon = tk.Label(
            title_frame,
            text="🛡",
            font=("Segoe UI", 26),
            fg=self.colors["cyan"],
            bg=self.colors["panel"]
        )
        self.title_icon.pack(side="left", padx=(0, 10))

        self.title = tk.Label(
            title_frame,
            text="ThreatVision",
            font=("Segoe UI Semibold", 24, "bold"),
            fg=self.colors["cyan"],
            bg=self.colors["panel"]
        )
        self.title.pack(side="left")

        self.title_sub = tk.Label(
            title_frame,
            text=" //THREAT SCANNER",
            font=("Segoe UI Semibold", 10, "bold"),
            fg=self.colors["text_secondary"],
            bg=self.colors["panel"]
        )
        self.title_sub.pack(side="left", pady=(8, 0))

        # Status & User Panel
        self.system_status = tk.Label(
            self.header,
            text="● SYSTEM SECURE & ONLINE",
            font=("Consolas", 11, "bold"),
            fg=self.colors["low"],
            bg=self.colors["panel"]
        )
        self.system_status.pack(side="right", padx=25)

        self.clock = tk.Label(
            self.header,
            font=("Consolas", 12, "bold"),
            fg=self.colors["text_secondary"],
            bg=self.colors["panel"]
        )
        self.clock.pack(side="right", padx=20)

        self.user_badge = tk.Label(
            self.header,
            text=f"OPERATOR: {self.username.upper()}",
            font=("Consolas", 11, "bold"),
            fg=self.colors["cyan"],
            bg=self.colors["panel"]
        )
        self.user_badge.pack(side="right", padx=20)

        # ================= MAIN WORKSPACE AREA =================
        workspace = tk.Frame(self.window, bg=self.colors["bg"])
        workspace.pack(fill="both", expand=True, padx=15, pady=10)

        # 1. Left Sidebar (Control Center)
        sidebar = tk.Frame(
            workspace,
            bg=self.colors["panel"],
            width=250,
            highlightbackground=self.colors["border"],
            highlightcolor=self.colors["border"],
            highlightthickness=1
        )
        sidebar.pack(side="left", fill="y", padx=(0, 10))
        sidebar.pack_propagate(False)

        sidebar_title = tk.Label(
            sidebar,
            text="CONTROL MODULES",
            font=("Segoe UI Semibold", 11, "bold"),
            fg=self.colors["text_secondary"],
            bg=self.colors["panel"]
        )
        sidebar_title.pack(anchor="w", padx=20, pady=(20, 15))

        # Action Buttons
        upload_btn = tk.Button(
            sidebar,
            text="📂 Upload Target",
            bg=self.colors["panel"],
            fg=self.colors["text_primary"],
            activebackground=self.colors["cyan"],
            activeforeground=self.colors["bg"],
            font=("Segoe UI Semibold", 11, "bold"),
            relief="flat",
            bd=0,
            cursor="hand2",
            padx=20,
            pady=12,
            anchor="w",
            command=self.upload_file
        )
        upload_btn.pack(fill="x", padx=10, pady=5)

        analyze_btn = tk.Button(
            sidebar,
            text="🔍 Analyze File",
            bg=self.colors["panel"],
            fg=self.colors["text_primary"],
            activebackground=self.colors["cyan"],
            activeforeground=self.colors["bg"],
            font=("Segoe UI Semibold", 11, "bold"),
            relief="flat",
            bd=0,
            cursor="hand2",
            padx=20,
            pady=12,
            anchor="w",
            command=self.analyze
        )
        analyze_btn.pack(fill="x", padx=10, pady=5)

        report_btn = tk.Button(
            sidebar,
            text="📄 Export Report",
            bg=self.colors["panel"],
            fg=self.colors["text_primary"],
            activebackground=self.colors["cyan"],
            activeforeground=self.colors["bg"],
            font=("Segoe UI Semibold", 11, "bold"),
            relief="flat",
            bd=0,
            cursor="hand2",
            padx=20,
            pady=12,
            anchor="w",
            command=self.generate_report
        )
        report_btn.pack(fill="x", padx=10, pady=5)

        stats_btn = tk.Button(
            sidebar,
            text="📊Threat Metric ",
            bg=self.colors["panel"],
            fg=self.colors["text_primary"],
            activebackground=self.colors["cyan"],
            activeforeground=self.colors["bg"],
            font=("Segoe UI Semibold", 11, "bold"),
            relief="flat",
            bd=0,
            cursor="hand2",
            padx=20,
            pady=12,
            anchor="w",
            command=self.show_statistics
        )
        stats_btn.pack(fill="x", padx=10, pady=5)

        logs_btn = tk.Button(
            sidebar,
            text="📜 System Logs",
            bg=self.colors["panel"],
            fg=self.colors["text_primary"],
            activebackground=self.colors["cyan"],
            activeforeground=self.colors["bg"],
            font=("Segoe UI Semibold", 11, "bold"),
            relief="flat",
            bd=0,
            cursor="hand2",
            padx=20,
            pady=12,
            anchor="w",
            command=self.view_logs
        )
        logs_btn.pack(fill="x", padx=10, pady=5)

        quarantine_btn = tk.Button(
            sidebar,
            text="🛡 Force Quarantine",
            bg=self.colors["panel"],
            fg=self.colors["text_primary"],
            activebackground=self.colors["cyan"],
            activeforeground=self.colors["bg"],
            font=("Segoe UI Semibold", 11, "bold"),
            relief="flat",
            bd=0,
            cursor="hand2",
            padx=20,
            pady=12,
            anchor="w",
            command=self.manual_quarantine
        )
        quarantine_btn.pack(fill="x", padx=10, pady=5)

        # ================= OSCILLOSCOPE FEED =================
        self.osc_canvas = tk.Canvas(
            sidebar,
            height=90,
            bg="#0A0E17",
            highlightthickness=1,
            highlightbackground=self.colors["border"]
        )
        self.osc_canvas.pack(fill="x", side="bottom", padx=10, pady=15)
        
        # Gridlines on oscilloscope
        for x_line in range(0, 230, 20):
            self.osc_canvas.create_line(x_line, 0, x_line, 90, fill="#121824", width=1)
        self.osc_canvas.create_line(0, 45, 230, 45, fill="#1E2D4A", width=1)
        self.osc_label = tk.Label(self.osc_canvas, text="DUAL-TRACE FREQ FEED", font=("Consolas", 7, "bold"), fg=self.colors["text_secondary"], bg="#0A0E17")
        self.osc_label.place(x=8, y=5)

        # Live telemetry readouts directly on oscilloscope canvas
        self.osc_telemetry = self.osc_canvas.create_text(
            220, 82,
            text="BW: 2.4GHz // LAT: 12ms",
            font=("Consolas", 6, "bold"),
            fill=self.colors["cyan"],
            anchor="se"
        )

        # Configure unique cybercolors for each button
        self.button_cyber_setup(upload_btn, "#0C2B1D", "#00FF87")
        self.button_cyber_setup(analyze_btn, "#0A2B3D", "#00F0FF")
        self.button_cyber_setup(report_btn, "#3D2C0A", "#FFD000")
        self.button_cyber_setup(stats_btn, "#2C0A3D", "#D000FF")
        self.button_cyber_setup(logs_btn, "#0A113D", "#4A74FF")
        self.button_cyber_setup(quarantine_btn, "#3D0A14", "#FF2A5F")

        # 2. Right Visual Panel
        right_panel = tk.Frame(workspace, bg=self.colors["bg"])
        right_panel.pack(side="right", fill="both", expand=True)

        # Real-time Metrics Cards (Top half of Right Panel)
        metrics_frame = tk.Frame(right_panel, bg=self.colors["bg"])
        metrics_frame.pack(fill="x", pady=(0, 10))

        # 1. ACTIVE RADAR SCAN card (High-Tech Animation Integration)
        self.radar_card = tk.Frame(
            metrics_frame,
            bg=self.colors["panel"],
            height=90,
            highlightbackground=self.colors["border"],
            highlightcolor=self.colors["border"],
            highlightthickness=1
        )
        self.radar_card.pack(side="left", fill="both", expand=True, padx=(0, 5))
        self.radar_card.pack_propagate(False)
        tk.Label(self.radar_card, text="ACTIVE RADAR MONITOR", font=("Segoe UI Semibold", 9, "bold"), fg=self.colors["text_secondary"], bg=self.colors["panel"]).pack(anchor="w", padx=15, pady=(5, 2))
        
        self.radar_canvas = tk.Canvas(self.radar_card, width=70, height=50, bg=self.colors["panel"], highlightthickness=0)
        self.radar_canvas.pack(anchor="center")
        self.radar_canvas.create_oval(15, 5, 55, 45, outline="#1E2D4A", width=1)
        self.radar_canvas.create_oval(25, 15, 45, 35, outline="#1E2D4A", width=1, dash=(2, 2))
        self.radar_sweep_line = self.radar_canvas.create_line(35, 25, 35, 5, fill=self.colors["cyan"], width=1.5)

        # 2. LOW card with dial gauges & Corner brackets
        self.low_card = tk.Frame(
            metrics_frame,
            bg=self.colors["panel"],
            height=90,
            highlightbackground=self.colors["border"],
            highlightcolor=self.colors["border"],
            highlightthickness=1
        )
        self.low_card.pack(side="left", fill="both", expand=True, padx=5)
        self.low_card.pack_propagate(False)
        tk.Label(self.low_card, text="SAFE / LOW THREATS", font=("Segoe UI Semibold", 9, "bold"), fg=self.colors["text_secondary"], bg=self.colors["panel"]).pack(anchor="w", padx=15, pady=(5, 2))
        
        self.low_gauge_canvas = tk.Canvas(self.low_card, width=180, height=50, bg=self.colors["panel"], highlightthickness=0)
        self.low_gauge_canvas.pack(anchor="w", padx=15)
        self.low_gauge_arc = self.low_gauge_canvas.create_arc(5, 5, 40, 40, start=90, extent=0, style="arc", outline=self.colors["low"], width=3)
        self.low_count_label = self.low_gauge_canvas.create_text(85, 22, text="00", font=("Consolas", 24, "bold"), fill=self.colors["low"])
        self.low_gauge_canvas.create_text(130, 22, text="FILES", font=("Segoe UI Semibold", 9, "bold"), fill=self.colors["text_secondary"])
        self.draw_gauge_brackets(self.low_gauge_canvas, self.colors["low"])

        # 3. MEDIUM card with dial gauges & Corner brackets
        self.med_card = tk.Frame(
            metrics_frame,
            bg=self.colors["panel"],
            height=90,
            highlightbackground=self.colors["border"],
            highlightcolor=self.colors["border"],
            highlightthickness=1
        )
        self.med_card.pack(side="left", fill="both", expand=True, padx=5)
        self.med_card.pack_propagate(False)
        tk.Label(self.med_card, text="SUSPICIOUS / MEDIUM", font=("Segoe UI Semibold", 9, "bold"), fg=self.colors["text_secondary"], bg=self.colors["panel"]).pack(anchor="w", padx=15, pady=(5, 2))
        
        self.med_gauge_canvas = tk.Canvas(self.med_card, width=180, height=50, bg=self.colors["panel"], highlightthickness=0)
        self.med_gauge_canvas.pack(anchor="w", padx=15)
        self.med_gauge_arc = self.med_gauge_canvas.create_arc(5, 5, 40, 40, start=90, extent=0, style="arc", outline=self.colors["medium"], width=3)
        self.med_count_label = self.med_gauge_canvas.create_text(85, 22, text="00", font=("Consolas", 24, "bold"), fill=self.colors["medium"])
        self.med_gauge_canvas.create_text(130, 22, text="FILES", font=("Segoe UI Semibold", 9, "bold"), fill=self.colors["text_secondary"])
        self.draw_gauge_brackets(self.med_gauge_canvas, self.colors["medium"])

        # 4. HIGH card with dial gauges & Corner brackets
        self.high_card = tk.Frame(
            metrics_frame,
            bg=self.colors["panel"],
            height=90,
            highlightbackground=self.colors["border"],
            highlightcolor=self.colors["border"],
            highlightthickness=1
        )
        self.high_card.pack(side="left", fill="both", expand=True, padx=(5, 0))
        self.high_card.pack_propagate(False)
        tk.Label(self.high_card, text="CRITICAL / HIGH", font=("Segoe UI Semibold", 9, "bold"), fg=self.colors["text_secondary"], bg=self.colors["panel"]).pack(anchor="w", padx=15, pady=(5, 2))
        
        self.high_gauge_canvas = tk.Canvas(self.high_card, width=180, height=50, bg=self.colors["panel"], highlightthickness=0)
        self.high_gauge_canvas.pack(anchor="w", padx=15)
        self.high_gauge_arc = self.high_gauge_canvas.create_arc(5, 5, 40, 40, start=90, extent=0, style="arc", outline=self.colors["high"], width=3)
        self.high_count_label = self.high_gauge_canvas.create_text(85, 22, text="00", font=("Consolas", 24, "bold"), fill=self.colors["high"])
        self.high_gauge_canvas.create_text(130, 22, text="FILES", font=("Segoe UI Semibold", 9, "bold"), fill=self.colors["text_secondary"])
        self.draw_gauge_brackets(self.high_gauge_canvas, self.colors["high"])

        # Diagnostic Terminal Frame (Bottom half of Right Panel)
        console_frame = tk.Frame(
            right_panel,
            bg="#050811",  # Darker interior for terminal feel
            highlightbackground=self.colors["border"],
            highlightcolor=self.colors["border"],
            highlightthickness=1
        )
        console_frame.pack(fill="both", expand=True)

        terminal_title_bar = tk.Frame(console_frame, bg=self.colors["panel"], height=30)
        terminal_title_bar.pack(fill="x")
        terminal_title_bar.pack_propagate(False)
        tk.Label(terminal_title_bar, text="● SYSTEM DIAGNOSTIC CONSOLE", font=("Consolas", 9, "bold"), fg=self.colors["text_secondary"], bg=self.colors["panel"]).pack(side="left", padx=15)

        # Scrolling terminal brackets - Cyber corner brackets
        tk.Label(console_frame, text="┌", font=("Consolas", 12), fg=self.colors["cyan"], bg="#050811").place(relx=0.005, rely=0.06)
        tk.Label(console_frame, text="┐", font=("Consolas", 12), fg=self.colors["cyan"], bg="#050811").place(relx=0.995, rely=0.06, anchor="ne")
        tk.Label(console_frame, text="└", font=("Consolas", 12), fg=self.colors["cyan"], bg="#050811").place(relx=0.005, rely=0.99, anchor="sw")
        tk.Label(console_frame, text="┘", font=("Consolas", 12), fg=self.colors["cyan"], bg="#050811").place(relx=0.995, rely=0.99, anchor="se")

        # Scrollbar configuration
        scrollbar = ttk.Scrollbar(console_frame)
        scrollbar.pack(side="right", fill="y", padx=(0, 2), pady=(0, 2))

        self.result_box = tk.Text(
            console_frame,
            bg="#050811",
            fg=self.colors["text_primary"],
            insertbackground=self.colors["cyan"],
            font=("Consolas", 11, "bold"),
            relief="flat",
            bd=0,
            padx=20,
            pady=15,
            selectbackground="#1E3A5F",
            wrap="word",
            yscrollcommand=scrollbar.set
        )
        self.result_box.pack(fill="both", expand=True, padx=10, pady=10)
        scrollbar.config(command=self.result_box.yview)

        # Configure Terminal Colorized Tags
        self.result_box.tag_config("safe", foreground=self.colors["low"])
        self.result_box.tag_config("warn", foreground=self.colors["medium"])
        self.result_box.tag_config("crit", foreground=self.colors["high"])
        self.result_box.tag_config("cyan", foreground=self.colors["cyan"])
        self.result_box.tag_config("gray", foreground=self.colors["text_secondary"])

        # Welcoming message in terminal
        self.result_box.insert(tk.END, ">>> ThreatVision Core Initialized...\n", "cyan")
        self.result_box.insert(tk.END, f">>> Operator: {self.username} active.\n", "gray")
        self.result_box.insert(tk.END, ">>> Ready for target scan. Use modules on the left panel to begin.\n\n", "gray")

        # ================= PROGRESS BAR & STATUS =================
        progress_container = tk.Frame(self.window, bg=self.colors["bg"])
        progress_container.pack(fill="x", padx=15, pady=5)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Cyber.Horizontal.TProgressbar",
            troughcolor="#101626",
            background=self.colors["cyan"],
            bordercolor="#1E2D4A",
            lightcolor=self.colors["cyan"],
            darkcolor=self.colors["cyan"],
            thickness=8
        )

        self.progress = ttk.Progressbar(
            progress_container,
            style="Cyber.Horizontal.TProgressbar",
            mode="determinate"
        )
        self.progress.pack(fill="x", pady=5)

        # Status Bar Panel
        status_panel = tk.Frame(
            self.window,
            bg=self.colors["panel"],
            height=30,
            highlightbackground=self.colors["border"],
            highlightcolor=self.colors["border"],
            highlightthickness=1
        )
        status_panel.pack(fill="x", side="bottom")
        status_panel.pack_propagate(False)

        self.status = tk.Label(
            status_panel,
            text="STATUS: Ready for scanner initialization...",
            bg=self.colors["panel"],
            fg=self.colors["low"],
            font=("Segoe UI Semibold", 9, "bold"),
            anchor="w"
        )
        self.status.pack(side="left", padx=20, fill="y")

        self.target_status = tk.Label(
            status_panel,
            text="TARGET: NONE",
            bg=self.colors["panel"],
            fg=self.colors["text_secondary"],
            font=("Consolas", 9, "bold"),
            anchor="e"
        )
        self.target_status.pack(side="right", padx=20, fill="y")

        # Start animations and clock
        self.title_colors = [
            self.colors["cyan"],
            "#4AE3F2",
            "#84F6FF",
            "#4AE3F2"
        ]
        self.color_index = 0
        self.update_clock()
        self.animate_title()
        self.animate_radar()
        self.animate_oscilloscope()

    # ---------------- DRAW CORNER BRACKETS FOR GAUGE CANVASES ----------------
    def draw_gauge_brackets(self, canvas, outline_color):
        # Draw precise corner ticks inside 180x50 gauge canvases
        w, h = 180, 50
        # Top Left
        canvas.create_line(2, 2, 8, 2, fill=outline_color)
        canvas.create_line(2, 2, 2, 8, fill=outline_color)
        # Top Right
        canvas.create_line(w-2, 2, w-8, 2, fill=outline_color)
        canvas.create_line(w-2, 2, w-2, 8, fill=outline_color)
        # Bottom Left
        canvas.create_line(2, h-2, 8, h-2, fill=outline_color)
        canvas.create_line(2, h-2, 2, h-8, fill=outline_color)
        # Bottom Right
        canvas.create_line(w-2, h-2, w-8, h-2, fill=outline_color)
        canvas.create_line(w-2, h-2, w-2, h-8, fill=outline_color)

    # ---------------- TITLE ANIMATION ----------------
    def animate_title(self):
        if not self.window.winfo_exists(): return
        self.title.config(
            fg=self.title_colors[self.color_index]
        )
        self.title_icon.config(
            fg=self.title_colors[self.color_index]
        )
        self.color_index = (self.color_index + 1) % len(self.title_colors)
        self.window.after(350, self.animate_title)

    # ---------------- RADAR & RADAR TARGET BLIPS ANIMATION ----------------
    def animate_radar(self):
        # 1. Sweep rotation
        if not self.window.winfo_exists(): return
        self.radar_angle = (self.radar_angle + 6) % 360
        rad = math.radians(self.radar_angle)
        x = 35 + 20 * math.cos(rad)
        y = 25 - 20 * math.sin(rad)
        self.radar_canvas.coords(self.radar_sweep_line, 35, 25, x, y)
        
        # 2. Spawning simulated file analysis blips (glowing dots)
        if random.random() < 0.08 and len(self.radar_blips) < 3:
            angle_b = random.uniform(0, 2*math.pi)
            dist_b = random.uniform(5, 18)
            bx = 35 + dist_b * math.cos(angle_b)
            by = 25 - dist_b * math.sin(angle_b)
            # Choose color
            b_color = random.choice([self.colors["low"], self.colors["high"]])
            bid = self.radar_canvas.create_oval(bx-1.5, by-1.5, bx+1.5, by+1.5, fill=b_color, outline="")
            self.radar_blips.append({"id": bid, "alpha": 255})

        # 3. Fade target blips
        active_blips = []
        for blip in self.radar_blips:
            blip["alpha"] -= 15
            if blip["alpha"] > 0:
                if blip["alpha"] < 100:
                    self.radar_canvas.itemconfigure(blip["id"], fill="#111B2E")
                elif blip["alpha"] < 180:
                    self.radar_canvas.itemconfigure(blip["id"], fill="#1E2D4A")
                active_blips.append(blip)
            else:
                self.radar_canvas.delete(blip["id"])
        self.radar_blips = active_blips

        self.window.after(40, self.animate_radar)

    # ---------------- DUAL-TRACE OSCILLOSCOPE FEED ANIMATION ----------------
    def animate_oscilloscope(self):
        if not self.window.winfo_exists(): return
        self.osc_points.pop(0)
        self.osc_points_2.pop(0)
        
        # 1. Base carrier frequency wave (smooth sine)
        rad = math.radians(self.radar_angle * 1.5)
        new_y_1 = 45 + int(20 * math.sin(rad))
        self.osc_points.append(new_y_1)

        # 2. Threat signal frequency trace (jagged wave with noise spikes)
        noise = random.randint(-6, 6)
        new_y_2 = 45 + int(24 * math.sin(rad * 2.2) + noise)
        self.osc_points_2.append(new_y_2)
        
        self.osc_canvas.delete("wave")
        # Draw tech line segments for both waves
        for idx in range(len(self.osc_points) - 1):
            x1 = idx * 6
            y1 = self.osc_points[idx]
            x2 = (idx + 1) * 6
            y2 = self.osc_points[idx + 1]
            
            # Carrier wave (Cyan)
            self.osc_canvas.create_line(x1, y1, x2, y2, fill="#042C3E", width=1, tags="wave")
            
            # Threat wave (Green)
            y1_b = self.osc_points_2[idx]
            y2_b = self.osc_points_2[idx + 1]
            self.osc_canvas.create_line(x1, y1_b, x2, y2_b, fill=self.colors["low"], width=1.5, tags="wave")

        # Update telemetry readings
        if self.radar_angle % 30 == 0:
            bw = f"BW: {random.uniform(2.2, 2.6):.1f}GHz"
            lat = f"LAT: {random.randint(8,16)}ms"
            err = f"ERR: {random.uniform(0.0, 0.02):.2f}%"
            self.osc_canvas.itemconfigure(
                self.osc_telemetry,
                text=f"{bw} // {lat} // {err}"
            )
            
        self.id_osc = self.osc_id = self.window.after(60, self.animate_oscilloscope)

    # ---------------- MATRIX RAIN BACKGROUND ----------------
    
    def close_app(self):

        if getattr(self, 'osc_id', None): self.window.after_cancel(self.osc_id)
        if getattr(self, 'matrix_id', None): self.window.after_cancel(self.matrix_id)
        if getattr(self, 'clock_id', None): self.window.after_cancel(self.clock_id)
        if getattr(self, 'radar_id', None): self.window.after_cancel(self.radar_id)
        if getattr(self, 'status_id', None): self.window.after_cancel(self.status_id)
        if getattr(self, 'osc_id', None): self.window.after_cancel(self.osc_id)
        if getattr(self, 'matrix_id', None): self.window.after_cancel(self.matrix_id)
        if getattr(self, 'clock_id', None): self.window.after_cancel(self.clock_id)
        if getattr(self, 'radar_id', None): self.window.after_cancel(self.radar_id)
        if getattr(self, 'status_id', None): self.window.after_cancel(self.status_id)
        self.window.destroy()

    # ---------------- DATA NODE NETWORK BACKGROUND (Professional SOC Theme) ----------------
    def init_nodes(self):
        self.nodes = []
        width = self.window.winfo_screenwidth()
        height = self.window.winfo_screenheight()
        
        # Create 50 subtle floating data nodes
        for _ in range(50):
            x = random.randint(0, width)
            y = random.randint(0, height)
            vx = (random.random() - 0.5) * 2
            vy = (random.random() - 0.5) * 2
            
            node_id = self.bg_canvas.create_oval(
                x, y, x+3, y+3, 
                fill=self.colors["cyan"], outline="", tags="node"
            )
            self.nodes.append({"id": node_id, "x": x, "y": y, "vx": vx, "vy": vy})
            
    def animate_nodes(self):
        if not self.window.winfo_exists(): return
        width = self.window.winfo_screenwidth()
        height = self.window.winfo_screenheight()
        
        self.bg_canvas.delete("line")
        
        # Move nodes
        for node in self.nodes:
            node["x"] += node["vx"]
            node["y"] += node["vy"]
            
            # Bounce off edges
            if node["x"] <= 0 or node["x"] >= width: node["vx"] *= -1
            if node["y"] <= 0 or node["y"] >= height: node["vy"] *= -1
                
            self.bg_canvas.coords(node["id"], node["x"], node["y"], node["x"]+3, node["y"]+3)
            
        # Draw connecting lines between close nodes (Data mapping effect)
        for i, n1 in enumerate(self.nodes):
            for j, n2 in enumerate(self.nodes[i+1:]):
                dist = math.hypot(n1["x"] - n2["x"], n1["y"] - n2["y"])
                if dist < 120:
                    alpha_hex = f"{int(255 * (1 - dist/120)):02x}"
                    # Simulate alpha with a dark blueish color (since tk doesn't support line alpha easily)
                    # For a professional look, we just use a dark slate line
                    self.bg_canvas.create_line(n1["x"]+1, n1["y"]+1, n2["x"]+1, n2["y"]+1, fill="#1E293B", tags="line")
                    
        self.bg_canvas.tag_lower("line")
        self.matrix_id = self.window.after(50, self.animate_nodes)
    
    def close_app(self):

        if getattr(self, 'osc_id', None): self.window.after_cancel(self.osc_id)
        if getattr(self, 'matrix_id', None): self.window.after_cancel(self.matrix_id)
        if getattr(self, 'clock_id', None): self.window.after_cancel(self.clock_id)
        if getattr(self, 'radar_id', None): self.window.after_cancel(self.radar_id)
        if getattr(self, 'status_id', None): self.window.after_cancel(self.status_id)
        if getattr(self, 'osc_id', None): self.window.after_cancel(self.osc_id)
        if getattr(self, 'matrix_id', None): self.window.after_cancel(self.matrix_id)
        if getattr(self, 'clock_id', None): self.window.after_cancel(self.clock_id)
        if getattr(self, 'radar_id', None): self.window.after_cancel(self.radar_id)
        if getattr(self, 'status_id', None): self.window.after_cancel(self.status_id)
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
            self.window.geometry("1200x750")
            center_x = int(self.window.winfo_screenwidth()/2 - 1200/2)
            center_y = int(self.window.winfo_screenheight()/2 - 750/2)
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


    def shutdown_dashboard(self):
        for anim_id in [getattr(self, 'id_radar', None), getattr(self, 'id_osc', None), getattr(self, 'id_matrix', None), getattr(self, 'id_clock', None)]:
            if anim_id:
                try: self.window.after_cancel(anim_id)
                except: pass
        if getattr(self, 'osc_id', None): self.window.after_cancel(self.osc_id)
        if getattr(self, 'matrix_id', None): self.window.after_cancel(self.matrix_id)
        if getattr(self, 'clock_id', None): self.window.after_cancel(self.clock_id)
        if getattr(self, 'radar_id', None): self.window.after_cancel(self.radar_id)
        if getattr(self, 'status_id', None): self.window.after_cancel(self.status_id)
        self.window.destroy()

# ================= ENTRY POINT =================# ---------------- CLOCK FUNCTION ----------------
    def update_clock(self):
        if not self.window.winfo_exists(): return
        current = time.strftime("%I:%M:%S %p")
        self.clock.config(text=current)
        self.id_clock = self.clock_id = self.window.after(1000, self.update_clock)

    # ---------------- STATUS UPDATE ----------------
    def update_status(self, text, color="lightgreen"):
        color_map = {
            "lightgreen": self.colors["low"],
            "orange": self.colors["medium"],
            "red": self.colors["high"],
            "green": self.colors["low"],
        }
        actual_fg = color_map.get(color, color)
        self.status.config(text=f"STATUS: {text.upper()}", fg=actual_fg)

    # ---------------- REFRESH METERS (Circular Gauges) ----------------
    def refresh_meters(self):
        # 1. Update text values
        self.low_gauge_canvas.itemconfigure(self.low_count_label, text=f"{self.analysis_history['LOW']:02d}")
        self.med_gauge_canvas.itemconfigure(self.med_count_label, text=f"{self.analysis_history['MEDIUM']:02d}")
        self.high_gauge_canvas.itemconfigure(self.high_count_label, text=f"{self.analysis_history['HIGH']:02d}")

        # 2. Update ring fill arc degrees based on total count
        tot = sum(self.analysis_history.values())
        if tot == 0:
            deg_low = deg_med = deg_high = 0
        else:
            deg_low = -360 * (self.analysis_history["LOW"] / tot)
            deg_med = -360 * (self.analysis_history["MEDIUM"] / tot)
            deg_high = -360 * (self.analysis_history["HIGH"] / tot)

        self.low_gauge_canvas.itemconfigure(self.low_gauge_arc, extent=deg_low or -15)
        self.med_gauge_canvas.itemconfigure(self.med_gauge_arc, extent=deg_med or -15)
        self.high_gauge_canvas.itemconfigure(self.high_gauge_arc, extent=deg_high or -15)

        # Highlight frames
        low_color = self.colors["low"] if self.analysis_history["LOW"] > 0 else self.colors["border"]
        med_color = self.colors["medium"] if self.analysis_history["MEDIUM"] > 0 else self.colors["border"]
        high_color = self.colors["high"] if self.analysis_history["HIGH"] > 0 else self.colors["border"]

        self.low_card.config(highlightbackground=low_color, highlightcolor=low_color)
        self.med_card.config(highlightbackground=med_color, highlightcolor=med_color)
        self.high_card.config(highlightbackground=high_color, highlightcolor=high_color)

    # ---------------- UPLOAD FILE ----------------
    def upload_file(self):
        self.selected_file = filedialog.askopenfilename()
        if self.selected_file:
            display_path = self.selected_file
            if len(display_path) > 50:
                display_path = display_path[:20] + "..." + display_path[-30:]
            self.target_status.config(text=f"TARGET: {display_path.upper()}")
            
            messagebox.showinfo("Success", "File Selected Successfully")
            self.update_status("File Uploaded", "lightgreen")

    # ---------------- ANALYZE FILE ----------------
    def analyze(self):

        if not self.selected_file:
            messagebox.showerror("Error", "Please select a file first")
            return

        self.update_status("Analyzing...", "orange")

        self.result_box.delete("1.0", tk.END)
        
        # Color-coded live logs with timestamps & highlighted tag categories
        ts = lambda: f"[{time.strftime('%H:%M:%S')}]"
        
        self.result_box.insert(tk.END, f"{ts()} [ INFO ] Initializing Target Scan Sequence...\n", "cyan")
        self.result_box.insert(tk.END, f"{ts()} [ SCAN ] Target: {self.selected_file}\n", "gray")

        # Progress animation
        self.progress["value"] = 0
        self.window.update()

        for i in range(101):
            time.sleep(0.01)
            self.progress["value"] = i
            self.window.update_idletasks()

        # FILE INFO
        info = analyze_file(self.selected_file)

        self.result_box.insert(tk.END, "\n=========================================\n", "gray")
        self.result_box.insert(tk.END, "               FILE INFO                 \n", "cyan")
        self.result_box.insert(tk.END, "=========================================\n", "gray")
        for k, v in info.items():
            self.result_box.insert(tk.END, f"{ts()} [ INFO ] {k:<15}", "gray")
            self.result_box.insert(tk.END, f": {v}\n", "safe" if k != "Entropy" else "warn")

        # HASHES
        self.result_box.insert(tk.END, "\n=========================================\n", "gray")
        self.result_box.insert(tk.END, "             HASH SIGNATURES             \n", "cyan")
        self.result_box.insert(tk.END, "=========================================\n", "gray")
        self.result_box.insert(tk.END, f"{ts()} [ HASH ] MD5            : {md5(self.selected_file)}\n", "gray")
        self.result_box.insert(tk.END, f"{ts()} [ HASH ] SHA1           : {sha1(self.selected_file)}\n", "gray")
        self.result_box.insert(tk.END, f"{ts()} [ HASH ] SHA256         : {sha256(self.selected_file)}\n", "gray")

        # THREAT ENGINE
        score, indicators = calculate_threat_score(self.selected_file)
        risk = risk_level(score)
        
        # Second invocation matching user logic flow
        score, indicators = calculate_threat_score(self.selected_file)
        risk = risk_level(score)

        # Keep user original state changes
        self.analysis_history[risk] += 1
        self.refresh_meters()  # Dynamic UI update

        write_log(self.username, f"{self.selected_file} | {risk}")

        # AUTO ACTION SYSTEM
        if risk == "HIGH":
            qpath = move_to_quarantine(self.selected_file)
            self.result_box.insert(tk.END, f"\n{ts()} [ ALERT] HIGH THREAT DETECTED!\n", "crit")
            self.result_box.insert(tk.END, f"{ts()} [ ISOL ] AUTOMATIC QUARANTINE ENGAGED: Moved target to sandbox.\n", "crit")
            self.result_box.insert(tk.END, f"{ts()} [ ISOL ] Quarantined Path: {qpath}\n", "gray")
            self.update_status("HIGH RISK", "red")

        elif risk == "MEDIUM":
            self.result_box.insert(tk.END, f"\n{ts()} [ WARN ] Medium risk indicators identified. Sandbox monitoring active.\n", "warn")
            self.update_status("MEDIUM RISK", "orange")

        else:
            self.result_box.insert(tk.END, f"\n{ts()} [ SAFE ] Clean file verification. Zero signatures detected.\n", "safe")
            self.update_status("SAFE FILE", "lightgreen")

        # THREAT DETAILS
        self.result_box.insert(tk.END, "\n=========================================\n", "gray")
        self.result_box.insert(tk.END, "            THREAT ANALYSIS              \n", "cyan")
        self.result_box.insert(tk.END, "=========================================\n", "gray")

        if indicators:
            for item in indicators:
                self.result_box.insert(tk.END, f"{ts()} [ FLAG ] ", "warn")
                self.result_box.insert(tk.END, f"{item}\n", "gray")
        else:
            self.result_box.insert(tk.END, f"{ts()} [ FLAG ] No suspicious indicators found.\n", "safe")

        self.result_box.insert(tk.END, f"\n{ts()} [ DATA ] Calculated Threat Score : {score} / 100\n", "cyan")
        self.result_box.insert(tk.END, f"{ts()} [ DATA ] Assigned Risk Severity : {risk}\n", "crit" if risk == "HIGH" else ("warn" if risk == "MEDIUM" else "safe"))

        # Original repeated call matching user script logic
        write_log(self.username, f"{self.selected_file} | {risk}")

        self.update_status("Analysis Completed", "lightgreen")

    # ---------------- MANUAL QUARANTINE ----------------
    def manual_quarantine(self):

        if not self.selected_file:
            messagebox.showerror("Error", "Please upload a file first.")
            return

        try:
            qpath = move_to_quarantine(self.selected_file)

            ts = lambda: f"[{time.strftime('%H:%M:%S')}]"
            self.result_box.insert(tk.END, "\n=========================================\n", "gray")
            self.result_box.insert(tk.END, "            MANUAL ISOLATION             \n", "cyan")
            self.result_box.insert(tk.END, "=========================================\n", "gray")
            self.result_box.insert(tk.END, f"{ts()} [ ISOL ] File isolated successfully.\n", "safe")
            self.result_box.insert(tk.END, f"{ts()} [ ISOL ] Target Path: {qpath}\n", "gray")

            self.update_status("File Quarantined", "red")
            messagebox.showinfo("Success", "File moved to Quarantine.")

        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ---------------- VIEW LOGS ----------------
    def view_logs(self):

        import os

        if not os.path.exists("logs/activity.log"):
            messagebox.showinfo("Logs", "No logs found.")
            return

        log_window = tk.Toplevel(self.window)
        log_window.title("ThreatVision Terminal Activity Logs")
        log_window.geometry("900x550")
        log_window.configure(bg="#080C14")

        # Styled Frame matching main theme
        main_log_frame = tk.Frame(
            log_window,
            bg="#050811",
            highlightbackground=self.colors["border"],
            highlightcolor=self.colors["border"],
            highlightthickness=1
        )
        main_log_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Place cyber corner brackets in main_log_frame
        tk.Label(main_log_frame, text="┌", font=("Consolas", 12), fg=self.colors["cyan"], bg="#050811").place(x=4, y=4)
        tk.Label(main_log_frame, text="┐", font=("Consolas", 12), fg=self.colors["cyan"], bg="#050811").place(x=844, y=4)
        tk.Label(main_log_frame, text="└", font=("Consolas", 12), fg=self.colors["cyan"], bg="#050811").place(x=4, y=494)
        tk.Label(main_log_frame, text="┘", font=("Consolas", 12), fg=self.colors["cyan"], bg="#050811").place(x=844, y=494)

        # Title bar inside TopLevel
        log_title_bar = tk.Frame(main_log_frame, bg=self.colors["panel"], height=30)
        log_title_bar.pack(fill="x", padx=2, pady=(2, 0))
        log_title_bar.pack_propagate(False)
        tk.Label(log_title_bar, text="● HISTORICAL SECURITY ACTIVITY LOGS", font=("Consolas", 9, "bold"), fg=self.colors["text_secondary"], bg=self.colors["panel"]).pack(side="left", padx=15)

        text = tk.Text(
            main_log_frame,
            bg="#050811",
            fg=self.colors["text_primary"],
            insertbackground=self.colors["cyan"],
            font=("Consolas", 10),
            relief="flat",
            bd=0,
            padx=20,
            pady=15,
            wrap="word"
        )
        text.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        scrollbar = ttk.Scrollbar(text)
        scrollbar.pack(side="right", fill="y")
        text.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=text.yview)

        # Configure color tags for activity logs
        text.tag_config("high_risk", foreground=self.colors["high"], font=("Consolas", 10, "bold"))
        text.tag_config("med_risk", foreground=self.colors["medium"], font=("Consolas", 10, "bold"))
        text.tag_config("low_risk", foreground=self.colors["low"])
        text.tag_config("info_tag", foreground=self.colors["cyan"])
        text.tag_config("timestamp", foreground=self.colors["text_secondary"])

        with open("logs/activity.log", "r", encoding="utf-8") as file:
            logs = file.readlines()

        # Parse and insert log entries with high-fidelity color coding
        for line in reversed(logs):
            if line.startswith("[") and "]" in line:
                idx = line.index("]") + 1
                ts_part = line[:idx]
                content_part = line[idx:]
                text.insert(tk.END, ts_part, "timestamp")

                if "HIGH" in content_part:
                    text.insert(tk.END, content_part, "high_risk")
                elif "MEDIUM" in content_part:
                    text.insert(tk.END, content_part, "med_risk")
                elif "LOW" in content_part or "SAFE" in content_part:
                    text.insert(tk.END, content_part, "low_risk")
                elif "Registered" in content_part or "Logged In" in content_part:
                    text.insert(tk.END, content_part, "info_tag")
                else:
                    text.insert(tk.END, content_part)
            else:
                text.insert(tk.END, line)

        text.config(state="disabled")

    # ---------------- REPORT GENERATOR ----------------
    def generate_report(self):

        if not self.selected_file:
            messagebox.showerror("Error", "Upload file first")
            return

        info = analyze_file(self.selected_file)
        score, indicators = calculate_threat_score(self.selected_file)
        risk = risk_level(score)

        pdf = create_pdf_report(
            info,
            md5(self.selected_file),
            sha1(self.selected_file),
            sha256(self.selected_file),
            score,
            risk,
            indicators
        )

        messagebox.showinfo("Success", f"Report saved successfully!\n\n{pdf}")

    # ---------------- STATISTICS (MATPLOTLIB) ----------------
    def show_statistics(self):

        labels = list(self.analysis_history.keys())
        values = list(self.analysis_history.values())

        plt.style.use("dark_background")
        fig, ax = plt.subplots(figsize=(8, 5))

        # Cyber colors
        colors = [self.colors["low"], self.colors["medium"], self.colors["high"]]

        # Textured neon cyber bars (hatch panel and cyan borders)
        bars = ax.bar(
            labels,
            values,
            color=colors,
            width=0.52,
            edgecolor=self.colors["cyan"],
            linewidth=2,
            hatch="//",
            alpha=0.85
        )

        # High-tech Cyber HUD fonts and text
        ax.set_title(
            "THREAT METRICS DISTRIBUTION // REAL-TIME FEED",
            fontsize=13,
            color=self.colors["cyan"],
            weight="bold",
            fontname="Consolas",
            pad=20
        )

        ax.set_xlabel("SEVERITY CLASSIFICATION", fontsize=10, color=self.colors["text_secondary"], fontname="Consolas", labelpad=12)
        ax.set_ylabel("UNITS SCANNED", fontsize=10, color=self.colors["text_secondary"], fontname="Consolas", labelpad=12)

        # Panel styling
        ax.set_facecolor("#101626")
        fig.patch.set_facecolor("#080C14")

        # Grid guidelines
        ax.grid(axis="y", linestyle=":", alpha=0.3, color=self.colors["cyan"])

        # Cyber borders
        for spine in ax.spines.values():
            spine.set_color(self.colors["border"])
            spine.set_linewidth(1.5)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.tick_params(colors=self.colors["text_secondary"], labelsize=9)

        # Format labels dynamically on top of bars
        for bar in bars:
            height = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                height + 0.05,
                f"[ {int(height):02d} ]",
                ha="center",
                fontsize=10,
                color=self.colors["text_primary"],
                weight="bold",
                fontname="Consolas"
            )

        plt.tight_layout()
        plt.show()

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

    # ---------------- BUTTON CYBER SETUP & ANIMATION ----------------
    def button_cyber_setup(self, button, normal_bg, accent_color):
        button.config(
            bg=normal_bg,
            fg=accent_color,
            activebackground=accent_color,
            activeforeground=self.colors["bg"]
        )
        
        button.anim_state = 0.0
        button.anim_target = 0.0
        button.anim_id = None
        
        def animate():
            diff = button.anim_target - button.anim_state
            if abs(diff) < 0.05:
                button.anim_state = button.anim_target
            else:
                button.anim_state += diff * 0.3
                
            current_bg = self._interpolate_color(normal_bg, accent_color, button.anim_state)
            current_fg = self._interpolate_color(accent_color, self.colors["bg"], button.anim_state)
            
            button.config(bg=current_bg, fg=current_fg)
            if button.anim_state != button.anim_target:
                button.anim_id = self.window.after(16, animate)
                
        def on_enter(e):
            button.anim_target = 1.0
            if button.anim_id:
                self.window.after_cancel(button.anim_id)
            animate()
            
        def on_leave(e):
            button.anim_target = 0.0
            if button.anim_id:
                self.window.after_cancel(button.anim_id)
            animate()
            
        def on_press(e):
            button.config(bg="#FFFFFF", fg=self.colors["bg"])
            
        def on_release(e):
            button.config(bg=accent_color, fg=self.colors["bg"])

        button.bind("<Enter>", on_enter)
        button.bind("<Leave>", on_leave)
        button.bind("<ButtonPress-1>", on_press)
        button.bind("<ButtonRelease-1>", on_release)


if __name__ == "__main__":
    # Test runner for standalone local preview
    app = Dashboard("SecurityOfficer")
    app.window.mainloop()