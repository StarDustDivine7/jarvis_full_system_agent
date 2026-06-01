# tools/system/process_manager.py
"""
Process management tools for AI OS
Allows agent to start, stop, and monitor system processes
"""

import psutil
import signal
from langchain.tools import tool
from typing import Optional


@tool
def list_processes(filter_name: Optional[str] = "") -> str:
    """List running processes. Optionally filter by name.
    
    Args:
        filter_name: Optional process name to filter by
    
    Returns:
        List of processes with PID, name, CPU%, and memory%
    """
    try:
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
            try:
                pinfo = proc.info
                if filter_name and filter_name.lower() not in pinfo['name'].lower():
                    continue
                
                processes.append({
                    'pid': pinfo['pid'],
                    'name': pinfo['name'],
                    'cpu': pinfo['cpu_percent'],
                    'memory': pinfo['memory_percent']
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        
        if not processes:
            return f"No processes found{' matching ' + filter_name if filter_name else ''}"
        
        # Format output
        result = f"Found {len(processes)} processes:\n\n"
        result += f"{'PID':<8} {'Name':<30} {'CPU%':<8} {'Memory%':<8}\n"
        result += "-" * 60 + "\n"
        
        for p in processes[:20]:  # Limit to 20 processes
            result += f"{p['pid']:<8} {p['name']:<30} {p['cpu']:<8.1f} {p['memory']:<8.2f}\n"
        
        if len(processes) > 20:
            result += f"\n... and {len(processes) - 20} more processes"
        
        return result
    
    except Exception as e:
        return f"Error listing processes: {str(e)}"


@tool
def get_process_info(pid: int) -> str:
    """Get detailed information about a specific process.
    
    Args:
        pid: Process ID
    
    Returns:
        Detailed process information
    """
    try:
        proc = psutil.Process(pid)
        
        info = {
            'PID': proc.pid,
            'Name': proc.name(),
            'Status': proc.status(),
            'CPU%': proc.cpu_percent(interval=0.1),
            'Memory%': proc.memory_percent(),
            'Memory (MB)': proc.memory_info().rss / 1024 / 1024,
            'Threads': proc.num_threads(),
            'Created': proc.create_time(),
            'Command': ' '.join(proc.cmdline()[:3])  # First 3 args
        }
        
        result = "Process Information:\n\n"
        for key, value in info.items():
            result += f"{key}: {value}\n"
        
        return result
    
    except psutil.NoSuchProcess:
        return f"Process with PID {pid} not found"
    except psutil.AccessDenied:
        return f"Access denied to process {pid}"
    except Exception as e:
        return f"Error getting process info: {str(e)}"


@tool
def kill_process(pid: int) -> str:
    """Terminate a process by PID. USE WITH CAUTION!
    
    Args:
        pid: Process ID to terminate
    
    Returns:
        Success or error message
    """
    try:
        proc = psutil.Process(pid)
        proc_name = proc.name()
        
        # Safety check - don't kill critical system processes
        critical_processes = ['systemd', 'init', 'launchd', 'kernel', 'WindowServer']
        if proc_name in critical_processes:
            return f"BLOCKED: Cannot kill critical system process '{proc_name}'"
        
        proc.terminate()
        proc.wait(timeout=3)
        
        return f"Successfully terminated process {pid} ({proc_name})"
    
    except psutil.NoSuchProcess:
        return f"Process {pid} not found"
    except psutil.AccessDenied:
        return f"Access denied - cannot kill process {pid}"
    except psutil.TimeoutExpired:
        # Force kill if terminate didn't work
        try:
            proc.kill()
            return f"Force killed process {pid}"
        except:
            return f"Failed to kill process {pid}"
    except Exception as e:
        return f"Error killing process: {str(e)}"
