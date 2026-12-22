"""Prints the hardware and software configuration of the experiments.

Typical usage example:

  uv run python scripts/environment.py > results/environment.txt
"""

import importlib.metadata
import os
import platform
import subprocess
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


def read_sysctl(key: str) -> str:
    """Returns the value of a macOS sysctl key."""
    try:
        return subprocess.run(
            ['sysctl', '-n', key], capture_output=True, text=True, check=True
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return 'unknown'


def main() -> None:
    """Prints one line per fact."""
    if sys.platform == 'darwin':
        cpu = read_sysctl('machdep.cpu.brand_string')
        memory = read_sysctl('hw.memsize') + ' B'
    else:
        cpu = read_field('/proc/cpuinfo', 'model name')
        memory = read_field('/proc/meminfo', 'MemTotal')
    print(f'os: {platform.platform()}')
    print('cpu:', cpu)
    print(f'logical cores: {os.cpu_count()}')
    print('memory total:', memory)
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
