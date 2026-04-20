#!/usr/bin/env python
"""Wrapper to launch Flask app with suppressed TensorFlow output"""
import os
import sys
import subprocess
import json

# Suppress TensorFlow before any imports
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
os.environ['TF_FORCE_GPU_ALLOW_GROWTH'] = 'true'

# Test initialization first with output capture
print("=" * 60)
print("TESTING SYSTEM INITIALIZATION")
print("=" * 60)

test_code = '''
import os
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
os.environ["TF_FORCE_GPU_ALLOW_GROWTH"] = "true"

import warnings
warnings.filterwarnings("ignore")

from core import SignatureVerificationSystem
system = SignatureVerificationSystem()
print("System initialized successfully")
'''

proc = subprocess.Popen(
    [sys.executable, '-c', test_code],
    stdout=subprocess.PIPE,
    stderr=subprocess.DEVNULL,
    text=True,
    cwd=os.path.dirname(os.path.abspath(__file__))
)

stdout, _ = proc.communicate()
print(stdout)

if proc.returncode != 0:
    print("[ERROR] System initialization failed!")
    sys.exit(1)

print("\n" + "=" * 60)
print("LAUNCHING FLASK APPLICATION")
print("=" * 60)

# Now launch the actual Flask app
os.execvp(sys.executable, [sys.executable, 'app.py'])
