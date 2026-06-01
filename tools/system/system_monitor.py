# tools/system/system_monitor.py
"""
System monitoring tools for AI OS
Monitor CPU, memory, disk, and network usage
"""

import psutil
import platform
from langchain.tools import tool
from datetime import datetime


@tool
def get_system_info() -> str:
    """Get general system information.
    
    Returns:
        System information including OS, CPU, memory
    """
    try:
        uname = platform.uname()
        boot_time = datetime.fromtimestamp(psutil.boot_time())
        
        info = f"""System Information:

OS: {uname.system} {uname.release}
Machine: {uname.machine}
Processor: {uname.processor}
Boot Time: {boot_time.strftime('%Y-%m-%d %H:%M:%S')}
Uptime: {datetime.now() - boot_time}
"""
        return info
    
    except Exception as e:
        return f"Error getting system info: {str(e)}"


@tool
def get_cpu_usage() -> str:
    """Get current CPU usage statistics.
    
    Returns:
        CPU usage information
    """
    try:
        cpu_percent = psutil.cpu_percent(interval=1, percpu=True)
        cpu_freq = psutil.cpu_freq()
        cpu_count = psutil.cpu_count()
        
        result = f"""CPU Usage:

Physical Cores: {psutil.cpu_count(logical=False)}
Total Cores: {cpu_count}
Current Frequency: {cpu_freq.current:.2f} MHz
Max Frequency: {cpu_freq.max:.2f} MHz

Overall CPU Usage: {psutil.cpu_percent(interval=1)}%

Per-Core Usage:
"""
        for i, percent in enumerate(cpu_percent):
            result += f"  Core {i}: {percent}%\n"
        
        return result
    
    except Exception as e:
        return f"Error getting CPU usage: {str(e)}"


@tool
def get_memory_usage() -> str:
    """Get current memory usage statistics.
    
    Returns:
        Memory usage information
    """
    try:
        mem = psutil.virtual_memory()
        swap = psutil.swap_memory()
        
        result = f"""Memory Usage:

RAM:
  Total: {mem.total / (1024**3):.2f} GB
  Available: {mem.available / (1024**3):.2f} GB
  Used: {mem.used / (1024**3):.2f} GB
  Percentage: {mem.percent}%

Swap:
  Total: {swap.total / (1024**3):.2f} GB
  Used: {swap.used / (1024**3):.2f} GB
  Free: {swap.free / (1024**3):.2f} GB
  Percentage: {swap.percent}%
"""
        return result
    
    except Exception as e:
        return f"Error getting memory usage: {str(e)}"


@tool
def get_disk_usage() -> str:
    """Get disk usage for all mounted partitions.
    
    Returns:
        Disk usage information
    """
    try:
        result = "Disk Usage:\n\n"
        
        partitions = psutil.disk_partitions()
        for partition in partitions:
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                result += f"Device: {partition.device}\n"
                result += f"  Mountpoint: {partition.mountpoint}\n"
                result += f"  File System: {partition.fstype}\n"
                result += f"  Total: {usage.total / (1024**3):.2f} GB\n"
                result += f"  Used: {usage.used / (1024**3):.2f} GB\n"
                result += f"  Free: {usage.free / (1024**3):.2f} GB\n"
                result += f"  Percentage: {usage.percent}%\n\n"
            except PermissionError:
                continue
        
        return result
    
    except Exception as e:
        return f"Error getting disk usage: {str(e)}"


@tool
def get_network_stats() -> str:
    """Get network statistics.
    
    Returns:
        Network usage information
    """
    try:
        net_io = psutil.net_io_counters()
        
        result = f"""Network Statistics:

Bytes Sent: {net_io.bytes_sent / (1024**2):.2f} MB
Bytes Received: {net_io.bytes_recv / (1024**2):.2f} MB
Packets Sent: {net_io.packets_sent}
Packets Received: {net_io.packets_recv}
Errors In: {net_io.errin}
Errors Out: {net_io.errout}
Drops In: {net_io.dropin}
Drops Out: {net_io.dropout}
"""
        
        # Network interfaces
        result += "\nNetwork Interfaces:\n"
        addrs = psutil.net_if_addrs()
        for interface, addr_list in addrs.items():
            result += f"\n{interface}:\n"
            for addr in addr_list:
                result += f"  {addr.family.name}: {addr.address}\n"
        
        return result
    
    except Exception as e:
        return f"Error getting network stats: {str(e)}"


@tool
def get_system_health() -> str:
    """Get overall system health summary.
    
    Returns:
        System health summary with warnings
    """
    try:
        cpu = psutil.cpu_percent(interval=1)
        mem = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        result = "System Health Summary:\n\n"
        
        # CPU Health
        if cpu < 50:
            result += f"✅ CPU: Healthy ({cpu}%)\n"
        elif cpu < 80:
            result += f"⚠️  CPU: Moderate load ({cpu}%)\n"
        else:
            result += f"🔴 CPU: High load ({cpu}%)\n"
        
        # Memory Health
        if mem.percent < 70:
            result += f"✅ Memory: Healthy ({mem.percent}%)\n"
        elif mem.percent < 90:
            result += f"⚠️  Memory: Moderate usage ({mem.percent}%)\n"
        else:
            result += f"🔴 Memory: High usage ({mem.percent}%)\n"
        
        # Disk Health
        if disk.percent < 80:
            result += f"✅ Disk: Healthy ({disk.percent}%)\n"
        elif disk.percent < 95:
            result += f"⚠️  Disk: Running low ({disk.percent}%)\n"
        else:
            result += f"🔴 Disk: Critical ({disk.percent}%)\n"
        
        # Recommendations
        result += "\nRecommendations:\n"
        if cpu > 80:
            result += "- Consider closing resource-intensive applications\n"
        if mem.percent > 90:
            result += "- Free up memory by closing unused applications\n"
        if disk.percent > 95:
            result += "- Clean up disk space immediately\n"
        
        if cpu < 50 and mem.percent < 70 and disk.percent < 80:
            result += "- System is running optimally\n"
        
        return result
    
    except Exception as e:
        return f"Error checking system health: {str(e)}"
