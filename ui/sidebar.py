import customtkinter as ctk

class Sidebar(ctk.CTkFrame):
    def __init__(self, master, voice_callback, **kwargs):
        super().__init__(master, corner_radius=0, **kwargs)
        self.voice_callback = voice_callback

        self.grid_rowconfigure(4, weight=1) # Spacer

        # Logo / Title
        self.logo_label = ctk.CTkLabel(
            self, text="JARVIS AI", font=ctk.CTkFont(size=20, weight="bold")
        )
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        # Voice Button
        self.voice_btn = ctk.CTkButton(
            self, text="🎙️ Voice Command", command=self.voice_callback
        )
        self.voice_btn.grid(row=1, column=0, padx=20, pady=10)

        # Status indicator
        self.status_label = ctk.CTkLabel(
            self, text="Status: Online", text_color="#2ecc71"
        )
        self.status_label.grid(row=2, column=0, padx=20, pady=10)

        # System Monitor Widget (Placeholder/Simple)
        self.sys_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.sys_frame.grid(row=3, column=0, padx=20, pady=20, sticky="ew")
        
        self.cpu_label = ctk.CTkLabel(self.sys_frame, text="CPU: --%")
        self.cpu_label.pack(anchor="w")
        
        self.ram_label = ctk.CTkLabel(self.sys_frame, text="RAM: --%")
        self.ram_label.pack(anchor="w")

    def update_system_stats(self, cpu, ram):
        self.cpu_label.configure(text=f"CPU: {cpu}%")
        self.ram_label.configure(text=f"RAM: {ram}%")
        
    def set_status(self, text, color="#2ecc71"):
        self.status_label.configure(text=f"Status: {text}", text_color=color)
