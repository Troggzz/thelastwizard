"""Dùng trực tiếp gói cục bộ mà không cần cài vào Python chung."""
import sys
from pathlib import Path
root = str(Path(__file__).resolve().parent / 'gesture-kit')
if root not in sys.path:
    sys.path.insert(0, root)
