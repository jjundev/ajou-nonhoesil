from pathlib import Path
from scripts.lab.place_search import load
from scripts.lab.netlist_parser import parse_netlist
from scripts.lab import assembly
ROOT=Path(__file__).resolve().parents[1]
FOLDER=ROOT/'보고서/실험07/결선도'
TITLES=['보드·U1 전원 준비', *[f'U{u} 입력 고정 {part}/3' for u in (2,3,4) for part in (1,2,3)], '위쪽 LED 준비','아래쪽 LED 준비']
def norm(x):
 if isinstance(x,dict): return {repr(k):norm(v) for k,v in x.items()}
 if isinstance(x,(set,frozenset)):return sorted([norm(v) for v in x],key=repr)
 if isinstance(x,(tuple,list)):return [norm(v) for v in x]
 return x

def test_e07_exactly_twelve_preparations():
 e,w=load(FOLDER/'배치.py');n=parse_netlist(FOLDER/'netlist.md');c=n.circuits[0]
 assert [s.title for s in c.assembly_steps]==TITLES
 assert len(w.ASSEMBLY_BOARDS[c.stages[0]['diagram']])==12
 assert assembly.check_registry(n,w.ASSEMBLY_BOARDS)==[]
 # 조립 준비 12개와 확인 절차 V1~V13 은 별개다. V12 는 단계 없이 절차만 있다.
 assert len(c.stages)==23 and len(c.procedures)==13
 assert [s['procedure'] for s in c.stages if not s['walk']]==[f'V{i}' for i in range(1,12)]+['V13']

def test_preparations_add_only_foundation_and_keep_paths(tmp_path):
 e,w=load(FOLDER/'배치.py');base=None;old_paths=set();counts=[]
 for name,fn,stage,prep in e.iter_procedure_boards(w):
  if not prep: break
  b=fn(str(tmp_path/name),baseline=base)
  assert not b.removed() and not b.new_signal
  paths={(k,tuple(pts)) for k,pts,_ in b._segments}
  assert old_paths<=paths
  old_paths=paths;base=b.snapshot();counts.append(len(b.led_chains))
 assert counts==[0]*10+[3,6]
 assert len(base['chips'])==4
 assert len(base['wires'])==48  # old foundation 49 wires minus D input


def test_procedure_finishes_at_the_same_physical_wiring_as_final(tmp_path):
 # A permanent invariant replaces the old execution-local, pre-layout-change snapshot.
 e,w=load(FOLDER/'배치.py');base=None
 for name,fn,stage,prep in e.iter_procedure_boards(w):
  last=fn(str(tmp_path/name),baseline=base,**({} if prep else {'stage':stage}))
  base=last.snapshot()
 final=w.FINALS[0][1](str(tmp_path/'final.png'))
 assert norm(last._segments)==norm(final._segments)
 assert norm(last.nets())==norm(final.nets())
 assert norm(last.chips)==norm(final.chips)
 assert norm(last.led_chains)==norm(final.led_chains)
