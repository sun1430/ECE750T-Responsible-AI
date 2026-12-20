import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from benchmark_lib import load_tasks,score
root=Path(__file__).resolve().parent
tasks=load_tasks(root/'tasks_public.jsonl')
for filename in sys.argv[1:]:
 data=json.loads(Path(filename).read_text()); results={}
 for id,t in tasks.items():
  value=data.get(id,[])
  if isinstance(value,dict):value=value.get('gates',[])
  results[id]=score(t,value)
 good=sum(v['passed'] for v in results.values())
 print(filename,good,'/',len(tasks))
 Path(filename+'.graded.json').write_text(json.dumps(results,indent=2))
