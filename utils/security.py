# security.py
# This file provides security-related utilities for the application.
# It includes functions to validate commands and prevent unsafe operations.

FORBIDDEN_COMMANDS = [
    "rm -rf",
    "shutdown",
    "reboot",
    "mkfs",
    "dd ",
]

def validate_command(cmd: str) -> bool:
    for word in FORBIDDEN_COMMANDS:
        if word in cmd:
            return False
    return True
