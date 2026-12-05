Home AI MCP Server
==================
Gives the AI full access to your machine and home network.

INSTALL (run once as Admin):
  mcp\install-mcp.bat

START MANUALLY:
  mcp\start-mcp.bat

AUTO-START:
  start.bat now launches MCP automatically.

URL: http://localhost:8765/mcp

TOOLS AVAILABLE:
  Filesystem:   list_dir, read_file, write_file, delete_file, search_files, search_in_files, get_disk_usage
  Shell:        run_cmd, run_powershell, run_python
  Processes:    list_processes, kill_process
  Network:      ping_host, scan_network, scan_ports, get_network_info, http_get
  SSH:          ssh_run, ssh_copy_file
  System:       system_info, get_env_var, get_clipboard, set_clipboard

CONNECT TO OPEN WEBUI:
  1. Open http://localhost:81
  2. Admin Panel -> Settings -> Tools -> Add Tool Server
  3. URL: http://localhost:8765/mcp
  4. Save

SSH HOSTS:
  Edit mcp\ssh-hosts.json to add your home network machines.
  Then use ssh_run tool: host="192.168.1.x", username="user", key_file="C:\Users\sagar\.ssh\id_rsa"

NETWORK SCAN:
  Ask the AI: "scan my home network 192.168.1.0/24"
  It will use scan_network tool to find all live hosts.

SECURITY:
  MCP server is bound to all interfaces (0.0.0.0:8765).
  Firewall rule allows LAN only (private network profile).
  Do NOT expose port 8765 to the internet.
