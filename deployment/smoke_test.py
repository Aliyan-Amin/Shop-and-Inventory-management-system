"""After every deployment: python deployment/smoke_test.py https://your-site/  (exit 0 = healthy)."""
import sys, urllib.request
url = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:5000").rstrip("/")
try:
    with urllib.request.urlopen(url + "/health", timeout=10) as r:
        body = r.read().decode()
    if r.status != 200 or body != "ok":
        raise SystemExit(f"UNHEALTHY: {r.status} {body}")
except OSError as error:
    raise SystemExit(f"UNREACHABLE: {error}")
print("Healthy:", url)
