import os
import subprocess
import platform
from services.logger import logger

class AppLauncher:
    @staticmethod
    def open_application(app_name: str) -> str:
        """Attempts to open an application based on the OS."""
        system = platform.system().lower()
        app_name_lower = app_name.lower()
        
        try:
            if system == "windows":
                # On Windows, we can use 'start' to try and launch registered apps by name
                # or common paths if known. Simple approach: use `start` shell command
                subprocess.Popen(f'start "" "{app_name}"', shell=True)
                return f"Attempting to launch {app_name}."
            elif system == "linux":
                # Try launching via nohup
                subprocess.Popen(f'nohup {app_name_lower} >/dev/null 2>&1 &', shell=True)
                return f"Attempting to launch {app_name}."
            elif system == "darwin": # macOS
                subprocess.Popen(f'open -a "{app_name}"', shell=True)
                return f"Attempting to launch {app_name}."
            else:
                return f"Unsupported operating system for app launching: {system}"
        except Exception as e:
            logger.error(f"Failed to launch {app_name}: {e}")
            return f"I encountered an error while trying to launch {app_name}."

    @staticmethod
    def open_folder(folder_path: str) -> str:
        """Opens a directory in the default file explorer."""
        system = platform.system().lower()
        
        # Translate common folder names to actual paths
        expanded_path = folder_path
        if folder_path.lower() == "downloads":
            expanded_path = os.path.join(os.path.expanduser('~'), 'Downloads')
        elif folder_path.lower() == "documents":
            expanded_path = os.path.join(os.path.expanduser('~'), 'Documents')
        elif folder_path.lower() in ["home", "user"]:
            expanded_path = os.path.expanduser('~')
            
        if not os.path.exists(expanded_path):
            # If not a literal path or known special, try fallback mapping just in case
            return f"I couldn't find the folder: {folder_path}"

        try:
            if system == "windows":
                os.startfile(expanded_path)
            elif system == "darwin":
                subprocess.Popen(["open", expanded_path])
            else:
                subprocess.Popen(["xdg-open", expanded_path])
            return f"Opened folder: {folder_path}"
        except Exception as e:
            logger.error(f"Failed to open folder {folder_path}: {e}")
            return f"I couldn't open the folder {folder_path}."
