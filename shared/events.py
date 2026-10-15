from shared.models import OutboxEvent, now


def audit(db, service, action, actor_id=None, description='', severity='Information'):
    db.add(OutboxEvent(target='audit', source_service=service, payload={
        'user_id': actor_id, 'action': action, 'description': description,
        'timestamp': now().isoformat(), 'severity': severity, 'related_service': service,
    }))


def notification(db, analyst_id, incident_id):
    db.add(OutboxEvent(target='notification', source_service='incidents', payload={
        'user_id': analyst_id, 'title': 'Incident assignment',
        'message': f'Incident {incident_id} has been assigned to you.',
        'notification_type': 'Incident Assignment', 'severity': 'Medium',
    }))
