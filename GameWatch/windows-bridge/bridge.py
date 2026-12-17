import json, time, logging
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

HERE = Path(__file__).resolve().parent
CONFIG = HERE / "bridge.json"
STATE_FILE = HERE / "bridge-state.json"
LOG_FILE = HERE / "bridge.log"

logging.basicConfig(filename=LOG_FILE, level=logging.INFO,
                    format="%(asctime)s %(levelname)s %(message)s", encoding="utf-8")

def request_json(url, token=None, payload=None, timeout=15):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    req = Request(url, data=data, headers=headers, method="GET" if payload is None else "POST")
    with urlopen(req, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))

def napcat_post(base, endpoint, token, payload):
    return request_json(base.rstrip("/") + "/" + endpoint.lstrip("/"), token, payload)

def main():
    if not CONFIG.exists():
        raise SystemExit("Missing bridge.json. Copy bridge.example.json and edit it locally.")
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    if "YOUR_GITHUB_USERNAME" in cfg["state_url"]:
        raise SystemExit("Edit state_url in bridge.json with your GitHub username.")
    token = cfg["napcat_token"].strip()
    if not token or token == "PUT_YOUR_LOCAL_NAPCAT_TOKEN_HERE":
        raise SystemExit("Set your local NapCat token in bridge.json.")
    base, group = cfg["napcat_api_url"], str(cfg["qq_group_id"])
    login = napcat_post(base, "get_login_info", token, {})
    if login.get("status") != "ok":
        raise SystemExit("NapCat get_login_info failed: " + str(login))
    logging.info("NapCat connected; login info received.")
    previous = json.loads(STATE_FILE.read_text(encoding="utf-8")) if STATE_FILE.exists() else None
    first = previous is None
    while True:
        try:
            state = request_json(cfg["state_url"])
            current = {g["id"]: g.get("status", "unknown") for g in state.get("games", [])}
            if first:
                if cfg.get("notify_on_first_run", False):
                    send_message(base, token, group, "GameWatch 已连接。当前状态：\n" + format_state(state))
                first = False
            else:
                old = previous or {}
                changes = [(gid, old.get(gid, "unknown"), status) for gid, status in current.items()
                           if old.get(gid) != status]
                for gid, before, after in changes:
                    if after == "unknown" and not cfg.get("notify_unknown_transitions", False):
                        continue
                    name = next((g.get("name", gid) for g in state.get("games", []) if g["id"] == gid), gid)
                    send_message(base, token, group,
                                 f"【GameWatch 状态变化】{name}\n{before} → {after}\n"
                                 "注意：这是探测端点可达性，不代表官方登录状态。")
            previous = current
            STATE_FILE.write_text(json.dumps(previous, ensure_ascii=False, indent=2), encoding="utf-8")
            logging.info("State fetched successfully.")
        except Exception as exc:
            logging.exception("Bridge loop error: %s", exc)
        time.sleep(max(5, int(cfg.get("poll_interval_seconds", 15))))

def format_state(state):
    return "\n".join(f'{g.get("name",g["id"])}: {g.get("status","unknown")}' for g in state.get("games", []))

def send_message(base, token, group, message):
    result = napcat_post(base, "send_group_msg", token,
                         {"group_id": int(group), "message": message})
    if result.get("status") != "ok":
        logging.error("NapCat send_group_msg returned: %s", result)
    else:
        logging.info("QQ group message sent.")

if __name__ == "__main__":
    main()
