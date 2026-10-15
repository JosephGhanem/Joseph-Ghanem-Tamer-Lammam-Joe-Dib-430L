from shared.models import Role

# Object scope is enforced by the endpoint, in addition to these role permissions.
PERMISSIONS = {
    Role.ADMIN.value: ['users:manage', 'roles:manage', 'assets:manage', 'assets:history', 'incidents:manage', 'incidents:assign', 'incidents:notes'],
    Role.ANALYST.value: ['assets:read_related', 'assets:search_related', 'incidents:read_assigned', 'incidents:status_assigned', 'incidents:notes_assigned'],
    Role.EMPLOYEE.value: ['profile:read_own', 'profile:update_own', 'incidents:create_own', 'incidents:read_submitted'],
    Role.AUDITOR.value: ['users:read', 'assets:read', 'assets:search', 'incidents:read'],
}
