Home AI MCP Server - Full Access
=================================
Gives the AI complete access to your machine and home network.

INSTALL (run once as Admin):
  mcp\install-mcp.bat

URL: http://localhost:8765/mcp

CONNECT TO OPEN WEBUI:
  Admin Panel -> Settings -> Tools -> Add Tool Server
  URL: http://localhost:8765/mcp

TOOLS:
  FILESYSTEM:   list_drives, list_dir, list_dir_recursive, read_file,
                read_binary_file, write_file, copy_file, move_file,
                delete_file, search_files, search_in_files,
                get_file_info, get_disk_usage

  SHELL:        run_cmd, run_powershell, run_python, run_wsl

  SSH:          ssh_connect, ssh_run, ssh_list_sessions,
                ssh_disconnect, ssh_upload, ssh_download, ssh_list_dir

  NETWORK:      get_network_info, ping_host, scan_network, scan_ports,
                dns_lookup, traceroute, arp_table, list_network_shares,
                http_get, http_post

  PROCESSES:    list_processes, kill_process

  SERVICES:     list_services, control_service

  REGISTRY:     registry_read, registry_write

  SYSTEM:       system_info, get_env_var, set_env_var,
                get_clipboard, set_clipboard, wmi_query

  TASKS/LOGS:   list_scheduled_tasks, read_event_log

EXAMPLE PROMPTS:
  "List all files on my F drive"
  "Scan my home network 192.168.1.0/24 and show all devices"
  "SSH into 192.168.1.100 as pi and show disk usage"
  "What processes are using the most RAM?"
  "Read the Windows System event log for errors"
  "Run this PowerShell script: Get-NetAdapter"
  "Search all .log files in C:\Windows for 'error'"
