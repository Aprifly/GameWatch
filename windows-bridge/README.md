# Windows Bridge

1. Copy `bridge.example.json` to `bridge.json`.
2. Fill in your GitHub Raw URL, local NapCat token, and QQ group ID.
3. Keep `bridge.json` private; `.gitignore` excludes it.
4. In PowerShell, run `.\test-napcat.ps1`, then `py -3 bridge.py`.
5. Once tested, run `.\install-startup.ps1` to start the bridge at Windows logon.

NapCat should listen only on `127.0.0.1:3000`. Never expose this port publicly.
