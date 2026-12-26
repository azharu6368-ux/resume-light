"""Reproduce a stale result after a pause with no network, account, or real data."""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

tool = Path(__file__).with_name('checkpoint.py').resolve()


def run(*options, rejected=False):
    result = subprocess.run([sys.executable, '-X', 'utf8', str(tool), 'orders', *options],
                            cwd=folder, text=True, encoding='utf8', capture_output=True)
    if result.returncode != (2 if rejected else 0):
        raise RuntimeError(result.stderr or result.stdout)
    return result.stderr if rejected else result.stdout


with tempfile.TemporaryDirectory() as folder:
    path = Path(folder) / 'paid.csv'
    before = b'id,paid\nA,5400\nB,3900\n'
    after = b'id,paid\nA,3900\nB,5400\n'
    path.write_bytes(before)
    original = path.stat()
    notes = ['--goal', 'Match each order', '--done', 'Both orders matched', '--next', 'Verify receipt']
    hold = ['--pending', 'Report delivery']
    run(*notes, *hold, '--file', path.name)
    assert 'unchanged 1 of 1' in run()
    path.write_bytes(after)
    os.utime(path, ns=(original.st_atime_ns, original.st_mtime_ns))
    assert path.stat().st_size == original.st_size and path.stat().st_mtime_ns == original.st_mtime_ns
    amounts = lambda data: [int(row.split(b',')[1]) for row in data.splitlines()[1:]]
    assert sum(amounts(before)) == sum(amounts(after)) == 9300
    assert [b-a for a,b in zip(amounts(before), amounts(after))] == [-1500, 1500]
    state = run()
    assert 'CHANGED paid.csv' in state and 'HOLD' in state
    print('Same total INR 9,300, same size, same saved time. Two allocations changed.')
    print(state)
    assert '--reviewed' in run(*notes, *hold, rejected=True)
    assert '--resolved' in run(*notes, '--reviewed', rejected=True)
    corrected = ['--goal', 'Match each order', '--done', 'Two mismatches found', '--next', 'Review both rows']
    assert 'HOLD' in run(*corrected, *hold, '--reviewed')
    assert 'HOLD' not in run(*corrected, '--resolved')
    path.unlink()
    assert 'UNAVAILABLE paid.csv' in run()
    print('PASS. File review and delivery confirmation are separate. No report was sent.')
