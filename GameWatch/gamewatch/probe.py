import json
import socket
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
import urllib.request
import urllib.error

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "games.example.json"
OUTPUT = ROOT / "data" / "state.json"

def probe_target(target, timeout):
    """Probe a configured HTTP(S) URL or host:port. This is not a game login test."""
    started = time.monotonic()
    try:
        if target.startswith(("http://", "https://")):
            req = urllib.request.Request(target, method="GET", headers={"User-Agent": "GameWatch/0.3"})
            with urllib.request.urlopen(req, timeout=timeout) as response:
                return {"status": "reachable", "http_status": response.status,
                        "latency_ms": round((time.monotonic()-started)*1000)}
        host, port_text = target.rsplit(":", 1)
        with socket.create_connection((host, int(port_text)), timeout=timeout):
            return {"status": "reachable", "latency_ms": round((time.monotonic()-started)*1000)}
    except Exception as exc:
        return {"status": "unreachable", "error": type(exc).__name__,
                "latency_ms": round((time.monotonic()-started)*1000)}

def main():
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    observed_at = datetime.now(timezone.utc).isoformat()
    games = []
    for game in config["games"]:
        if not game.get("enabled") or not game.get("targets"):
            games.append({"id": game["id"], "name": game["name"], "status": "unknown",
                          "detail": "No verified probe targets configured", "targets": []})
            continue
        results = [probe_target(t, config.get("timeout_seconds", 5)) for t in game["targets"]]
        statuses = [r["status"] for r in results]
        status = "reachable" if "reachable" in statuses else "unreachable"
        games.append({"id": game["id"], "name": game["name"], "status": status, "targets": results})
    state = {"schema_version": 1, "observed_at": observed_at,
             "meaning": "Endpoint reachability only; not authoritative game login/server status.",
             "games": games}
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUTPUT}")

if __name__ == "__main__":
    main()
