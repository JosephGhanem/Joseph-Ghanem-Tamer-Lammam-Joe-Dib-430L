"""Run all nine services, or only Joe's three when dependencies already run."""
import argparse
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--joe-only', action='store_true')
    options = parser.parse_args()
    services = [('vulnerabilities', 8007), ('notifications', 8008), ('playbooks', 8009)]
    if not options.joe_only:
        services = [('users_identity', 8001), ('assets', 8002), ('incidents', 8003),
                    ('threat_intelligence', 8004), ('audit_logging', 8005), ('security_reports', 8006)] + services
    processes = []
    try:
        for service, port in services:
            processes.append(subprocess.Popen([sys.executable, '-m', 'uvicorn', f'services.{service}.main:app',
                                               '--host', '127.0.0.1', '--port', str(port)], cwd=ROOT))
        if not options.joe_only:
            processes.append(subprocess.Popen([sys.executable, '-m', 'scripts.tamer_audit_worker'], cwd=ROOT))
        while True:
            if any(process.poll() is not None for process in processes):
                raise SystemExit('A service exited; check logs and occupied ports.')
            time.sleep(.5)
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
