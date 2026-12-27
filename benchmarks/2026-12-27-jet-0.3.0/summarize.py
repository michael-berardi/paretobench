"""Rebuild this series from recorded local SSE timings, without starting servers."""
import json
import statistics
import sys
from pathlib import Path

from panel import CASES, VERSION

METRICS = {
    'prose': 'Prose, tok/s', 'rust': 'Rust, tok/s', 'python': 'Python, tok/s',
    'refactor': 'Rust refactor, tok/s', 'four': 'Four streams total, tok/s',
    'eight': 'Eight streams total, tok/s', 'prefill': 'Prompt (~3.3k), tok/s',
    'long': 'Prompt (~6.8k), tok/s', 'ttft': 'First text, ms',
    'start': 'Process to ready, s', 'size': 'Install excluding models, MB',
}


def score(row):
    case = row['case']
    if case == 'start':
        return row['seconds']
    if row.get('status') == 'context limit' and case == 'long':
        return None
    samples = row['samples']
    if len(samples) != {'four': 4, 'eight': 8}.get(case, 1):
        raise ValueError('incorrect stream count')
    for s in samples:
        if not (0 <= s['start'] < s['first'] <= s['last'] <= s['end'] and s['completion'] > 0):
            raise ValueError('invalid timing or token count')
    if len(samples) > 1:
        return sum(s['completion'] for s in samples) / max(s['end'] for s in samples)
    s = samples[0]
    if case == 'ttft':
        return s['first'] * 1000
    if case in ('prefill', 'long'):
        return s['prompt'] / s['first']
    return (s['completion'] - 1) / (s['last'] - s['first'])


def summarize(rows, baselines):
    data = {}
    for row in rows:
        name, rnd, case = row['engine'], row['round'], row['case']
        key = name, rnd, case
        if name != 'jet' or row['harness_version'] != VERSION or row['task_set'] != 'local-engine-v1' or key in data:
            raise ValueError(f'mixed versions or duplicate {key}')
        data[key] = score(row)
    expected = {(e, i, c) for e in ['jet'] for i in range(1, 4) for c in ['start', *CASES]}
    if data.keys() != expected:
        raise ValueError('incomplete or unexpected panel')
    result = {}
    for case in METRICS:
        values = ([8160888 / 1e6] if case == 'size' else
                  [data['jet', i, case] for i in range(1, 4)])
        result[case] = {'jet': {'values': values, 'mean': statistics.mean(values)}}
        for engine in ['splash', 'llama']:
            result[case][engine] = {'mean': baselines['means'][engine][case],
                                    'archived': baselines['date'], 'version': baselines['versions'][engine]}
    return result


def main(directory):
    with (directory / 'rows.jsonl').open() as file:
        result = summarize(map(json.loads, file), json.loads(Path(__file__).with_name('baselines.json').read_text()))
    (directory / 'summary.json').write_text(json.dumps(result, indent=2) + '\n')
    lines = ['# Local inference on Apple M5 Max', '',
             'Three-run means on Apple M5 Max (32-core GPU, 36 GB, macOS 27.0.1). Jet 0.3.0 measured Dec 27, 2026; stock Splash 1.9.0 and llama.cpp 1.2.0 controls measured Dec 26, 2026. [Conditions and reproduction](README.md).', '',
             '| Workload | Jet 0.3.0 | Splash 1.9.0 | llama.cpp 1.2.0 |', '|---|---:|---:|---:|']
    for case, label in METRICS.items():
        values = [result[case][e]['mean'] for e in ['jet', 'splash', 'llama']]
        cells = ['Context limit' if v is None else f'{v:,.1f}' for v in values]
        lines.append('| ' + ' | '.join([label, *cells]) + ' |')
    (directory / 'summary.md').write_text('\n'.join(lines) + '\n')


if __name__ == '__main__':
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd())
