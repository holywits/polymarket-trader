#!/usr/bin/env python
"""Test if Flask can find and render the dashboard template"""

import os
import sys

# Add parent to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Flask, render_template

template_dir = os.path.join(os.path.dirname(__file__), 'templates')
print(f"Template dir: {template_dir}")
print(f"Exists: {os.path.exists(template_dir)}")
print(f"Files: {os.listdir(template_dir)}")

app = Flask(__name__, template_folder=template_dir)

with app.test_request_context():
    try:
        html = render_template('dashboard.html', 
                              portfolio={'initial_capital': 100000, 'current_cash': 100000, 'total_portfolio_value': 100000, 'total_return_percent': 0, 'open_positions': 0, 'total_trades': 0},
                              trades=[],
                              settings={},
                              _scheduler_running=False,
                              last_run=None)
        print(f"\n✓ Template rendered successfully ({len(html)} bytes)")
        print(f"\nFirst 500 chars:")
        print(html[:500])
        
        # Check for key indicators
        if '<link rel="stylesheet"' in html and 'style.css' in html:
            print("\n✓ CSS link found in template")
        else:
            print("\n✗ CSS link NOT found - template might be wrong")
            
        if '<div class="container">' in html:
            print("✓ New template structure found (container div)")
        else:
            print("✗ Old template structure (no container div)")
            
    except Exception as e:
        print(f"\n✗ Error rendering template: {e}")
        import traceback
        traceback.print_exc()
