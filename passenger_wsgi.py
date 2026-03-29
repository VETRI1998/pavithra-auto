"""
passenger_wsgi.py — Hostinger Shared Hosting Entry Point
=========================================================
Hostinger uses Phusion Passenger to run Python apps.
This file is the required entry point.

HOW TO DEPLOY ON HOSTINGER:
1. Log in to hPanel → Hosting → Manage
2. Go to "Advanced" → "Python" (or "Setup Python App")
3. Set Python version to 3.8 or higher
4. Set Application root to your uploaded folder (e.g. /home/username/pavithra_auto)
5. Set Application startup file: passenger_wsgi.py
6. Set Application Entry point: application
7. Upload all files to that folder
8. Run: pip install -r requirements.txt  (via SSH or hPanel terminal)
9. Restart the app from hPanel

Your site will be live at your domain automatically.
"""

import sys
import os

# Add the app directory to Python path
APP_DIR = os.path.dirname(os.path.abspath(__file__))
if APP_DIR not in sys.path:
    sys.path.insert(0, APP_DIR)

from app import app as application

# Hostinger requires the WSGI callable to be named 'application'
