#!/usr/bin/env python3
"""
sys_inject: A CLI tool to provision raw Linux disk images.

This tool mounts disk images via loopback devices and performs injection
of configuration files (SSH keys, network configs) without booting the hardware.

Usage:
    sudo python3 src/main.py [options]
"""

import sys
import argparse
import logging
from pathlib import Path

# Add the src directory to sys.path to ensure local imports serve correctly
# if running directly from src/main.py or from root
current_dir = Path(__file__).resolve().parent
if str(current_dir) not in sys.path:
    sys.path.insert(0, str(current_dir))

# Adjust parent path for imports if running from src/
parent_dir = current_dir.parent
if str(parent_dir) not in sys.path:
    sys.path.append(str(parent_dir))

try:
    from src.logger import setup_logger
    from src.utils import check_root, check_dependencies
except ImportError:
    # Fallback to local imports if src package is not resolved (e.g. running inside src without package context)
    try:
        from logger import setup_logger
        from utils import check_root, check_dependencies
    except ImportError as e:
        print(f"Critical Error: Failed to import modules. {e}")
        sys.exit(1)

def parse_args() -> argparse.Namespace:
    """
    Parses command-line arguments.

    Returns:
        argparse.Namespace: Parsed arguments.
    """
    parser = argparse.ArgumentParser(
        description="Provision raw Linux disk images by injecting configuration.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    
    parser.add_argument(
        "--image",
        type=Path,
        help="Path to the raw disk image (.img) to provision.",
        required=False  # Not strictly required for the skeleton run check
    )

    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose logging."
    )

    return parser.parse_args()

def main() -> None:
    """
    Main entry point for the sys_inject CLI tool.
    Performs initial system verification and setup.
    """
    args = parse_args()

    # Configure Logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logger = setup_logger(level=log_level)
    
    logger.info("Starting sys_inject...")

    # 1. Root verification
    try:
        check_root()
    except Exception as e:
        # Fallback catcher if check_root fails unexpectedly
        logger.critical(f"Root check failed with error: {e}")
        sys.exit(1)
        
    # 2. Dependency verification
    required_bins = ['losetup', 'mount', 'umount', 'parted']
    logger.info("Verifying system dependencies...")
    check_dependencies(required_bins)

    logger.info("System verification passed.")
    
    # Logic placeholder
    if args.image:
        logger.info(f"Target image: {args.image}")
        # Future mounting logic here
    else:
        logger.warning("No image provided. Use --image to specify a disk image.")

if __name__ == "__main__":
    main()
