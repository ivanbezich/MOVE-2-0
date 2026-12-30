"""Run from MOVE Common with an existing disposable G5 lab as sole argument."""
import contextlib
import io
import json
import multiprocessing as mp
import shutil
import sys
import tempfile
from pathlib import Path
import yaml
from threading import BrokenBarrierError

def worker(root, side, gate, output, lock):
    sys.path.insert(0, str(root))
    import mc_transition as mc
    def call(action, item, *args):
        opts = mc.build_parser().parse_args([action, '--root', str(root), '--item-id', item,
            '--session-id', 'test-'+side, '--harness', 'cli', *args])
        guard = lock if lock is not None and item != 'OI-controlled' else contextlib.nullcontext()
        with guard, contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            try:
                return str(getattr(mc, 'cmd_'+action)(opts))
            except (ValueError, OSError) as exc:
                return type(exc).__name__
    item = 'OI-test-'+side
    gate.wait()
    assert call('claim', item) == '0'
    for v in range(1, 21):
        gate.wait()
        assert call('transition', item, '--to-lane', 'ready' if v%2 else 'backlog',
                    '--expected-version', str(v), '--idempotency-key', f'g5-{side}-{v}') == '0'
    gate.wait()
    assert call('claim', 'OI-test-'+('B' if side=='A' else 'A')) == '1'
    gate.wait()
    results = []
    for i in range(30):
        gate.wait()
        results.append(call('claim', f'OI-race-{i}'))
    original = mc.read_lease
    gate.wait()
    def synchronized_read(path):
        result = original(path)
        # The repaired lock keeps the second reader out. Bound the wait so
        # the first reader can finish even when the second is excluded.
        try:
            gate.wait(timeout=0.4)
        except BrokenBarrierError:
            pass
        return result
    mc.read_lease = synchronized_read
    forced = call('claim','OI-controlled')
    output.put((side, results, forced))

if __name__ == '__main__':
    lab = Path(sys.argv[1]).resolve(strict=True)
    assert lab.parent == Path(tempfile.gettempdir()).resolve() and lab.name.startswith('move-g5-')
    assert not (lab/'.git').exists() and __debug__
    with tempfile.TemporaryDirectory(dir=lab) as d:
        root = Path(d)
        shutil.copyfile('scripts/mc_transition.py',root/'mc_transition.py')
        shutil.copyfile('scripts/mc_storage.py',root/'mc_storage.py')
        schemas = root/'config/schema'
        schemas.mkdir(parents=True)
        for name in ['work-item.schema.json','continuity-event.schema.json']:
            shutil.copyfile(Path('config/schema')/name,schemas/name)
        items = root/'continuity/items'
        items.mkdir(parents=True)
        for suffix in ['test-A','test-B','controlled']+[f'race-{i}' for i in range(30)]:
            key='OI-'+suffix
            data=dict(item_id=key,layer='layer-1',workspace_id='move-common',plane='personal',
                privacy_tier='tier-0-public',priority='P2-medium',title='Synthetic G5 '+suffix,
                lane='backlog',phase='CONCEIVE',gate_status='PENDING',wip_weight=0,
                accountable_role='davinci',needs_ivan=False,builder_session_id=None,
                reviewer_session_id=None,blueprint_ref=None,receipt_ref=None,depends_on=[],
                updated_at='2026-12-14T00:00:00Z',version=1)
            (items/(key+'.yaml')).write_text(json.dumps(data))
        gate,output=mp.Barrier(2,timeout=15),mp.Queue()
        lock = mp.Lock() if '--serialized' in sys.argv else None
        workers=[mp.Process(target=worker,args=(root,s,gate,output,lock)) for s in 'AB']
        for p in workers: p.start()
        for p in workers: p.join(60)
        assert all(p.exitcode==0 for p in workers)
        a,b=sorted(output.get(timeout=2) for p in workers)
        events=[]
        bad=0
        for line in (root/'continuity/events.jsonl').read_text().splitlines():
            try: events.append(json.loads(line))
            except ValueError: bad+=1
        print('malformed',bad,'unique IDs',len({e['event_id'] for e in events}))
        for side in 'AB':
            key='OI-test-'+side
            assert yaml.safe_load((items/(key+'.yaml')).read_text())['version']==21
            actual=[(e['idempotency_key'],e['new_state']['version']) for e in events if e['item_id']==key]
            expected=[(f'g5-{side}-{v}',v+1) for v in range(1,21)]
            print(side,'ordered',actual==expected,'missing',sorted(set(expected)-set(actual)))
            assert actual == expected
        pairs=list(zip(a[1],b[1]))
        print('events',len(events),'versions 21/21, established conflicts rejected 2/2')
        print('unforced claim exit pairs', {pair:pairs.count(pair) for pair in sorted(set(pairs))})
        owner=json.loads((root/'continuity/leases/OI-controlled.lease.json').read_text())['session_id']
        print('controlled exits',a[2],b[2],'final owner',owner)
        assert not bad and len(events)==len({e['event_id'] for e in events})==40
        for i,pair in enumerate(pairs):
            assert sorted(pair)==['0','1']
            lease=json.loads((root/f'continuity/leases/OI-race-{i}.lease.json').read_text())
            assert lease['session_id']=='test-'+('A' if pair[0]=='0' else 'B')
        assert sorted([a[2],b[2]])==['0','1']
        assert owner=='test-'+('A' if a[2]=='0' else 'B')
