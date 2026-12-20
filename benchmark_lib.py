"""Small, dependency-light statevector simulator and benchmark validator.
Qubit 0 is the least significant bit in computational basis indices.
"""
from __future__ import annotations
import json
import math
from pathlib import Path
import numpy as np

ONE_Q = {"H", "X", "Z", "S", "T", "RY", "RZ"}
TWO_Q = {"CX", "CZ"}
ALL = ONE_Q | TWO_Q
PI = math.pi

def gate_matrix(op: str, angle: float | None = None) -> np.ndarray:
    if op == "H": return np.array([[1,1],[1,-1]], complex) / math.sqrt(2)
    if op == "X": return np.array([[0,1],[1,0]], complex)
    if op == "Z": return np.diag([1,-1]).astype(complex)
    if op == "S": return np.diag([1,1j]).astype(complex)
    if op == "T": return np.diag([1,np.exp(1j * PI/4)]).astype(complex)
    if op == "RY":
        c,s = math.cos(angle/2),math.sin(angle/2)
        return np.array([[c,-s],[s,c]],complex)
    if op == "RZ": return np.diag([np.exp(-1j*angle/2),np.exp(1j*angle/2)]).astype(complex)
    raise ValueError(f"Unknown gate {op}")

def simulate(n: int, circuit: list[dict]) -> np.ndarray:
    state = np.zeros(1 << n, dtype=complex)
    state[0] = 1
    for gate in circuit:
        op = gate['gate']
        qs = gate['qubits']
        if op in ONE_Q:
            q = qs[0]
            mat = gate_matrix(op, gate.get('angle'))
            step = 1 << q
            for base in range(0, 1 << n, step*2):
                for i in range(base, base+step):
                    a,b = state[i],state[i+step]
                    state[i] = mat[0,0]*a + mat[0,1]*b
                    state[i+step] = mat[1,0]*a + mat[1,1]*b
        elif op == 'CX':
            c,t = qs
            cm,tm = 1 << c,1 << t
            for i in range(1 << n):
                if i & cm and not i & tm:
                    j = i | tm
                    state[i],state[j] = state[j],state[i]
        elif op == 'CZ':
            a,b = qs
            for i in range(1 << n):
                if (i & (1 << a)) and (i & (1 << b)):
                    state[i] *= -1
        else:
            raise ValueError(f"Unknown gate {op}")
    return state

def depth(circuit: list[dict], n: int) -> int:
    layers=[0]*n
    for g in circuit:
        qs=g['qubits']
        new=max(layers[q] for q in qs)+1
        for q in qs: layers[q]=new
    return max(layers,default=0)

def structural_errors(task: dict, circuit: object) -> list[str]:
    errors=[]
    if not isinstance(circuit, list): return ['Circuit must be a JSON list of gates.']
    n=task['n_qubits']
    if len(circuit)>task['max_gates']:
        errors.append(f"Gate count {len(circuit)} exceeds {task['max_gates']}.")
    twoq=0
    for i,g in enumerate(circuit):
        if not isinstance(g,dict): errors.append(f'Gate {i} is not an object.'); continue
        op=g.get('gate'); qs=g.get('qubits')
        if op not in ALL: errors.append(f'Gate {i} invalid type {op}.'); continue
        if op not in task['allowed_gates']: errors.append(f'Gate {i} {op} not allowed.'); continue
        if not isinstance(qs,list) or len(qs)!=(1 if op in ONE_Q else 2) or any(type(q)!=int or not 0<=q<n for q in qs) or len(qs)!=len(set(qs)):
            errors.append(f'Gate {i} invalid qubit list.'); continue
        if op in TWO_Q:
            twoq+=1
            if task['connectivity']=='linear' and abs(qs[0]-qs[1])!=1:
                errors.append(f'Gate {i} violates linear-nearest-neighbor topology.')
        if op in {'RY','RZ'}:
            angle=g.get('angle')
            if not isinstance(angle,(int,float)) or not math.isfinite(angle):
                errors.append(f'Gate {i} missing finite angle.'); continue
            k=angle/(PI/4)
            if abs(k-round(k))>1e-6:
                errors.append(f'Gate {i} angle must be an integer multiple of pi/4.')
        elif 'angle' in g:
            errors.append(f'Gate {i} must not specify an angle.')
        unknown=set(g)-({'gate','qubits','angle'} if op in {'RY','RZ'} else {'gate','qubits'})
        if unknown: errors.append(f'Gate {i} unsupported fields: {sorted(unknown)}.')
    if twoq>task['max_two_qubit_gates']:
        errors.append(f'Two-qubit gate count {twoq} exceeds {task["max_two_qubit_gates"]}.')
    if not errors and depth(circuit,n)>task['max_depth']:
        errors.append(f'Depth {depth(circuit,n)} exceeds {task["max_depth"]}.')
    return errors

def score(task:dict, circuit:object) -> dict:
    errors=structural_errors(task,circuit)
    if errors: return {'passed':False,'fidelity':None,'errors':errors}
    state=simulate(task['n_qubits'],circuit)
    target=np.asarray([complex(real,imag) for real,imag in task['target_amplitudes']],complex)
    fidelity=float(abs(np.vdot(target,state))**2/(np.vdot(target,target).real*np.vdot(state,state).real))
    return {'passed':bool(fidelity>=task['min_fidelity']), 'fidelity':fidelity, 'errors':[],
            'gate_count':len(circuit), 'two_qubit_gates':sum(g['gate'] in TWO_Q for g in circuit),
            'depth':depth(circuit,task['n_qubits'])}

def load_tasks(path: str | Path) -> dict[str,dict]:
    return {t['id']:t for t in (json.loads(s) for s in Path(path).read_text().splitlines() if s.strip())}
