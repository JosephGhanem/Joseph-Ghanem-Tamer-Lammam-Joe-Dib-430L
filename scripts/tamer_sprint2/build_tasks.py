"""Build and package assigned service modules from the repository layout."""
from pathlib import Path
import tarfile

from pybuilder.core import depends, init, task

ROOT = Path(__file__).resolve().parents[2]


@init
def dependencies(project):
    for line in (ROOT / 'requirements.txt').read_text().splitlines():
        if line and not line.startswith('#'):
            if line == 'pytest':
                project.build_depends_on(line)
            else:
                project.depends_on(line)


def sources(project):
    service = Path(project.basedir).name
    common = ['tamer_common.py']
    if service in ('vulnerabilities', 'notifications', 'playbooks'):
        common = ['joe_common.py', 'joe_readiness.py']
    files = [
        ROOT / 'services/__init__.py',
        *(ROOT / 'services' / module for module in common),
        *sorted((ROOT / 'shared').glob('*.py')),
        *(path for path in sorted((ROOT / 'services' / service).glob('*.py'))
          if path.name != 'build.py' and not path.name.startswith('test_')),
    ]
    if service == 'security_reports':
        files.extend(ROOT / 'services' / path for path in (
            'audit_logging/__init__.py', 'audit_logging/models.py', 'audit_logging/schemas.py',
            'threat_intelligence/__init__.py', 'threat_intelligence/models.py',
            'threat_intelligence/schemas.py', 'threat_intelligence/analytics.py',
        ))
    return files


@task
def build(project, logger):
    for path in sources(project):
        compile(path.read_bytes(), str(path.relative_to(ROOT)), 'exec')
    logger.info('Compiled %s sources', project.name)


@task
@depends(build)
def package(project, logger):
    target = Path(project.basedir) / 'target'
    target.mkdir(exist_ok=True)
    artifact = target / f'{project.name}-{project.version}.tar.gz'
    with tarfile.open(artifact, 'w:gz') as archive:
        for path in [*sources(project), ROOT / 'requirements.lock.txt']:
            archive.add(path, arcname=str(path.relative_to(ROOT)))
    logger.info('Wrote %s', artifact)
