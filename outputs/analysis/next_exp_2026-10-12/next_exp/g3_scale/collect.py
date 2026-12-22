import json, glob, os, sys
from pathlib import Path as _Path; _REPO = str(_Path(__file__).resolve().parents[5])
root=_REPO+'/outputs/robodawn_colab'
rows=[]
for f in sorted(glob.glob(root+'/**/results.json', recursive=True)):
    d=json.load(open(f))
    rel=os.path.relpath(f, root)
    parts=rel.split('/')
    for e in d.get('episodes',[]):
        r=dict(file=rel, vm=parts[0], run=parts[2], task=d['task'], ep=e['episode_index'], seed=e.get('seed'),
               success=e['success'], turns=e['turns'], steps=e['steps_used'], step_limit=e.get('step_limit'),
               reason=e['finished_reason'], seconds=e.get('seconds'), model_seconds=e.get('model_seconds'),
               calls=e.get('model_calls'), ptok=e.get('prompt_tokens'), ctok=e.get('completion_tokens'),
               max_turns=d['agent_config'].get('max_turns'), max_tokens=d['agent_config'].get('max_tokens'))
        rows.append(r)
json.dump(rows, open(sys.argv[1],'w'), indent=0)
print(len(rows))
for r in rows: print(r['vm'], r['run'], r['task'], r['ep'], r['success'], r['turns'], r['steps'], r['step_limit'], r['reason'], r['calls'], r['max_turns'], r['max_tokens'], round(r['seconds'] or 0), round(r['model_seconds'] or 0))
