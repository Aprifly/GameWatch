# GameWatch

GameWatch is a starter project for checking configured game-service endpoints and notifying a QQ group through a local NapCat OneBot HTTP server.

## Important limitations

- A reachable TCP/HTTP endpoint is **not proof that players can log in**.
- `reachable`, `unreachable`, and `unknown` describe endpoint probing only; they are not authoritative official server states.
- The four game profiles are deliberately disabled and have no targets until verified official game-service endpoints are supplied.
- GitHub Actions scheduled workflows can be delayed. The Windows bridge polls the published state file, but this does not make cloud probing run every 15 seconds.

## Games

The starter includes profiles for:
- 鸣潮
- 异环
- 蓝色星原：旅谣
- 地下城与勇士（DNF）

No endpoint targets are prefilled. Do not add guessed URLs and treat them as login checks.

## GitHub setup

1. Create a public repository named `GameWatch`.
2. Upload all files and folders from this project, including `.github`.
3. In GitHub, open **Actions** and enable workflows if prompted.
4. Run **GameWatch poll** manually once.
5. Check `data/state.json` in the repository.

The repository must not contain credentials. In particular, never upload `windows-bridge/bridge.json`.

## Windows 10 + NapCat

1. Install Python 3.10+.
2. In NapCat, enable HTTP Server:
   - Host: `127.0.0.1`
   - Port: `3000`
   - Set a strong private token
   - Disable CORS
3. Copy `windows-bridge/bridge.example.json` to `windows-bridge/bridge.json`.
4. Edit the local `bridge.json`. Keep it out of Git.
5. Run `py -3 bridge.py` from `windows-bridge`.
6. After manual testing succeeds, run `install-startup.ps1` in PowerShell to create a logon scheduled task.

The bridge first calls `get_login_info`, then sends group messages with `send_group_msg`. It stores its last state in `bridge-state.json` and does not notify on first run by default.

## Security

- Keep NapCat bound to `127.0.0.1`; do not expose port 3000 to the internet.
- Keep the token only in the local `bridge.json`.
- Do not paste tokens into chats, screenshots, issue trackers, or GitHub.
