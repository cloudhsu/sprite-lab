"""Compatibility entry: refresh the unified reader; preserve owner TXT and PNG bytes.
Historical package/review receipts remain unchanged. See docs/migrations/MLAB-002.
"""
from pathlib import Path
import json
import sys
ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'tools'))
from devlog_series import sync

def package():
    return sync(ROOT)

def main():
    print(json.dumps(package(), ensure_ascii=False))

if __name__ == '__main__':
    main()
