"""Restore and verify v1.0.0 rasters from a complete repository snapshot."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAPS = ROOT / 'maps'
MODELS = ('Ensemble', 'RF17', 'IDW', 'LocalOK')


def stream(paths, output=None):
    digest = hashlib.sha256()
    size = 0
    for part in paths:
        with part.open('rb') as src:
            for chunk in iter(lambda: src.read(1048576), b''):
                size += len(chunk)
                digest.update(chunk)
                if output is not None:
                    output.write(chunk)
    return size, digest.hexdigest()


def restore(dest, model=None, verify=False):
    entries = json.loads((MAPS / 'manifest.json').read_text(encoding='utf-8'))
    expected = {f'{m}_richness_{g}.tif' for m in MODELS for g in ('0p01','0p1','0p5')}
    if {r['name'] for r in entries} != expected or len(entries) != len(expected):
        raise ValueError('Unexpected map catalogue')
    for item in entries:
        name = item['name']
        if model and not name.startswith(model + '_'):
            continue
        target = dest / name
        parts = [(ROOT / p).resolve() for p in item['parts']]
        if not parts or not all(MAPS in p.parents for p in parts):
            raise ValueError('Expected source files under maps/')
        ref = (item['bytes'], item['sha256'])
        if verify or target.exists():
            if stream(parts) != ref:
                raise ValueError('Source file verification failed for ' + name)
            if not verify and stream([target]) != ref:
                raise FileExistsError('Refusing to overwrite ' + str(target))
        else:
            dest.mkdir(exist_ok=True, parents=True)
            partial = target.with_suffix('.tif.partial')
            with partial.open('xb') as out:
                digest = stream(parts, out)
            if digest != ref or stream([partial]) != ref:
                raise ValueError('Verification failed for ' + name)
            partial.rename(target)
        print('Verified', name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path('rasters'))
    parser.add_argument('--model', choices=MODELS)
    parser.add_argument('--verify-only', action='store_true')
    args = parser.parse_args()
    restore(args.output, args.model, args.verify_only)
