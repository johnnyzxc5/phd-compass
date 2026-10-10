"""Package the inspected public file list; never the private workspace or .git."""
import argparse
import hashlib
import json
import zipfile
from pathlib import Path
from check_release import ROOT, check


def package(destination):
    destination = Path(destination).expanduser().resolve()
    if destination.is_relative_to(ROOT):
        raise ValueError('Write the release ZIP outside the source repository')
    if destination.exists():
        raise ValueError('Release destination already exists; use a fresh name')
    files = check()
    destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destination, 'x', compression=zipfile.ZIP_DEFLATED) as archive:
        for relative in files:
            archive.write(ROOT / relative, 'phd-compass/' + relative)
    return {'release': str(destination), 'files': len(files), 'sha256': hashlib.sha256(destination.read_bytes()).hexdigest()}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(package(args.out), indent=2))
    except (ValueError, OSError) as error:
        raise SystemExit(str(error))
