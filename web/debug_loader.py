#!/usr/bin/env python
"""Debug Flask template loader"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
os.chdir(os.path.dirname(__file__))

from flask import Flask

template_dir = os.path.join(os.path.dirname(__file__), 'templates')
app = Flask(__name__, template_folder=template_dir)

print("Flask Debug Info:")
print(f"  Template folder: {app.template_folder}")
print(f"  Jinja environment: {app.jinja_env}")
print(f"  Template loader: {app.jinja_loader}")
print(f"  Loader searchpath: {app.jinja_loader.searchpath if hasattr(app.jinja_loader, 'searchpath') else 'N/A'}")

# Try to load the template directly
try:
    source, filename, uptodate = app.jinja_loader.get_source(app.jinja_env, 'dashboard.html')
    print(f"\n✓ Template source found:")
    print(f"  Filename: {filename}")
    print(f"  Size: {len(source)} bytes")
    print(f"  First 300 chars:\n{source[:300]}")
except Exception as e:
    print(f"\n✗ Error loading template: {e}")
