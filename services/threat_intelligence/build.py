from pathlib import Path
import sys

from pybuilder.core import Author, use_plugin

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from scripts.tamer_sprint2.build_tasks import build, dependencies, package

use_plugin('core')
name = 'tamer-threat_intelligence'
version = '2.0.0'
authors = [Author('Tamer Lammam', '')]
default_task = 'package'
