#!/usr/bin/env python
"""Wrapper to launch Flask app properly"""
import os
import sys

# Set environment variables BEFORE any imports
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
os.environ['TF_FORCE_GPU_ALLOW_GROWTH'] = 'true'

# Suppress Python warnings
import warnings
warnings.filterwarnings('ignore')

# Now run the app
if __name__ == '__main__':
    import app as app_module
