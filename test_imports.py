#!/usr/bin/env python3
"""
Simple test for imports
"""

print("Testing imports...")

try:
    import os
    print("✅ os imported")
except Exception as e:
    print(f"❌ os failed: {e}")

try:
    import logging
    print("✅ logging imported")
except Exception as e:
    print(f"❌ logging failed: {e}")

try:
    import json
    print("✅ json imported")
except Exception as e:
    print(f"❌ json failed: {e}")

try:
    from datetime import datetime
    print("✅ datetime imported")
except Exception as e:
    print(f"❌ datetime failed: {e}")

try:
    from pathlib import Path
    print("✅ pathlib imported")
except Exception as e:
    print(f"❌ pathlib failed: {e}")

try:
    from flask import Flask, request, jsonify, render_template, session, redirect, url_for
    print("✅ Flask imported")
except Exception as e:
    print(f"❌ Flask failed: {e}")

try:
    from flask_cors import CORS
    print("✅ Flask-CORS imported")
except Exception as e:
    print(f"❌ Flask-CORS failed: {e}")

try:
    import firebase_admin
    from firebase_admin import credentials, firestore, storage
    print("✅ Firebase imported")
except Exception as e:
    print(f"❌ Firebase failed: {e}")

print("\n🎯 All imports tested!")
