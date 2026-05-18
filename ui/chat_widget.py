import customtkinter as ctk

class ChatMessage(ctk.CTkFrame):
    def __init__(self, master, role, text, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        self.role = role
        self.text = text
        
        # Configure colors based on role
        if role == "user":
            bg_color = ("#2B2B2B", "#1F538D") # Blueish for dark mode user
            text_color = ("black", "white")
            align = "e"
        elif role == "system":
            bg_color = "transparent"
            text_color = ("gray", "gray")
            align = ""
        else: # model / jarvis
            bg_color = ("#EBEBEB", "#2B2B2B") # Dark gray for model
            text_color = ("black", "white")
            align = "w"

        self.grid_columnconfigure(0, weight=1)

        # Container frame for the bubble to allow alignment
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.grid(row=0, column=0, sticky=align, padx=20, pady=5)

        if role == "system":
            self.label = ctk.CTkLabel(
                self.container, 
                text=text, 
                text_color=text_color,
                font=ctk.CTkFont(size=12, slant="italic")
            )
            self.label.pack(padx=10, pady=5)
        else:
            self.bubble = ctk.CTkFrame(self.container, fg_color=bg_color, corner_radius=15)
            self.bubble.pack()
            
            self.label = ctk.CTkLabel(
                self.bubble, 
                text=text, 
                text_color=text_color,
                font=ctk.CTkFont(size=14),
                wraplength=400,
                justify="left" if role != "user" else "right"
            )
            self.label.pack(padx=15, pady=10)

    def append_text(self, new_text):
        """Appends text (for streaming)."""
        self.text += new_text
        self.label.configure(text=self.text)

class ChatWidget(ctk.CTkScrollableFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.grid_columnconfigure(0, weight=1)
        self.messages = []

    def add_message(self, role: str, text: str) -> ChatMessage:
        msg = ChatMessage(self, role, text)
        msg.grid(row=len(self.messages), column=0, sticky="ew", pady=2)
        self.messages.append(msg)
        self._parent_canvas.yview_moveto(1.0) # Scroll to bottom
        return msg
