from shared.models import OutboxEvent, now


def alert(db, service, user_id, kind, severity, title, message):
    db.add(OutboxEvent(target='notification', source_service=service, payload={
        'user_id': user_id, 'title': title, 'message': message,
        'notification_type': kind, 'severity': severity,
    }))


def audit(db, service, action, actor_id=None, description='', severity='Information'):
    db.add(OutboxEvent(target='audit', source_service=service, payload={
        'user_id': actor_id, 'action': action, 'description': description,
        'timestamp': now().isoformat(), 'severity': severity, 'related_service': service,
    }))
    # Known-account security events and important account changes become alerts.
    # Unknown login names have no recipient; never invent an account for them.
    if service == 'users' and actor_id is not None:
        if action == 'login_failed':
            alert(db, service, actor_id, 'Security Alert', 'High',
                  'Unsuccessful sign-in', 'An unsuccessful sign-in was recorded for your account.')
        elif action in ('user_registered', 'role_updated', 'account_status_updated'):
            alert(db, service, actor_id, 'System Notification', 'Low',
                  'Account management event', 'An account management operation was recorded. Review the security audit for details.')


def notification(db, analyst_id, incident_id):
    db.add(OutboxEvent(target='notification', source_service='incidents', payload={
        'user_id': analyst_id, 'title': 'Incident assignment',
        'message': f'Incident {incident_id} has been assigned to you.',
        'notification_type': 'Incident Assignment', 'severity': 'Medium',
    }))
