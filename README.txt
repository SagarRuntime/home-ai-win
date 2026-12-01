Home AI - Windows 11, 16 GB GPU, 8 GB RAM
==========================================

FIRST TIME:
  1. Right-click install.bat -> Run as administrator
  2. Reboot when done
  3. Double-click start.bat  (or it auto-starts at logon)
  4. Open http://localhost:8080 -> create admin account
  5. Double-click lock-signup.bat

DAILY USE:
  start.bat      - Start Ollama + Open WebUI
  stop.bat       - Stop everything
  status.bat     - Check GPU, models, processes

REMOTE ACCESS:
  tailscale.bat  - Connect this PC to Tailscale
  Then on other devices install Tailscale (tailscale.com/download)
  Browse to http://<this-pc-name>:8080

MAINTENANCE:
  update.bat     - Update Open WebUI and Ollama
  backup.bat     - Backup chat history to .\backups\

MODELS (pulled on first start.bat):
  nomic-embed-text    - document search (small, ~270 MB)
  qwen3:14b           - general chat + tool use (~9 GB)
  qwen2.5-coder:14b   - coding (~9 GB)
  gpt-oss:20b         - best quality (~13 GB)

Add more models: ollama pull <name>
List models:     ollama list
