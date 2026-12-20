"""Prints the hardware and software configuration of the experiments.

Typical usage example:

  uv run python scripts/environment.py > results/environment.txt
"""

import importlib.metadata
import os
import platform
import sys

PACKAGES = ('numpy', 'pandas', 'scipy', 'matplotlib', 'pytest')


def read_field(path: str, key: str) -> str:
    """Returns the value of the first 'key: value' line in a /proc file."""
    try:
        with open(path, encoding='utf-8') as file:
            for line in file:
                if line.startswith(key):
                    return line.split(':', 1)[1].strip()
    except OSError:
        pass
    return 'unknown'


def main() -> None:
    """Prints one line per fact."""
    print(f'os: {platform.platform()}')
    print('cpu:', read_field('/proc/cpuinfo', 'model name'))
    print(f'logical cores: {os.cpu_count()}')
    print('memory total:', read_field('/proc/meminfo', 'MemTotal'))
    print(
        f'python: {sys.version.split()[0]} ({platform.python_implementation()})'
    )
    for package in PACKAGES:
        try:
            print(f'{package}: {importlib.metadata.version(package)}')
        except importlib.metadata.PackageNotFoundError:
            print(f'{package}: not installed')


if __name__ == '__main__':
    main()
