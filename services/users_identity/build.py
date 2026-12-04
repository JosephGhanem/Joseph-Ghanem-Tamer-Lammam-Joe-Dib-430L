from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from scripts.sprint2.build_tasks import build, dependencies, package
from pybuilder.core import Author, use_plugin

use_plugin('core')
name = 'joseph-users-identity'
version = '2.0.0'
authors = [Author('Joseph Ghanem', '')]
default_task = 'package'
