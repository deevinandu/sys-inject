import os
import shutil
import sys
import logging
import subprocess
from typing import List, Optional
from pathlib import Path

# Initialize module-level logger logic if needed, 
# but usually we pass logger or get it here.
# For util functions, getting a logger instance is good practice.

def get_logger() -> logging.Logger:
    return logging.getLogger("sys_inject")

def is_root() -> bool:
    """
    Checks if the current process is running with root privileges.
    
    Returns:
        bool: True if root, False otherwise.
    """
    try:
        # os.geteuid() is only available on Unix
        return os.geteuid() == 0 # type: ignore
    except AttributeError:
        # Fallback for non-Unix systems (mostly for dev/testing on Windows)
        # In a real scenario, this tool requires Linux.
        get_logger().error("os.geteuid() not available. Are you running on Linux?")
        return False

def check_root() -> None:
    """
    Validates that the script is running as root.
    Exits the program if not running as root.
    """
    logger = get_logger()
    if not is_root():
        logger.critical("Root privileges are required to run this script. Please run with sudo.")
        sys.exit(1)

def check_dependencies(required_binaries: List[str]) -> None:
    """
    Checks if the required system binaries are installed and available in PATH.

    Args:
        required_binaries (List[str]): A list of binary names to check.

    Raises:
        SystemExit: If any dependency is missing.
    """
    logger = get_logger()
    missing_binaries = []

    for binary in required_binaries:
        if shutil.which(binary) is None:
            missing_binaries.append(binary)
    
    if missing_binaries:
        logger.critical(f"Missing required dependencies: {', '.join(missing_binaries)}")
        logger.critical("Please install them and try again.")
        sys.exit(1)
    
    logger.info("All system dependencies are verified.")

def run_command(cmd: List[str], check: bool = True, capture_output: bool = True) -> subprocess.CompletedProcess:
    """
    Executes a system command using subprocess.
    
    Args:
        cmd (List[str]): The command to run as a list of strings.
        check (bool): Whether to raise CalledProcessError on failure.
        capture_output (bool): Whether to capture stdout/stderr.

    Returns:
        subprocess.CompletedProcess: The result of the command execution.
    
    Raises:
        subprocess.CalledProcessError: If the command fails and check is True.
    """
    logger = get_logger()
    logger.debug(f"Executing command: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(
            cmd,
            check=check,
            capture_output=capture_output,
            text=True
        )
        return result
    except subprocess.CalledProcessError as e:
        logger.error(f"Command failed: {' '.join(cmd)}")
        logger.error(f"Return code: {e.returncode}")
        if e.stderr:
            logger.error(f"Stderr: {e.stderr.strip()}")
        raise
