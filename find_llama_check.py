"""
Run: python find_llama_check.py <venv_path>
Search ENTIRE venv site-packages for llama-server binary not found
"""
import sys
import pathlib

venv = pathlib.Path(sys.argv[1])
base = venv / 'Lib' / 'site-packages'

print(f"Searching entire site-packages: {base}")
print()

found = False
for f in base.rglob('*.py'):
    try:
        c = f.read_bytes()
        if b'llama-server binary not found' in c:
            found = True
            text = c.decode('utf-8', errors='ignore')
            print(f"=== FOUND: {f.relative_to(base)} ===")
            for i, line in enumerate(text.splitlines(), 1):
                if 'llama-server' in line or 'llama_server' in line:
                    print(f"  {i:5d}: {line.rstrip()}")
            print()
    except Exception:
        pass

if not found:
    print("Not found in any .py file.")
    print("Checking .pyc files...")
    for f in base.rglob('*.pyc'):
        try:
            c = f.read_bytes()
            if b'llama-server binary not found' in c:
                found = True
                idx = c.find(b'llama-server binary not found')
                print(f"FOUND IN PYC: {f.relative_to(base)}")
                print(f"  Context: {c[max(0,idx-100):idx+200]}")
                print()
        except Exception:
            pass

if not found:
    print("Not found anywhere in site-packages.")
    print()
    print("Checking if it comes from Ollama itself (not Open WebUI)...")
    import subprocess
    result = subprocess.run(['ollama', 'serve', '--help'], capture_output=True, text=True, timeout=5)
    print("ollama serve --help:", result.stdout[:500], result.stderr[:500])
