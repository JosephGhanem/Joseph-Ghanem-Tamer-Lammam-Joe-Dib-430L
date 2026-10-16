"""Deliver transactional audit events repeatedly; stop with Ctrl-C."""
import time

from scripts.deliver_events import deliver


def main():
    try:
        while True:
            result = deliver()
            if result['delivered'] or result['failed']:
                print('Outbox:', result, flush=True)
            time.sleep(1)
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
