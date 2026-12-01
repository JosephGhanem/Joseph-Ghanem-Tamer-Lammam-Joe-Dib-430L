"""PyBuilder tasks for the service packages in this shared-source repository."""
from pathlib import Path
import tarfile

from pybuilder.core import depends, init, task

ROOT = Path(__file__).resolve().parents[2]


@init
def dependencies(project):
    for requirement in (ROOT / 'requirements.txt').read_text().splitlines():
        if requirement and not requirement.startswith('#') and requirement != 'pytest':
            project.depends_on(requirement)


def sources(project):
    service = Path(project.basedir).name
    return sorted([
        *(ROOT / 'services' / service).glob('*.py'),
        *(ROOT / 'shared').glob('*.py'),
        ROOT / 'services/__init__.py',
    ])


@task
def build(project, logger):
    for path in sources(project):
        compile(path.read_bytes(), str(path.relative_to(ROOT)), 'exec')
    logger.info('Compiled service and shared Python sources for %s', project.name)


@task
@depends(build)
def package(project, logger):
    target = Path(project.basedir) / 'target'
    target.mkdir(exist_ok=True)
    artifact = target / f'{project.name}-{project.version}.tar.gz'
    with tarfile.open(artifact, 'w:gz') as archive:
        for path in [*sources(project), ROOT / 'requirements.lock.txt']:
            archive.add(path, arcname=str(path.relative_to(ROOT)))
    logger.info('Created %s', artifact)
