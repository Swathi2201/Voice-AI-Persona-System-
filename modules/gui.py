import customtkinter as ctk
import threading
import asyncio
import time
import os
import json
from PIL import Image
from .calibrator import Calibrator
from .adjuster import Adjuster
from .tester import Tester

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("AI Persona Studio")
        self.geometry("900x650")
        
        # Modules
        self.calibrator = Calibrator()
        self.adjuster = Adjuster()
        self.tester = None
        
        # UI State
        self.is_running = False
        
        # Layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar
        self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar_label = ctk.CTkLabel(self.sidebar, text="PERSONA PLEX", font=ctk.CTkFont(size=20, weight="bold"))
        self.sidebar_label.grid(row=0, column=0, padx=20, pady=(20, 10))
        
        self.btn_setup = ctk.CTkButton(self.sidebar, text="1. Run Setup", command=self.run_setup)
        self.btn_setup.grid(row=1, column=0, padx=20, pady=10)
        
        self.btn_calibrate = ctk.CTkButton(self.sidebar, text="2. Calibrate Voice", command=self.run_calibrate)
        self.btn_calibrate.grid(row=2, column=0, padx=20, pady=10)
        
        self.btn_test = ctk.CTkButton(self.sidebar, text="3. Start Conversation", fg_color="green", command=self.toggle_test)
        self.btn_test.grid(row=3, column=0, padx=20, pady=10)

        # Main Content
        self.main_content = ctk.CTkFrame(self, corner_radius=10)
        self.main_content.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        self.main_content.grid_columnconfigure(0, weight=1)
        self.main_content.grid_rowconfigure(2, weight=1)

        # Header Info
        self.header_label = ctk.CTkLabel(self.main_content, text="Ready to Speak", font=ctk.CTkFont(size=24, weight="bold"))
        self.header_label.grid(row=0, column=0, padx=20, pady=(20, 0))

        # Status Visualizer (Pulse Simulation)
        self.viz_frame = ctk.CTkFrame(self.main_content, height=100, fg_color="transparent")
        self.viz_frame.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        self.viz_canvas = ctk.CTkCanvas(self.viz_frame, height=50, bg="#2b2b2b", highlightthickness=0)
        self.viz_canvas.pack(fill="both", expand=True)

        # Interaction Log
        self.log_textbox = ctk.CTkTextbox(self.main_content, font=ctk.CTkFont(size=13))
        self.log_textbox.grid(row=2, column=0, padx=20, pady=20, sticky="nsew")
        
        # Controls Frame (Bottom)
        self.controls_frame = ctk.CTkFrame(self.main_content, height=150)
        self.controls_frame.grid(row=3, column=0, padx=20, pady=20, sticky="ew")
        
        self.lbl_speed = ctk.CTkLabel(self.controls_frame, text="AI Speaking Speed")
        self.lbl_speed.grid(row=0, column=0, padx=20, pady=(10, 0))
        self.slider_speed = ctk.CTkSlider(self.controls_frame, from_=0.5, to=1.5, number_of_steps=20)
        self.slider_speed.set(1.0)
        self.slider_speed.grid(row=1, column=0, padx=20, pady=10)

    def log(self, text):
        self.log_textbox.insert("end", f"{text}\n")
        self.log_textbox.see("end")

    def run_setup(self):
        from .setup_utils import setup_resources
        threading.Thread(target=setup_resources).start()
        self.log("System setup started...")

    def run_calibrate(self):
        def _calibrate():
            self.log("Recording for 5 seconds...")
            self.calibrator.calibrate("gui_profile")
            self.log("Calibration successful.")
        threading.Thread(target=_calibrate).start()

    def toggle_test(self):
        if not self.is_running:
            self.is_running = True
            self.btn_test.configure(text="Stop Conversation", fg_color="red")
            self.header_label.configure(text="Listening...", text_color="green")
            
            # Load config and start tester
            config = self.adjuster.generate_config("gui_profile", "professional")
            config.voice_speed = self.slider_speed.get()
            
            self.tester = Tester(config)
            # Override print for the tester to log to GUI
            import builtins
            original_print = builtins.print
            def gui_print(*args, **kwargs):
                self.log(" ".join(map(str, args)))
                original_print(*args, **kwargs)
            # This is a hack for the prototype
            
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            threading.Thread(target=lambda: loop.run_until_complete(self.tester.start())).start()
        else:
            self.is_running = False
            self.btn_test.configure(text="Start Conversation", fg_color="green")
            self.header_label.configure(text="Ready to Speak", text_color="white")
            if self.tester:
                self.tester.is_running = False

def start_gui():
    app = App()
    app.mainloop()
