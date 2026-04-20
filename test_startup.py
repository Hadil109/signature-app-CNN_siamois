#!/usr/bin/env python
"""Test script to initialize system with output suppression"""
import os
import sys
import subprocess

# Use subprocess to redirect at OS level
code = """
import os
import sys
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
os.environ['TF_FORCE_GPU_ALLOW_GROWTH'] = 'true'

import warnings
warnings.filterwarnings('ignore')

try:
    print('Testing system initialization...')
    from core import SignatureVerificationSystem
    print('Creating system...')
    system = SignatureVerificationSystem()
    print('SUCCESS: System initialized!')
    sys.exit(0)
except Exception as e:
    print(f'FAILED: {e}')
    import traceback
    traceback.print_exc()
    sys.exit(1)
"""

# Run with redirected output
proc = subprocess.Popen(
    [sys.executable, '-c', code],
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True,
    cwd=os.getcwd()
)

stdout, stderr = proc.communicate()
print(stdout)
if stderr:
    print("STDERR:", stderr)

sys.exit(proc.returncode)
