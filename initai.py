#!/usr/bin/env python3
"""Portable InitAI CLI entrypoint."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'.codex'/'ai_space'/'engine'))
from cli import main
if __name__=='__main__': main()
