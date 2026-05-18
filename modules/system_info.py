import psutil
from services.logger import logger

class SystemInfo:
    @staticmethod
    def get_cpu_usage() -> float:
        try:
            return psutil.cpu_percent(interval=0.1)
        except Exception as e:
            logger.error(f"Error getting CPU usage: {e}")
            return 0.0

    @staticmethod
    def get_ram_usage() -> tuple:
        """Returns (percent_used, total_gb, used_gb)"""
        try:
            ram = psutil.virtual_memory()
            return (
                ram.percent,
                round(ram.total / (1024**3), 1),
                round(ram.used / (1024**3), 1)
            )
        except Exception as e:
            logger.error(f"Error getting RAM usage: {e}")
            return (0.0, 0.0, 0.0)

    @staticmethod
    def get_disk_usage() -> tuple:
        """Returns (percent_used, total_gb, free_gb)"""
        try:
            disk = psutil.disk_usage('/')
            return (
                disk.percent,
                round(disk.total / (1024**3), 1),
                round(disk.free / (1024**3), 1)
            )
        except Exception as e:
            logger.error(f"Error getting Disk usage: {e}")
            return (0.0, 0.0, 0.0)
            
    @staticmethod
    def get_battery_status() -> dict | None:
        try:
            battery = psutil.sensors_battery()
            if battery:
                return {
                    "percent": battery.percent,
                    "plugged_in": battery.power_plugged,
                    "time_left": battery.secsleft if not battery.power_plugged else -1
                }
            return None
        except Exception:
            return None

    @staticmethod
    def get_all_stats() -> str:
        """Returns a formatted string of all major stats for the AI to read."""
        cpu = SystemInfo.get_cpu_usage()
        ram_percent, ram_total, ram_used = SystemInfo.get_ram_usage()
        disk_percent, disk_total, disk_free = SystemInfo.get_disk_usage()
        
        report = f"System Report:\nCPU Usage: {cpu}%\n"
        report += f"RAM: {ram_percent}% ({ram_used}GB / {ram_total}GB)\n"
        report += f"Disk: {disk_percent}% used ({disk_free}GB free out of {disk_total}GB)\n"
        
        battery = SystemInfo.get_battery_status()
        if battery:
            plugged = "Plugged In" if battery['plugged_in'] else "On Battery"
            report += f"Battery: {battery['percent']}% ({plugged})"
            
        return report
