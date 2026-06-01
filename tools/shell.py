import subprocess
from langchain.tools import tool
from utils.security import validate_command

# This tool allows the agent to execute shell commands securely.
# It validates the command for security before execution.

@tool
def shell(command: str):
    """Execute safe shell command"""
    if not validate_command(command):
        return "Command blocked for security."

    result = subprocess.run(command, shell=True, capture_output=True, text=True)
    return result.stdout or result.stderr
