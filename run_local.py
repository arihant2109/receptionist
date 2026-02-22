#!/usr/bin/env python
"""
Quick start script for local conversation mode
"""
import sys
import os

# Add src to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.local_conversation.cli import main

if __name__ == "__main__":
    main()
