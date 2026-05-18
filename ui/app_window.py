import customtkinter as ctk
import threading
import time
from ui.sidebar import Sidebar
from ui.chat_widget import ChatWidget
from core.engine import AssistantEngine
from modules.system_info import SystemInfo

class AppWindow(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Jarvis AI Assistant")
        self.geometry("1000x700")
        self.minsize(800, 600)

        # Configure grid layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- Sidebar ---
        self.sidebar = Sidebar(self, voice_callback=self.on_voice_command)
        self.sidebar.grid(row=0, column=0, sticky="nsew")

        # --- Main Chat Area ---
        self.main_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.main_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(0, weight=1)

        # Chat Widget
        self.chat_widget = ChatWidget(self.main_frame)
        self.chat_widget.grid(row=0, column=0, sticky="nsew", pady=(0, 20))

        # Input Area
        self.input_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.input_frame.grid(row=1, column=0, sticky="ew")
        self.input_frame.grid_columnconfigure(0, weight=1)

        self.entry = ctk.CTkEntry(
            self.input_frame, 
            placeholder_text="Type a message or command...",
            height=40,
            font=ctk.CTkFont(size=14)
        )
        self.entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.entry.bind("<Return>", self.on_enter_pressed)

        self.send_btn = ctk.CTkButton(
            self.input_frame, 
            text="Send", 
            width=80, 
            height=40,
            command=self.on_send_clicked
        )
        self.send_btn.grid(row=0, column=1)

        # --- Initialization ---
        self.current_stream_msg = None
        self.engine = AssistantEngine(ui_callback_func=self.update_chat_ui)

        # Initial Greeting
        self.chat_widget.add_message("system", "Jarvis initialized. Ready for commands.")
        
        # Start system monitor thread
        self.monitor_running = True
        threading.Thread(target=self._monitor_system, daemon=True).start()

    def update_chat_ui(self, role: str, text: str, is_final: bool):
        """Thread-safe UI update. Called by Engine."""
        def _update():
            if not is_final:
                # Streaming
                if self.current_stream_msg is None:
                    self.current_stream_msg = self.chat_widget.add_message(role, text)
                else:
                    self.current_stream_msg.append_text(text)
            else:
                # Final message
                if self.current_stream_msg is not None:
                    # Stream finished
                    self.current_stream_msg = None
                else:
                    # Instant message (not streamed)
                    self.chat_widget.add_message(role, text)
                
                # Reset status if system was listening
                if role == "system" and "Listening" not in text:
                    self.sidebar.set_status("Online", "#2ecc71")
                    
        # Schedule on main thread
        self.after(0, _update)

    def on_send_clicked(self):
        text = self.entry.get()
        if text.strip():
            self.entry.delete(0, "end")
            self.engine.process_input(text)

    def on_enter_pressed(self, event):
        self.on_send_clicked()

    def on_voice_command(self):
        self.sidebar.set_status("Listening...", "#e74c3c")
        self.engine.listen_and_process()

    def _monitor_system(self):
        """Updates sidebar system stats every 2 seconds."""
        while self.monitor_running:
            cpu = SystemInfo.get_cpu_usage()
            ram = SystemInfo.get_ram_usage()[0]
            # Update safely on main thread
            self.after(0, lambda: self.sidebar.update_system_stats(cpu, ram))
            time.sleep(2)

    def destroy(self):
        self.monitor_running = False
        super().destroy()
