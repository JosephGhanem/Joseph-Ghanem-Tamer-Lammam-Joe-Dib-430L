"""Run the notification reminder detector at a fixed polling interval."""
import logging
import time

from sqlalchemy.exc import SQLAlchemyError

from services.notifications.overdue import issue_reminders
from shared.db import SessionLocal


def main():
    logging.basicConfig(level=logging.INFO)
    while True:
        try:
            with SessionLocal() as db:
                result = issue_reminders(db)
            if result['created']:
                logging.info('Created %d overdue alert reminders', result['created'])
        except SQLAlchemyError:
            logging.warning('Reminder scan failed, will retry')
        time.sleep(30)


if __name__ == '__main__':
    main()
