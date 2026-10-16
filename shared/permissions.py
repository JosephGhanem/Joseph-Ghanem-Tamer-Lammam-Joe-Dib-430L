from shared.models import Role

# Object scope is enforced by the endpoint, in addition to these role permissions.
PERMISSIONS = {
    Role.ADMIN.value: ['users:manage', 'roles:manage', 'assets:manage', 'assets:history', 'incidents:manage', 'incidents:assign', 'incidents:notes', 'threats:manage', 'threats:search', 'logs:manage', 'reports:generate'],
    Role.ANALYST.value: ['assets:read_related', 'assets:search_related', 'incidents:read_assigned', 'incidents:status_assigned', 'incidents:notes_assigned', 'threats:read', 'threats:search', 'logs:read_specific', 'logs:search'],
    Role.EMPLOYEE.value: ['profile:read_own', 'profile:update_own', 'incidents:create_own', 'incidents:read_submitted'],
    Role.AUDITOR.value: ['users:read', 'assets:read', 'assets:search', 'incidents:read', 'threats:read', 'logs:read', 'logs:search', 'logs:by_user', 'reports:generate'],
}
