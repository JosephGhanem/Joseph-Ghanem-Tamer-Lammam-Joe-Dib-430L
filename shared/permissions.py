from shared.models import Role

# Object scope is enforced by the endpoint, in addition to these role permissions.
PERMISSIONS = {
    Role.ADMIN.value: ['users:manage', 'roles:manage', 'assets:manage', 'assets:history', 'incidents:manage', 'incidents:assign', 'incidents:notes', 'threats:manage', 'threats:search', 'logs:manage', 'reports:generate'],
    Role.ANALYST.value: ['assets:read_related', 'assets:search_related', 'incidents:read_assigned', 'incidents:status_assigned', 'incidents:notes_assigned', 'threats:read', 'threats:search', 'logs:read_specific', 'logs:search'],
    Role.EMPLOYEE.value: ['profile:read_own', 'profile:update_own', 'incidents:create_own', 'incidents:read_submitted'],
    Role.AUDITOR.value: ['users:read', 'assets:read', 'assets:search', 'incidents:read', 'threats:read', 'logs:read', 'logs:search', 'logs:by_user', 'reports:generate'],
}

# Joe's endpoint checks enforce these permissions and object ownership.
PERMISSIONS[Role.ADMIN.value] += ['vulnerabilities:manage', 'notifications:manage', 'playbooks:manage', 'actions:manage']
PERMISSIONS[Role.ANALYST.value] += ['vulnerabilities:read', 'vulnerabilities:update', 'vulnerabilities:search', 'notifications:read_own', 'notifications:read_status_own', 'notifications:search_own', 'playbooks:read', 'actions:add', 'actions:update_assigned']
PERMISSIONS[Role.EMPLOYEE.value] += ['notifications:read_own', 'notifications:read_status_own']
PERMISSIONS[Role.AUDITOR.value] += ['vulnerabilities:read', 'vulnerabilities:search', 'notifications:read', 'notifications:search', 'playbooks:read']
