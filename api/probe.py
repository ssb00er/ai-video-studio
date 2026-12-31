import re, time, urllib.request
from urllib.parse import urljoin
from prometheus_client import Gauge, start_http_server

SITE = "http://api:8000/"
OK = Gauge("frontend_ok", "1 if the frontend's API address works")
start_http_server(9100)

while True:
    try:
        cfg = urllib.request.urlopen(SITE + "config.js", timeout=5).read().decode()
        base = re.search(r'API_BASE\s*=\s*"([^"]+)"', cfg).group(1)
        urllib.request.urlopen(urljoin(SITE, base + "/health"), timeout=5)
        OK.set(1)
    except Exception as e:
        OK.set(0)
        print("frontend check failed:", e, flush=True)
    time.sleep(30)