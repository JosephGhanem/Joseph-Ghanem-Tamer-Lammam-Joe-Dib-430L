"""Deliver pending outbox events; repeat periodically. No teammate service is implemented here."""
import argparse
import httpx
from sqlalchemy import func, select
from shared.config import settings
from shared.db import SessionLocal
from shared.models import OutboxEvent, now


def deliver(limit=100):
    cfg = settings()
    result = {'delivered': 0, 'failed': 0, 'unconfigured': 0}
    with SessionLocal() as db, httpx.Client(timeout=cfg.integration_timeout) as client:
        configured = [name for name, url in [('audit', cfg.audit_url), ('notification', cfg.notification_url)] if url]
        result['unconfigured'] = db.scalar(select(func.count()).select_from(OutboxEvent).where(OutboxEvent.delivered_at.is_(None), OutboxEvent.target.not_in(configured)))
        # Lock each batch to avoid concurrent workers delivering the same rows.
        events = db.scalars(select(OutboxEvent).where(OutboxEvent.delivered_at.is_(None), OutboxEvent.target.in_(configured)).order_by(OutboxEvent.id).limit(limit).with_for_update(skip_locked=True)).all()
        for event in events:
            url = cfg.audit_url if event.target == 'audit' else cfg.notification_url
            if not url:
                result['unconfigured'] += 1
                continue
            event.attempts += 1
            try:
                response = client.post(url, json=event.payload, headers={'X-Service-Key': cfg.service_secret, 'Idempotency-Key': f'joseph-{event.id}'})
                response.raise_for_status()
            except httpx.HTTPError as exc:
                event.last_error = f'{type(exc).__name__}: delivery failed'
                result['failed'] += 1
            else:
                event.delivered_at = now()
                event.last_error = None
                result['delivered'] += 1
        db.commit()
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--limit', type=int, default=100, choices=range(1, 1001), metavar='1..1000')
    print(deliver(parser.parse_args().limit))
