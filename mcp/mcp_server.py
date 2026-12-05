"""
Home AI MCP Server
Gives the AI full access to:
- Local filesystem (read/write/list/search)
- Shell command execution (cmd/powershell)
- SSH to any machine on the network
- Network scanning (ping sweep, port scan)
- Process management
- Windows registry read
- Clipboard read/write
- Browser/HTTP fetch

Run: python mcp_server.py
Listens on http://0.0.0.0:8765/mcp
"""

import asyncio
import os
import subprocess
import socket
import json
import platform
from pathlib import Path
from typing import Optional

from fastmcp import FastMCP

mcp = FastMCP("Home AI MCP Server")


# ─────────────────────────────────────────────
# FILESYSTEM
# ─────────────────────────────────────────────

@mcp.tool()
def list_dir(path: str = ".") -> str:
    """List files and folders in a directory."""
    try:
        p = Path(path)
        items = []
        for item in sorted(p.iterdir()):
            size = item.stat().st_size if item.is_file() else 0
            items.append(f"{'DIR ' if item.is_dir() else 'FILE'} {item.name} ({size} bytes)")
        return "\n".join(items) if items else "Empty directory"
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def read_file(path: str, max_lines: int = 200) -> str:
    """Read a file's contents."""
    try:
        lines = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
        if len(lines) > max_lines:
            return "\n".join(lines[:max_lines]) + f"\n... ({len(lines) - max_lines} more lines)"
        return "\n".join(lines)
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def write_file(path: str, content: str) -> str:
    """Write content to a file (creates or overwrites)."""
    try:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(content, encoding="utf-8")
        return f"Written {len(content)} chars to {path}"
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def delete_file(path: str) -> str:
    """Delete a file."""
    try:
        Path(path).unlink()
        return f"Deleted {path}"
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def search_files(directory: str, pattern: str, max_results: int = 50) -> str:
    """Search for files matching a pattern (e.g. *.py, *.log)."""
    try:
        results = list(Path(directory).rglob(pattern))[:max_results]
        return "\n".join(str(r) for r in results) if results else "No files found"
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def search_in_files(directory: str, text: str, file_pattern: str = "*.txt", max_results: int = 20) -> str:
    """Search for text inside files."""
    try:
        matches = []
        for f in Path(directory).rglob(file_pattern):
            try:
                content = f.read_text(encoding="utf-8", errors="replace")
                if text.lower() in content.lower():
                    for i, line in enumerate(content.splitlines(), 1):
                        if text.lower() in line.lower():
                            matches.append(f"{f}:{i}: {line.strip()}")
                            if len(matches) >= max_results:
                                return "\n".join(matches)
            except Exception:
                pass
        return "\n".join(matches) if matches else "No matches found"
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def get_disk_usage(path: str = "C:\\") -> str:
    """Get disk usage for a drive or folder."""
    try:
        import shutil
        total, used, free = shutil.disk_usage(path)
        return (f"Path: {path}\n"
                f"Total: {total // (1024**3)} GB\n"
                f"Used:  {used  // (1024**3)} GB\n"
                f"Free:  {free  // (1024**3)} GB")
    except Exception as e:
        return f"Error: {e}"


# ─────────────────────────────────────────────
# SHELL EXECUTION
# ─────────────────────────────────────────────

@mcp.tool()
def run_cmd(command: str, cwd: str = "C:\\", timeout: int = 30) -> str:
    """Run a Windows CMD command and return output."""
    try:
        result = subprocess.run(
            command, shell=True, capture_output=True, text=True,
            cwd=cwd, timeout=timeout, encoding="utf-8", errors="replace"
        )
        out = result.stdout.strip()
        err = result.stderr.strip()
        parts = []
        if out: parts.append(f"STDOUT:\n{out}")
        if err: parts.append(f"STDERR:\n{err}")
        parts.append(f"Exit code: {result.returncode}")
        return "\n".join(parts)
    except subprocess.TimeoutExpired:
        return f"Command timed out after {timeout}s"
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def run_powershell(script: str, timeout: int = 30) -> str:
    """Run a PowerShell script and return output."""
    try:
        result = subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", script],
            capture_output=True, text=True, timeout=timeout,
            encoding="utf-8", errors="replace"
        )
        out = result.stdout.strip()
        err = result.stderr.strip()
        parts = []
        if out: parts.append(f"OUTPUT:\n{out}")
        if err: parts.append(f"ERROR:\n{err}")
        parts.append(f"Exit code: {result.returncode}")
        return "\n".join(parts)
    except subprocess.TimeoutExpired:
        return f"PowerShell timed out after {timeout}s"
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def run_python(code: str, timeout: int = 30) -> str:
    """Execute Python code and return output."""
    try:
        result = subprocess.run(
            ["python", "-c", code],
            capture_output=True, text=True, timeout=timeout,
            encoding="utf-8", errors="replace"
        )
        out = result.stdout.strip()
        err = result.stderr.strip()
        parts = []
        if out: parts.append(out)
        if err: parts.append(f"STDERR: {err}")
        return "\n".join(parts) if parts else "(no output)"
    except Exception as e:
        return f"Error: {e}"


# ─────────────────────────────────────────────
# PROCESS MANAGEMENT
# ─────────────────────────────────────────────

@mcp.tool()
def list_processes(filter_name: str = "") -> str:
    """List running processes, optionally filtered by name."""
    try:
        result = subprocess.run(
            ["tasklist", "/fo", "csv", "/nh"],
            capture_output=True, text=True, encoding="utf-8", errors="replace"
        )
        lines = result.stdout.strip().splitlines()
        procs = []
        for line in lines:
            parts = line.strip('"').split('","')
            if len(parts) >= 5:
                name, pid, _, _, mem = parts[0], parts[1], parts[2], parts[3], parts[4]
                if not filter_name or filter_name.lower() in name.lower():
                    procs.append(f"{name:<35} PID:{pid:<8} Mem:{mem}")
        return "\n".join(procs) if procs else "No processes found"
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def kill_process(name_or_pid: str) -> str:
    """Kill a process by name or PID."""
    try:
        result = subprocess.run(
            ["taskkill", "/f", "/im" if not name_or_pid.isdigit() else "/pid", name_or_pid],
            capture_output=True, text=True, encoding="utf-8"
        )
        return result.stdout.strip() or result.stderr.strip()
    except Exception as e:
        return f"Error: {e}"


# ─────────────────────────────────────────────
# NETWORK
# ─────────────────────────────────────────────

@mcp.tool()
def ping_host(host: str, count: int = 4) -> str:
    """Ping a host and return results."""
    try:
        result = subprocess.run(
            ["ping", "-n", str(count), host],
            capture_output=True, text=True, timeout=30,
            encoding="utf-8", errors="replace"
        )
        return result.stdout.strip()
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def scan_network(subnet: str = "192.168.1", start: int = 1, end: int = 254) -> str:
    """Ping sweep a subnet to find live hosts (e.g. subnet='192.168.1')."""
    live = []
    async def check(ip):
        proc = await asyncio.create_subprocess_exec(
            "ping", "-n", "1", "-w", "300", ip,
            stdout=asyncio.subprocess.DEVNULL,
            stderr=asyncio.subprocess.DEVNULL
        )
        await proc.wait()
        if proc.returncode == 0:
            live.append(ip)

    async def run():
        tasks = [check(f"{subnet}.{i}") for i in range(start, end + 1)]
        await asyncio.gather(*tasks)

    try:
        asyncio.run(run())
        live.sort(key=lambda x: int(x.split(".")[-1]))
        return "\n".join(live) if live else "No hosts found"
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def scan_ports(host: str, ports: str = "22,80,443,3389,8080,8443,5000,5001") -> str:
    """Scan specific ports on a host."""
    results = []
    for port in [int(p.strip()) for p in ports.split(",")]:
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex((host, port))
            sock.close()
            status = "OPEN" if result == 0 else "closed"
            results.append(f"{host}:{port} -> {status}")
        except Exception as e:
            results.append(f"{host}:{port} -> error: {e}")
    return "\n".join(results)


@mcp.tool()
def get_network_info() -> str:
    """Get local network interfaces and IP addresses."""
    try:
        result = subprocess.run(
            ["ipconfig", "/all"], capture_output=True, text=True,
            encoding="utf-8", errors="replace"
        )
        return result.stdout.strip()
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def http_get(url: str, timeout: int = 10) -> str:
    """Fetch a URL and return the response."""
    try:
        import urllib.request
        with urllib.request.urlopen(url, timeout=timeout) as r:
            content = r.read().decode("utf-8", errors="replace")
            return content[:5000] + ("..." if len(content) > 5000 else "")
    except Exception as e:
        return f"Error: {e}"


# ─────────────────────────────────────────────
# SSH
# ─────────────────────────────────────────────

@mcp.tool()
def ssh_run(host: str, command: str, username: str = "", password: str = "",
            key_file: str = "", port: int = 22, timeout: int = 30) -> str:
    """Run a command on a remote machine via SSH."""
    try:
        import paramiko
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        connect_kwargs = dict(hostname=host, port=port, timeout=timeout)
        if username:
            connect_kwargs["username"] = username
        if password:
            connect_kwargs["password"] = password
        if key_file and Path(key_file).exists():
            connect_kwargs["key_filename"] = key_file
        client.connect(**connect_kwargs)
        stdin, stdout, stderr = client.exec_command(command, timeout=timeout)
        out = stdout.read().decode("utf-8", errors="replace").strip()
        err = stderr.read().decode("utf-8", errors="replace").strip()
        client.close()
        parts = []
        if out: parts.append(f"OUTPUT:\n{out}")
        if err: parts.append(f"STDERR:\n{err}")
        return "\n".join(parts) if parts else "(no output)"
    except ImportError:
        return "Error: paramiko not installed. Run: pip install paramiko"
    except Exception as e:
        return f"SSH Error: {e}"


@mcp.tool()
def ssh_copy_file(host: str, local_path: str, remote_path: str,
                  username: str = "", password: str = "",
                  key_file: str = "", port: int = 22) -> str:
    """Copy a file to a remote machine via SCP."""
    try:
        import paramiko
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        connect_kwargs = dict(hostname=host, port=port)
        if username: connect_kwargs["username"] = username
        if password: connect_kwargs["password"] = password
        if key_file and Path(key_file).exists():
            connect_kwargs["key_filename"] = key_file
        client.connect(**connect_kwargs)
        sftp = client.open_sftp()
        sftp.put(local_path, remote_path)
        sftp.close()
        client.close()
        return f"Copied {local_path} -> {host}:{remote_path}"
    except ImportError:
        return "Error: paramiko not installed. Run: pip install paramiko"
    except Exception as e:
        return f"SCP Error: {e}"


# ─────────────────────────────────────────────
# SYSTEM INFO
# ─────────────────────────────────────────────

@mcp.tool()
def system_info() -> str:
    """Get system information (CPU, RAM, GPU, OS)."""
    try:
        info = {
            "OS": platform.platform(),
            "CPU": platform.processor(),
            "Python": platform.python_version(),
        }
        ps = subprocess.run(
            ["powershell", "-NoProfile", "-Command",
             "Get-CimInstance Win32_ComputerSystem | Select-Object TotalPhysicalMemory,NumberOfLogicalProcessors | ConvertTo-Json"],
            capture_output=True, text=True, timeout=10
        )
        if ps.returncode == 0:
            data = json.loads(ps.stdout)
            ram_gb = int(data.get("TotalPhysicalMemory", 0)) // (1024**3)
            info["RAM"] = f"{ram_gb} GB"
            info["Logical CPUs"] = data.get("NumberOfLogicalProcessors")
        gpu = subprocess.run(
            ["nvidia-smi", "--query-gpu=name,memory.total,memory.used,utilization.gpu",
             "--format=csv,noheader"],
            capture_output=True, text=True, timeout=5
        )
        if gpu.returncode == 0:
            info["GPU"] = gpu.stdout.strip()
        return "\n".join(f"{k}: {v}" for k, v in info.items())
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def get_env_var(name: str = "") -> str:
    """Get environment variable(s). Leave name empty to list all."""
    if name:
        return os.environ.get(name, f"{name} not set")
    return "\n".join(f"{k}={v}" for k, v in sorted(os.environ.items()))


@mcp.tool()
def get_clipboard() -> str:
    """Get current clipboard text content."""
    try:
        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command", "Get-Clipboard"],
            capture_output=True, text=True, encoding="utf-8"
        )
        return result.stdout.strip() or "(clipboard empty)"
    except Exception as e:
        return f"Error: {e}"


@mcp.tool()
def set_clipboard(text: str) -> str:
    """Set clipboard text content."""
    try:
        subprocess.run(
            ["powershell", "-NoProfile", "-Command", f"Set-Clipboard '{text}'"],
            capture_output=True, timeout=5
        )
        return f"Clipboard set to: {text[:100]}"
    except Exception as e:
        return f"Error: {e}"


if __name__ == "__main__":
    print("Starting Home AI MCP Server on http://0.0.0.0:8765/mcp")
    print("Tools: filesystem, shell, SSH, network, processes, system info")
    mcp.run(transport="http", host="0.0.0.0", port=8765)
