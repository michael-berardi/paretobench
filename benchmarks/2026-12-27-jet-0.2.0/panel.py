"""Jet-only local-engine panel. Standard library only; see README for the protocol."""
import concurrent.futures
import datetime
import hashlib
import json
import os
import socket
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request

VERSION = '0.2.0'
PORT = int(os.environ.get('PORT', '19387'))
BASE = f'http://127.0.0.1:{PORT}'
CLOCK = time.perf_counter


def prompt(case, rnd, stream=0):
    # Distinct first user token for each request; no earlier work reused beyond the chat wrapper.
    key = 100 * rnd + 10 * CASES.index(case) + stream
    tag = f'{key} is the ticket ID. Do not mention it in your answer.\n'
    if case in ('prefill', 'long'):
        rows = ''.join(f'Station {i:03d}: northbound train, platform four, departs at noon.\n'
                       for i in range(170 if case == 'prefill' else 357))
        question = ('Which platform serves station 129 at noon?' if case == 'prefill' else
                    'According to this timetable, which platform does the northbound train at station 129 leave from?')
        return tag + rows + question
    if case == 'refactor':
        code = ''.join(f'pub fn sum_{i}(items: &[i64]) -> i64 {{\n    items.iter().sum()\n}}\n\n'
                       for i in range(32))
        return tag + 'Rename items to values in every function. Return the complete Rust source, without fences or commentary.\n' + code
    return tag + {
        'warm': 'Name three large cities in Brazil.',
        'ttft': 'In two clear sentences, tell me why an ordinary metal spoon feels colder than a wooden spoon on the same kitchen counter.',
        'prose': 'Write a 900-word article for a general audience about how ocean currents shape the climate of coastal cities. Give specific examples.',
        'rust': 'Implement a generic bounded LRU cache in Rust with unit tests and a short example. Explain your choice of data structures.',
        'python': 'Implement a Python command line CSV summarizer with missing-value handling, per-column statistics and tests. Include the complete code.',
        'four': 'Write a 700-word guide for first-time visitors to ' + CITIES[stream] + '. Explain the history of each stop.',
        'eight': 'Write a 700-word walking tour of ' + CITIES[stream] + '. Include local food and architecture.',
    }[case]


CITIES = ['Lisbon', 'Tokyo', 'Vienna', 'Lima', 'Seoul', 'Rome', 'Dakar', 'Sydney']
CASES = ['warm', 'ttft', 'prose', 'rust', 'python', 'refactor', 'four', 'eight', 'prefill', 'long']


def request(case, rnd, stream=0, gate=None):
    limit = {'warm': 12, 'prefill': 8, 'long': 8, 'ttft': 16, 'four': 256, 'eight': 256}.get(case, 512)
    body = dict(messages=[{'role': 'user', 'content': prompt(case, rnd, stream)}],
                temperature=0, max_tokens=limit, stream=True,
                stream_options={'include_usage': True}, chat_template_kwargs={'enable_thinking': False})
    req = urllib.request.Request(BASE + '/v1/chat/completions', json.dumps(body).encode(),
                                 {'Content-Type': 'application/json'})
    if gate:
        gate.wait(timeout=10)
    t0 = CLOCK()
    first = last = usage = None
    text = []
    with urllib.request.urlopen(req, timeout=120) as response:
        for line in response:
            if not line.startswith(b'data:'):
                continue
            data = line[5:].strip()
            if data == b'[DONE]':
                break
            event = json.loads(data)
            if 'error' in event:
                raise RuntimeError(event['error'])
            usage = event.get('usage') or usage
            for choice in event.get('choices', []):
                delta = choice.get('delta', {})
                if delta.get('reasoning_content') or delta.get('reasoning'):
                    raise RuntimeError('thinking enabled')
                if delta.get('content'):
                    last = CLOCK()
                    first = first or last
                    text.append(delta['content'])
    end = CLOCK()
    if not usage or not first or not usage['completion_tokens']:
        raise RuntimeError('missing usage or text')
    return dict(start=t0, first=first, last=last, end=end, prompt=usage['prompt_tokens'],
                completion=usage['completion_tokens'], cached=(usage.get('prompt_tokens_details') or {}).get('cached_tokens'),
                output_sha256=hashlib.sha256(''.join(text).encode()).hexdigest())


def measure(case, rnd):
    count = {'four': 4, 'eight': 8}.get(case, 1)
    gate = threading.Barrier(count)
    with concurrent.futures.ThreadPoolExecutor(count) as pool:
        futures = [pool.submit(request, case, rnd, i, gate) for i in range(count)]
        samples = [f.result() for f in futures]
    start = min(r['start'] for r in samples)
    for row in samples:
        for k in ('start', 'first', 'last', 'end'):
            row[k] -= start
    return samples


def command():
    return ['jet', 'serve', '--draft-model', os.environ['DRAFT'], '-m', os.environ['MODEL'],
            '-c', '32768', '-np', '8', '--port', str(PORT)]


def run(rnd, out):
    def record(case, **fields):
        row = dict(task_set='local-engine-v1', pb_version='0.10.0', harness_version=VERSION,
                   timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                   engine="jet", round=rnd, case=case, **fields)
        out.write(json.dumps(row) + '\n')
        out.flush()
        print('jet', rnd, case, fields.get('seconds', ''), flush=True)

    with socket.socket() as check:
        check.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        check.bind(('127.0.0.1', PORT))
    url = BASE + '/health'
    start = CLOCK()
    server = subprocess.Popen(command(), stdout=sys.stderr)
    try:
        while CLOCK() - start < 240:
            if server.poll() is not None:
                raise RuntimeError('server exited during launch')
            try:
                with urllib.request.urlopen(url, timeout=2) as r:
                    if r.status == 200:
                        break
            except (OSError, urllib.error.URLError):
                pass
            time.sleep(.1)
        else:
            raise TimeoutError('server not ready')
        record('start', seconds=CLOCK() - start, load1=os.getloadavg()[0])
        for case in CASES:
            record(case, samples=measure(case, rnd))
    finally:
        server.terminate()
        try:
            server.wait(timeout=30)
        except subprocess.TimeoutExpired:
            server.kill()
            server.wait()


if __name__ == '__main__':
    reported = subprocess.check_output(['jet', '--version'], text=True, stderr=subprocess.STDOUT).strip()
    if reported != 'jet ' + VERSION:
        raise SystemExit(f'Expected Jet {VERSION}, found {reported}')
    with open(sys.argv[1], 'x') as output:
        for rnd in range(1, 4):
            if rnd > 1:
                time.sleep(5)
            run(rnd, output)
