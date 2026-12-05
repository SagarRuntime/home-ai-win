"""
Home AI MCP Server - FULL ACCESS
- All local drives and files (including hidden/system)
- Persistent SSH sessions
- Network shares (UNC paths)
- Windows admin operations
- Registry read/write
- Service management
- Scheduled tasks
- Event logs
- WMI queries
- Full shell (cmd/powershell/python/wsl)
- Network: ping, scan, ports, DNS, ARP, traceroute
- HTTP/HTTPS fetch
- Clipboard, environment, system info
"""

import asyncio
import os
import subprocess
import socket
import json
import platform
import tempfile
from pathlib import Path
from typing import Optional

from fastmcp import FastMCP

mcp = FastMCP("Home AI MCP - Full Access")

# Persistent SSH sessions store
_ssh_sessions = {}


# ═══════════════════════════════════════════════════════
# FILESYSTEM - ALL DRIVES, HIDDEN, SYSTEM FILES
# ═══════════════════════════════════════════════════════

@mcp.tool()
def list_drives() -> str:
    """List all drives on the system."""
    try:
        result = subprocess.run(["wmic", "logicaldisk", "get",
            "DeviceID,DriveType,FileSystem,FreeSpace,Size,VolumeName"],
            capture_output=True, text=True, encoding="utf-8", errors="replace")
        return result.stdout.strip()
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def list_dir(path: str = "C:\\", show_hidden: bool = True) -> str:
    """List all files and folders including hidden/system files."""
    try:
        cmd = f'dir /a "{path}"' if show_hidden else f'dir "{path}"'
        result = subprocess.run(cmd, shell=True, capture_output=True,
            text=True, encoding="utf-8", errors="replace")
        return result.stdout.strip() or result.stderr.strip()
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def list_dir_recursive(path: str, pattern: str = "*", max_depth: int = 3) -> str:
    """Recursively list files up to max_depth levels deep."""
    try:
        results = []
        base = Path(path)
        def walk(p, depth):
            if depth > max_depth:
                return
            try:
                for item in p.iterdir():
                    try:
                        size = item.stat().st_size if item.is_file() else 0
                        results.append(f"{'  '*depth}{'[D]' if item.is_dir() else '[F]'} {item.name} {size}b")
                        if item.is_dir():
                            walk(item, depth+1)
                    except Exception:
                        pass
            except Exception:
                pass
        walk(base, 0)
        return "\n".join(results[:500]) if results else "Empty"
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def read_file(path: str, encoding: str = "utf-8",
              start_line: int = 1, max_lines: int = 300) -> str:
    """Read any file. Supports offset/limit for large files."""
    try:
        content = Path(path).read_bytes()
        try:
            text = content.decode(encoding, errors="replace")
        except Exception:
            text = content.decode("latin-1", errors="replace")
        lines = text.splitlines()
        total = len(lines)
        chunk = lines[start_line-1 : start_line-1+max_lines]
        header = f"[File: {path} | Lines {start_line}-{start_line+len(chunk)-1} of {total}]\n"
        return header + "\n".join(chunk)
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def read_binary_file(path: str, max_bytes: int = 4096) -> str:
    """Read binary file as hex dump."""
    try:
        data = Path(path).read_bytes()[:max_bytes]
        hex_lines = []
        for i in range(0, len(data), 16):
            chunk = data[i:i+16]
            hex_part = " ".join(f"{b:02x}" for b in chunk)
            asc_part = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
            hex_lines.append(f"{i:08x}  {hex_part:<48}  {asc_part}")
        return "\n".join(hex_lines)
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def write_file(path: str, content: str, encoding: str = "utf-8",
               append: bool = False) -> str:
    """Write or append to any file. Creates parent dirs automatically."""
    try:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        mode = "a" if append else "w"
        with open(path, mode, encoding=encoding) as f:
            f.write(content)
        return f"{'Appended' if append else 'Written'} {len(content)} chars to {path}"
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def copy_file(src: str, dst: str) -> str:
    """Copy a file or directory."""
    try:
        import shutil
        if Path(src).is_dir():
            shutil.copytree(src, dst)
        else:
            Path(dst).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        return f"Copied {src} -> {dst}"
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def move_file(src: str, dst: str) -> str:
    """Move a file or directory."""
    try:
        import shutil
        shutil.move(src, dst)
        return f"Moved {src} -> {dst}"
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def delete_file(path: str, recursive: bool = False) -> str:
    """Delete a file or directory."""
    try:
        import shutil
        p = Path(path)
        if p.is_dir() and recursive:
            shutil.rmtree(path)
        elif p.is_dir():
            p.rmdir()
        else:
            p.unlink()
        return f"Deleted {path}"
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def search_files(directory: str, pattern: str = "*",
                 max_results: int = 100) -> str:
    """Search for files by name pattern across any directory."""
    try:
        results = []
        for f in Path(directory).rglob(pattern):
            try:
                size = f.stat().st_size
                results.append(f"{f} ({size} bytes)")
                if len(results) >= max_results:
                    break
            except Exception:
                pass
        return "\n".join(results) if results else "No files found"
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def search_in_files(directory: str, text: str,
                    file_pattern: str = "*.*",
                    max_results: int = 50,
                    case_sensitive: bool = False) -> str:
    """Search for text content inside files."""
    try:
        matches = []
        needle = text if case_sensitive else text.lower()
        for f in Path(directory).rglob(file_pattern):
            if not f.is_file():
                continue
            try:
                content = f.read_text(encoding="utf-8", errors="replace")
                haystack = content if case_sensitive else content.lower()
                if needle in haystack:
                    for i, line in enumerate(content.splitlines(), 1):
                        if needle in (line if case_sensitive else line.lower()):
                            matches.append(f"{f}:{i}: {line.strip()}")
                            if len(matches) >= max_results:
                                return "\n".join(matches)
            except Exception:
                pass
        return "\n".join(matches) if matches else "No matches"
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def get_file_info(path: str) -> str:
    """Get detailed file/folder metadata."""
    try:
        p = Path(path)
        s = p.stat()
        import datetime
        return (f"Path:     {p.resolve()}\n"
                f"Type:     {'Directory' if p.is_dir() else 'File'}\n"
                f"Size:     {s.st_size:,} bytes\n"
                f"Created:  {datetime.datetime.fromtimestamp(s.st_ctime)}\n"
                f"Modified: {datetime.datetime.fromtimestamp(s.st_mtime)}\n"
                f"Accessed: {datetime.datetime.fromtimestamp(s.st_atime)}\n"
                f"Hidden:   {bool(s.st_file_attributes & 2) if hasattr(s, 'st_file_attributes') else 'N/A'}")
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def get_disk_usage(path: str = "C:\\") -> str:
    """Get disk space for any drive."""
    try:
        import shutil
        total, used, free = shutil.disk_usage(path)
        gb = 1024**3
        return (f"Drive: {path}\n"
                f"Total: {total/gb:.1f} GB\n"
                f"Used:  {used/gb:.1f} GB ({used*100//total}%)\n"
                f"Free:  {free/gb:.1f} GB")
    except Exception as e:
        return f"Error: {e}"


# ═══════════════════════════════════════════════════════
# SHELL EXECUTION
# ═══════════════════════════════════════════════════════

@mcp.tool()
def run_cmd(command: str, cwd: str = "C:\\",
            timeout: int = 60, as_admin: bool = False) -> str:
    """Run any Windows CMD command."""
    try:
        result = subprocess.run(
            command, shell=True, capture_output=True,
            text=True, cwd=cwd, timeout=timeout,
            encoding="utf-8", errors="replace"
        )
        out = result.stdout.strip()
        err = result.stderr.strip()
        parts = []
        if out: parts.append(out)
        if err: parts.append(f"STDERR: {err}")
        parts.append(f"[Exit: {result.returncode}]")
        return "\n".join(parts)
    except subprocess.TimeoutExpired:
        return f"Timed out after {timeout}s"
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def run_powershell(script: str, cwd: str = "C:\\",
                   timeout: int = 60) -> str:
    """Run any PowerShell script or command."""
    try:
        result = subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy",
             "Bypass", "-Command", script],
            capture_output=True, text=True, timeout=timeout,
            cwd=cwd, encoding="utf-8", errors="replace"
        )
        out = result.stdout.strip()
        err = result.stderr.strip()
        parts = []
        if out: parts.append(out)
        if err: parts.append(f"ERROR: {err}")
        parts.append(f"[Exit: {result.returncode}]")
        return "\n".join(parts)
    except subprocess.TimeoutExpired:
        return f"Timed out after {timeout}s"
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def run_python(code: str, timeout: int = 60) -> str:
    """Execute Python code locally."""
    try:
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py',
                                         delete=False, encoding='utf-8') as f:
            f.write(code)
            tmp = f.name
        result = subprocess.run(
            ["python", tmp], capture_output=True, text=True,
            timeout=timeout, encoding="utf-8", errors="replace"
        )
        os.unlink(tmp)
        out = result.stdout.strip()
        err = result.stderr.strip()
        parts = []
        if out: parts.append(out)
        if err: parts.append(f"STDERR: {err}")
        return "\n".join(parts) if parts else "(no output)"
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def run_wsl(command: str, timeout: int = 60) -> str:
    """Run a command in WSL (Windows Subsystem for Linux)."""
    try:
        result = subprocess.run(
            ["wsl", "--", "bash", "-c", command],
            capture_output=True, text=True, timeout=timeout,
            encoding="utf-8", errors="replace"
        )
        return result.stdout.strip() or result.stderr.strip()
    except Exception as e:
        return f"Error (WSL may not be installed): {e}"


# ═══════════════════════════════════════════════════════
# SSH - PERSISTENT SESSIONS
# ═══════════════════════════════════════════════════════

def _get_ssh_client(host: str, username: str = "",
                    password: str = "", key_file: str = "",
                    port: int = 22, timeout: int = 30):
    """Get or create a persistent SSH client."""
    import paramiko
    key = f"{username}@{host}:{port}"
    client = _ssh_sessions.get(key)
    if client:
        try:
            client.exec_command("echo ok", timeout=5)
            return client, key
        except Exception:
            pass
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    kwargs = dict(hostname=host, port=port, timeout=timeout)
    if username: kwargs["username"] = username
    if password: kwargs["password"] = password
    if key_file and Path(key_file).exists():
        kwargs["key_filename"] = key_file
    # Try default SSH keys if none specified
    if not password and not key_file:
        for default_key in [
            Path.home() / ".ssh" / "id_rsa",
            Path.home() / ".ssh" / "id_ed25519",
            Path.home() / ".ssh" / "id_ecdsa",
        ]:
            if default_key.exists():
                kwargs["key_filename"] = str(default_key)
                break
    client.connect(**kwargs)
    _ssh_sessions[key] = client
    return client, key


@mcp.tool()
def ssh_connect(host: str, username: str = "",
                password: str = "", key_file: str = "",
                port: int = 22) -> str:
    """Open a persistent SSH connection to a host."""
    try:
        import paramiko
        client, key = _get_ssh_client(host, username, password, key_file, port)
        _, stdout, _ = client.exec_command("uname -a || ver", timeout=10)
        info = stdout.read().decode("utf-8", errors="replace").strip()
        return f"Connected to {key}\nSystem: {info}"
    except ImportError:
        return "Error: paramiko not installed. Run install-mcp.bat"
    except Exception as e:
        return f"SSH Error: {e}"


@mcp.tool()
def ssh_run(host: str, command: str, username: str = "",
            password: str = "", key_file: str = "",
            port: int = 22, timeout: int = 60) -> str:
    """Run a command on a remote host via SSH (reuses existing connection)."""
    try:
        client, key = _get_ssh_client(host, username, password, key_file, port)
        stdin, stdout, stderr = client.exec_command(command, timeout=timeout)
        out = stdout.read().decode("utf-8", errors="replace").strip()
        err = stderr.read().decode("utf-8", errors="replace").strip()
        parts = [f"[{key}] $ {command}"]
        if out: parts.append(out)
        if err: parts.append(f"STDERR: {err}")
        return "\n".join(parts)
    except ImportError:
        return "Error: paramiko not installed. Run install-mcp.bat"
    except Exception as e:
        # Clear stale session
        for k in list(_ssh_sessions.keys()):
            if host in k:
                del _ssh_sessions[k]
        return f"SSH Error: {e}"


@mcp.tool()
def ssh_list_sessions() -> str:
    """List all active SSH sessions."""
    if not _ssh_sessions:
        return "No active SSH sessions"
    lines = []
    for key, client in _ssh_sessions.items():
        try:
            transport = client.get_transport()
            active = transport and transport.is_active()
            lines.append(f"{key} -> {'ACTIVE' if active else 'DISCONNECTED'}")
        except Exception:
            lines.append(f"{key} -> UNKNOWN")
    return "\n".join(lines)


@mcp.tool()
def ssh_disconnect(host: str) -> str:
    """Close SSH connection to a host."""
    closed = []
    for key in list(_ssh_sessions.keys()):
        if host in key:
            try:
                _ssh_sessions[key].close()
            except Exception:
                pass
            del _ssh_sessions[key]
            closed.append(key)
    return f"Closed: {', '.join(closed)}" if closed else f"No session found for {host}"


@mcp.tool()
def ssh_upload(host: str, local_path: str, remote_path: str,
               username: str = "", password: str = "",
               key_file: str = "", port: int = 22) -> str:
    """Upload a file to a remote host via SFTP."""
    try:
        client, key = _get_ssh_client(host, username, password, key_file, port)
        sftp = client.open_sftp()
        sftp.put(local_path, remote_path)
        sftp.close()
        return f"Uploaded {local_path} -> {key}:{remote_path}"
    except Exception as e:
        return f"SFTP Error: {e}"


@mcp.tool()
def ssh_download(host: str, remote_path: str, local_path: str,
                 username: str = "", password: str = "",
                 key_file: str = "", port: int = 22) -> str:
    """Download a file from a remote host via SFTP."""
    try:
        client, key = _get_ssh_client(host, username, password, key_file, port)
        sftp = client.open_sftp()
        Path(local_path).parent.mkdir(parents=True, exist_ok=True)
        sftp.get(remote_path, local_path)
        sftp.close()
        return f"Downloaded {key}:{remote_path} -> {local_path}"
    except Exception as e:
        return f"SFTP Error: {e}"


@mcp.tool()
def ssh_list_dir(host: str, remote_path: str = "~",
                 username: str = "", password: str = "",
                 key_file: str = "", port: int = 22) -> str:
    """List files on a remote host via SFTP."""
    try:
        client, key = _get_ssh_client(host, username, password, key_file, port)
        sftp = client.open_sftp()
        items = sftp.listdir_attr(remote_path)
        sftp.close()
        lines = []
        for item in items:
            import stat
            is_dir = stat.S_ISDIR(item.st_mode)
            lines.append(f"{'[D]' if is_dir else '[F]'} {item.filename} ({item.st_size} bytes)")
        return "\n".join(lines) if lines else "Empty"
    except Exception as e:
        return f"SFTP Error: {e}"


# ═══════════════════════════════════════════════════════
# NETWORK
# ═══════════════════════════════════════════════════════

@mcp.tool()
def get_network_info() -> str:
    """Get all network interfaces, IPs, MACs."""
    try:
        result = subprocess.run(["ipconfig", "/all"],
            capture_output=True, text=True, encoding="utf-8", errors="replace")
        return result.stdout.strip()
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def ping_host(host: str, count: int = 4) -> str:
    """Ping a host."""
    try:
        result = subprocess.run(["ping", "-n", str(count), host],
            capture_output=True, text=True, timeout=30,
            encoding="utf-8", errors="replace")
        return result.stdout.strip()
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def scan_network(subnet: str = "192.168.1",
                 start: int = 1, end: int = 254) -> str:
    """Ping sweep to find all live hosts on subnet."""
    live = []
    def check_host(ip):
        result = subprocess.run(
            ["ping", "-n", "1", "-w", "300", ip],
            capture_output=True, timeout=2
        )
        if result.returncode == 0:
            live.append(ip)
    import concurrent.futures
    ips = [f"{subnet}.{i}" for i in range(start, end+1)]
    with concurrent.futures.ThreadPoolExecutor(max_workers=50) as ex:
        ex.map(check_host, ips)
    live.sort(key=lambda x: int(x.split(".")[-1]))
    # Try to resolve hostnames
    results = []
    for ip in live:
        try:
            name = socket.gethostbyaddr(ip)[0]
            results.append(f"{ip} ({name})")
        except Exception:
            results.append(ip)
    return "\n".join(results) if results else "No hosts found"


@mcp.tool()
def scan_ports(host: str,
               ports: str = "21,22,23,25,53,80,110,143,443,445,3306,3389,5900,8080,8443") -> str:
    """Scan ports on a host."""
    results = []
    for port in [int(p.strip()) for p in ports.split(",")]:
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            r = sock.connect_ex((host, port))
            sock.close()
            if r == 0:
                try:
                    svc = socket.getservbyport(port)
                except Exception:
                    svc = "unknown"
                results.append(f"  OPEN  {port:5d}/tcp  {svc}")
        except Exception:
            pass
    return "\n".join(results) if results else f"No open ports found on {host}"


@mcp.tool()
def dns_lookup(hostname: str) -> str:
    """DNS lookup for a hostname or IP."""
    try:
        result = subprocess.run(["nslookup", hostname],
            capture_output=True, text=True, encoding="utf-8", errors="replace")
        return result.stdout.strip()
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def traceroute(host: str) -> str:
    """Traceroute to a host."""
    try:
        result = subprocess.run(["tracert", "-d", "-h", "20", host],
            capture_output=True, text=True, timeout=60,
            encoding="utf-8", errors="replace")
        return result.stdout.strip()
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def arp_table() -> str:
    """Show ARP table (all known hosts on LAN)."""
    try:
        result = subprocess.run(["arp", "-a"],
            capture_output=True, text=True, encoding="utf-8", errors="replace")
        return result.stdout.strip()
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def list_network_shares() -> str:
    """List all network shares accessible from this machine."""
    try:
        result = subprocess.run(["net", "share"],
            capture_output=True, text=True, encoding="utf-8", errors="replace")
        return result.stdout.strip()
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def http_get(url: str, headers: str = "", timeout: int = 15) -> str:
    """HTTP GET request to any URL."""
    try:
        import urllib.request
        req = urllib.request.Request(url)
        req.add_header("User-Agent", "HomeAI-MCP/1.0")
        if headers:
            for h in headers.split(";"):
                if ":" in h:
                    k, v = h.split(":", 1)
                    req.add_header(k.strip(), v.strip())
        with urllib.request.urlopen(req, timeout=timeout) as r:
            content = r.read().decode("utf-8", errors="replace")
            return content[:8000] + ("...[truncated]" if len(content) > 8000 else "")
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def http_post(url: str, body: str, content_type: str = "application/json",
              timeout: int = 15) -> str:
    """HTTP POST request."""
    try:
        import urllib.request
        data = body.encode("utf-8")
        req = urllib.request.Request(url, data=data, method="POST")
        req.add_header("Content-Type", content_type)
        req.add_header("User-Agent", "HomeAI-MCP/1.0")
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read().decode("utf-8", errors="replace")[:8000]
    except Exception as e:
        return f"Error: {e}"


# ═══════════════════════════════════════════════════════
# PROCESSES & SERVICES
# ═══════════════════════════════════════════════════════

@mcp.tool()
def list_processes(filter_name: str = "") -> str:
    """List all running processes."""
    try:
        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             "Get-Process | Select-Object Name,Id,CPU,WorkingSet,Path | Sort-Object WorkingSet -Descending | ConvertTo-Csv -NoTypeInformation"],
            capture_output=True, text=True, encoding="utf-8", errors="replace"
        )
        lines = result.stdout.strip().splitlines()
        if filter_name:
            lines = [l for l in lines if filter_name.lower() in l.lower()]
        return "\n".join(lines[:100])
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def kill_process(name_or_pid: str) -> str:
    """Kill a process by name or PID."""
    try:
        flag = "/pid" if name_or_pid.isdigit() else "/im"
        result = subprocess.run(
            ["taskkill", "/f", flag, name_or_pid],
            capture_output=True, text=True, encoding="utf-8"
        )
        return result.stdout.strip() or result.stderr.strip()
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def list_services(filter_name: str = "") -> str:
    """List Windows services."""
    try:
        if filter_name:
            ps_filter = f"| Where-Object {{$_.Name -like '*{filter_name}*'}}"
        else:
            ps_filter = ""
        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             f"Get-Service {ps_filter} | Select-Object Name,Status,DisplayName | ConvertTo-Csv -NoTypeInformation"],
            capture_output=True, text=True, encoding="utf-8", errors="replace"
        )
        return result.stdout.strip()
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def control_service(name: str, action: str = "status") -> str:
    """Start, stop, restart or get status of a Windows service."""
    try:
        if action == "status":
            cmd = f"Get-Service '{name}' | Select-Object Name,Status,DisplayName"
        elif action == "start":
            cmd = f"Start-Service '{name}'"
        elif action == "stop":
            cmd = f"Stop-Service '{name}' -Force"
        elif action == "restart":
            cmd = f"Restart-Service '{name}' -Force"
        else:
            return f"Unknown action: {action}. Use: status/start/stop/restart"
        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command", cmd],
            capture_output=True, text=True, encoding="utf-8", errors="replace"
        )
        return result.stdout.strip() or result.stderr.strip() or f"Service {name} {action} done"
    except Exception as e:
        return f"Error: {e}"


# ═══════════════════════════════════════════════════════
# WINDOWS REGISTRY
# ═══════════════════════════════════════════════════════

@mcp.tool()
def registry_read(key_path: str, value_name: str = "") -> str:
    """Read Windows registry key or value."""
    try:
        cmd = f'reg query "{key_path}"' + (f' /v "{value_name}"' if value_name else "")
        result = subprocess.run(cmd, shell=True, capture_output=True,
            text=True, encoding="utf-8", errors="replace")
        return result.stdout.strip() or result.stderr.strip()
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def registry_write(key_path: str, value_name: str,
                   value_data: str, value_type: str = "REG_SZ") -> str:
    """Write a Windows registry value."""
    try:
        cmd = f'reg add "{key_path}" /v "{value_name}" /t {value_type} /d "{value_data}" /f'
        result = subprocess.run(cmd, shell=True, capture_output=True,
            text=True, encoding="utf-8", errors="replace")
        return result.stdout.strip() or result.stderr.strip()
    except Exception as e:
        return f"Error: {e}"


# ═══════════════════════════════════════════════════════
# SCHEDULED TASKS & EVENT LOGS
# ═══════════════════════════════════════════════════════

@mcp.tool()
def list_scheduled_tasks(filter_name: str = "") -> str:
    """List Windows scheduled tasks."""
    try:
        if filter_name:
            ps_filter = f"| Where-Object {{$_.TaskName -like '*{filter_name}*'}}"
        else:
            ps_filter = ""
        cmd = f"Get-ScheduledTask {ps_filter} | Select-Object TaskName,State,TaskPath | ConvertTo-Csv -NoTypeInformation"
        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command", cmd],
            capture_output=True, text=True, encoding="utf-8", errors="replace"
        )
        return result.stdout.strip()
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def read_event_log(log_name: str = "System",
                   max_events: int = 20,
                   level: str = "Error") -> str:
    """Read Windows Event Log (System/Application/Security)."""
    try:
        cmd = (f"Get-EventLog -LogName '{log_name}' -Newest {max_events} "
               f"-EntryType {level} | Select-Object TimeGenerated,Source,Message | "
               f"ConvertTo-Csv -NoTypeInformation")
        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command", cmd],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=30
        )
        return result.stdout.strip() or "No events found"
    except Exception as e:
        return f"Error: {e}"


# ═══════════════════════════════════════════════════════
# SYSTEM INFO
# ═══════════════════════════════════════════════════════

@mcp.tool()
def system_info() -> str:
    """Full system information: CPU, RAM, GPU, OS, uptime."""
    try:
        cmd = """
$cs = Get-CimInstance Win32_ComputerSystem
$os = Get-CimInstance Win32_OperatingSystem
$cpu = Get-CimInstance Win32_Processor | Select-Object -First 1
$gpu = (Get-CimInstance Win32_VideoController | Select-Object -First 1).Name
$uptime = (Get-Date) - $os.LastBootUpTime
[PSCustomObject]@{
    ComputerName = $env:COMPUTERNAME
    OS = $os.Caption
    Version = $os.Version
    CPU = $cpu.Name
    Cores = $cpu.NumberOfCores
    LogicalCPUs = $cpu.NumberOfLogicalProcessors
    RAM_GB = [math]::Round($cs.TotalPhysicalMemory/1GB,1)
    FreeRAM_GB = [math]::Round($os.FreePhysicalMemory/1MB,1)
    GPU = $gpu
    Uptime = "$($uptime.Days)d $($uptime.Hours)h $($uptime.Minutes)m"
    Username = $env:USERNAME
} | ConvertTo-Json
"""
        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command", cmd],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=15
        )
        data = json.loads(result.stdout)
        lines = [f"{k}: {v}" for k, v in data.items()]
        # Add GPU from nvidia-smi if available
        gpu_result = subprocess.run(
            ["nvidia-smi", "--query-gpu=name,memory.total,memory.used,utilization.gpu,temperature.gpu",
             "--format=csv,noheader"],
            capture_output=True, text=True, timeout=5
        )
        if gpu_result.returncode == 0:
            lines.append(f"GPU (nvidia-smi): {gpu_result.stdout.strip()}")
        return "\n".join(lines)
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def get_env_var(name: str = "") -> str:
    """Get environment variable(s)."""
    if name:
        return os.environ.get(name, f"{name} not set")
    return "\n".join(f"{k}={v}" for k, v in sorted(os.environ.items()))


@mcp.tool()
def set_env_var(name: str, value: str, permanent: bool = False) -> str:
    """Set an environment variable (optionally permanently)."""
    try:
        os.environ[name] = value
        if permanent:
            subprocess.run(
                ["reg", "add",
                 "HKCU\\Environment", "/v", name, "/t", "REG_SZ", "/d", value, "/f"],
                capture_output=True
            )
            return f"Set {name}={value} (permanent)"
        return f"Set {name}={value} (session only)"
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def get_clipboard() -> str:
    """Get clipboard text."""
    try:
        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command", "Get-Clipboard"],
            capture_output=True, text=True, encoding="utf-8"
        )
        return result.stdout.strip() or "(empty)"
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def set_clipboard(text: str) -> str:
    """Set clipboard text."""
    try:
        subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             f"Set-Clipboard -Value @'\n{text}\n'@"],
            capture_output=True, timeout=5
        )
        return f"Clipboard set ({len(text)} chars)"
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def wmi_query(query: str) -> str:
    """Run a WMI query (e.g. SELECT * FROM Win32_DiskDrive)."""
    try:
        cmd = f"Get-CimInstance -Query '{query}' | ConvertTo-Json -Depth 2"
        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command", cmd],
            capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=30
        )
        return result.stdout.strip()[:5000] or result.stderr.strip()
    except Exception as e:
        return f"Error: {e}"


if __name__ == "__main__":
    print("=" * 60)
    print(" Home AI MCP Server - FULL ACCESS")
    print(" Streamable HTTP: http://0.0.0.0:8765/mcp")
    print(" SSE:             http://0.0.0.0:8765/sse")
    print("=" * 60)
    print(" Tools: filesystem, shell, SSH, network, registry,")
    print("        services, processes, WMI, clipboard, system")
    print("=" * 60)
    mcp.run(transport="streamable-http", host="0.0.0.0", port=8765)
