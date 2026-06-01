# tools/dev/git_operations.py
"""
Git operations tools for AI OS
Allows agent to perform git operations
"""

import subprocess
import os
from langchain.tools import tool
from pathlib import Path


def run_git_command(command: list, cwd: str = ".") -> tuple[bool, str]:
    """Helper function to run git commands safely"""
    try:
        result = subprocess.run(
            ["git"] + command,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode == 0:
            return True, result.stdout or "Success"
        else:
            return False, result.stderr or "Command failed"
    
    except subprocess.TimeoutExpired:
        return False, "Command timed out"
    except Exception as e:
        return False, f"Error: {str(e)}"


@tool
def git_status(directory: str = ".") -> str:
    """Get git status of a repository.
    
    Args:
        directory: Path to git repository (default: current directory)
    
    Returns:
        Git status output
    """
    success, output = run_git_command(["status"], cwd=directory)
    return output if success else f"Error: {output}"


@tool
def git_clone(repo_url: str, destination: str = "") -> str:
    """Clone a git repository.
    
    Args:
        repo_url: URL of the repository to clone
        destination: Optional destination directory
    
    Returns:
        Success or error message
    """
    command = ["clone", repo_url]
    if destination:
        command.append(destination)
    
    success, output = run_git_command(command)
    
    if success:
        return f"Successfully cloned {repo_url}"
    else:
        return f"Failed to clone: {output}"


@tool
def git_pull(directory: str = ".") -> str:
    """Pull latest changes from remote repository.
    
    Args:
        directory: Path to git repository
    
    Returns:
        Pull result
    """
    success, output = run_git_command(["pull"], cwd=directory)
    return output if success else f"Error: {output}"


@tool
def git_add(files: str, directory: str = ".") -> str:
    """Stage files for commit.
    
    Args:
        files: Files to add (use '.' for all files)
        directory: Path to git repository
    
    Returns:
        Success or error message
    """
    success, output = run_git_command(["add", files], cwd=directory)
    
    if success:
        return f"Successfully staged: {files}"
    else:
        return f"Error: {output}"


@tool
def git_commit(message: str, directory: str = ".") -> str:
    """Commit staged changes.
    
    Args:
        message: Commit message
        directory: Path to git repository
    
    Returns:
        Commit result
    """
    success, output = run_git_command(["commit", "-m", message], cwd=directory)
    return output if success else f"Error: {output}"


@tool
def git_push(directory: str = ".") -> str:
    """Push commits to remote repository.
    
    Args:
        directory: Path to git repository
    
    Returns:
        Push result
    """
    success, output = run_git_command(["push"], cwd=directory)
    return output if success else f"Error: {output}"


@tool
def git_branch_list(directory: str = ".") -> str:
    """List all branches.
    
    Args:
        directory: Path to git repository
    
    Returns:
        List of branches
    """
    success, output = run_git_command(["branch", "-a"], cwd=directory)
    return output if success else f"Error: {output}"


@tool
def git_checkout(branch: str, directory: str = ".") -> str:
    """Checkout a branch.
    
    Args:
        branch: Branch name to checkout
        directory: Path to git repository
    
    Returns:
        Checkout result
    """
    success, output = run_git_command(["checkout", branch], cwd=directory)
    return output if success else f"Error: {output}"


@tool
def git_log(count: int = 10, directory: str = ".") -> str:
    """Show commit history.
    
    Args:
        count: Number of commits to show
        directory: Path to git repository
    
    Returns:
        Commit history
    """
    success, output = run_git_command(
        ["log", f"-{count}", "--oneline", "--decorate"],
        cwd=directory
    )
    return output if success else f"Error: {output}"


@tool
def git_diff(directory: str = ".") -> str:
    """Show changes in working directory.
    
    Args:
        directory: Path to git repository
    
    Returns:
        Diff output
    """
    success, output = run_git_command(["diff"], cwd=directory)
    return output if success else f"Error: {output}"
