"""Start all three independent local HTTP services; Ctrl-C stops the group."""
import subprocess
import sys
import time
from pathlib import Path

SERVICES = [('users_identity', 8001), ('assets', 8002), ('incidents', 8003)]


def main():
    processes = []
    try:
        for name, port in SERVICES:
            processes.append(subprocess.Popen([sys.executable, '-m', 'uvicorn', f'services.{name}.main:app', '--host', '127.0.0.1', '--port', str(port)], cwd=Path(__file__).resolve().parents[1]))
        while True:
            for process in processes:
                if process.poll() is not None:
                    raise SystemExit(f'A service exited with code {process.returncode}')
            time.sleep(0.5)
    except KeyboardInterrupt:
        pass
    finally:
        for process in processes:
            if process.poll() is None:
                process.terminate()
        for process in processes:
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


if __name__ == '__main__':
    main()
