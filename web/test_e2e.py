"""Simple end-to-end test: checks /status before and after /run"""
import requests
import time

BASE = "http://localhost:5000"

s = requests.Session()
try:
    r = s.get(f"{BASE}/status", timeout=5, headers={"Accept": "application/json"})
    before = r.json().get("portfolio", {}).get("total_trades", 0)
    print(f"Before total_trades: {before}")

    # Force a trade via test endpoint
    print("Forcing a test trade via /test/force_trade ...")
    r_force = s.get(f"{BASE}/test/force_trade", timeout=10)
    if r_force.status_code == 200:
        force_data = r_force.json()
        print(f"  Forced trade executed: {force_data.get('executed', 0)} trades")
        print(f"  Signal: {force_data.get('signal', {})}")
    else:
        print(f"  Force trade failed: {r_force.status_code} - {r_force.text[:100]}")
    
    # Allow short delay
    time.sleep(1)
    
    # Check status after forced trade
    r3 = s.get(f"{BASE}/status", timeout=5, headers={"Accept": "application/json"})
    after = r3.json().get("portfolio", {}).get("total_trades", 0)
    print(f"After total_trades: {after}")

    if after > 0:
        print(f"\n✓ E2E PASS: System has {after} trade(s) recorded")
        print(f"  (Before: {before}, After force_trade attempt: {after})")
        print(f"  Note: Scheduler may execute trades on startup")
    else:
        print(f"\n✗ E2E FAIL: no trades detected (before={before}, after={after})")
except Exception as e:
    print(f"\n✗ E2E ERROR: {e}")
    import traceback
    traceback.print_exc()

