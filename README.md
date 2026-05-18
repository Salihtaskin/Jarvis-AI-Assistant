# Jarvis AI Assistant

A modern, desktop-based AI assistant powered by the Gemini API, featuring voice interaction, a sleek dark-mode UI, and modular tools for system control.

## Features
- **Modern UI**: Built with CustomTkinter for a sleek, responsive, and hardware-accelerated dark mode interface.
- **AI Chat**: Powered by Google's Gemini API for highly capable conversational abilities.
- **Voice Capabilities**: Offline Speech-to-Text (STT) and Text-to-Speech (TTS) using `SpeechRecognition` and `pyttsx3`.
- **Modular Tools**:
  - Open Weather Map integration
  - System Resource Monitoring (CPU, RAM, Disk)
  - Application & Website Launcher
  - System Media Controls (Spotify / local audio)
- **Local Memory**: SQLite database to remember conversation history.
- **Intelligent Routing**: Automatically determines if a request is just a chat message or a system command.

## Prerequisites
- Python 3.11+
- Windows or Linux
- Microphone and Speakers

## Installation

1. **Clone or Download the Repository**

2. **Create a Virtual Environment (Optional but Recommended)**
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On Linux:
   source venv/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```
   *(Note: Installing `pyaudio` on Linux might require `sudo apt-get install python3-pyaudio portaudio19-dev`)*

4. **Configuration**
   Copy the `.env.example` file to `.env`:
   ```bash
   cp .env.example .env
   ```
   Open the `.env` file and add your API keys:
   - `GEMINI_API_KEY`: Get this from Google AI Studio.
   - `WEATHER_API_KEY`: Get this from OpenWeatherMap.

## Usage

Run the main application script:
```bash
python main.py
```

## Troubleshooting
- **Missing API Key**: If the application opens but features don't work, verify your API keys in the settings or `.env` file.
- **Microphone Not Detected**: Ensure your default system microphone is properly configured and unmuted.
