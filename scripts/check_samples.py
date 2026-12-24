"""Confirm sample membership and published study-cell means without coordinates."""
import csv
from collections import defaultdict, Counter
from math import fsum, isclose
from pathlib import Path

HERE = Path(__file__).resolve().parents[1] / 'metadata'


def read(name):
    with (HERE / name).open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def main():
    samples = read('samples.csv')
    cells = read('study_cells.csv')
    projects = read('projects.csv')
    if len(set(s['sample_id'] for s in samples)) != len(samples) or len(samples) != 12499:
        raise ValueError('Sample IDs or counts differ')
    if len(set(c['id0'] for c in cells)) != len(cells) or len(cells) != 3634:
        raise ValueError('Study-cell IDs or counts differ')
    grouped = defaultdict(list)
    for s in samples:
        grouped[s['id0'],s['project']].append(float(s['richness_10000']))
    for c in cells:
        vals = grouped.pop((c['id0'],c['project']))
        if len(vals) != int(c['n_samples']) or not isclose(
                fsum(vals)/len(vals), float(c['richness_10000']), rel_tol=0, abs_tol=1e-10):
            raise ValueError('Study-cell mean or count differs for ' + c['id0'])
    if grouped or len(projects) != 160:
        raise ValueError('Unmatched records')
    for data, key in [(samples,'samples'),(cells,'study_cells')]:
        counts = Counter(r['project'] for r in data)
        if counts != {p['project']: int(p[key]) for p in projects}:
            raise ValueError('Project totals differ for ' + key)
    print('Verified 12,499 samples, 3,634 study-cells and 160 projects.')


if __name__ == '__main__':
    main()
