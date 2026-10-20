"""Start Tamer's services and their full team dependencies, plus event delivery."""
import argparse
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--tamer-only', action='store_true', help='Use separately running Joseph and Joe services')
    parser.add_argument('--without-joe', action='store_true', help='Use separately running Joe services')
    options = parser.parse_args()
    services = [('threat_intelligence',8004),('audit_logging',8005),('security_reports',8006)]
    if not options.tamer_only:
        services = [('users_identity',8001),('assets',8002),('incidents',8003)] + services
        if not options.without_joe:
            services += [('vulnerabilities',8007),('notifications',8008),('playbooks',8009)]
    processes = []
    try:
        for service,port in services:
            processes.append(subprocess.Popen([sys.executable,'-m','uvicorn',f'services.{service}.main:app',
                                               '--host','127.0.0.1','--port',str(port)],cwd=ROOT))
        processes.append(subprocess.Popen([sys.executable,'-m','scripts.tamer_audit_worker'],cwd=ROOT))
        while True:
            if any(process.poll() is not None for process in processes):
                raise SystemExit('A process exited. Check its output and port availability; the group is stopping.')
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
