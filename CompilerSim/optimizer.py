"""Bonus Phase 5 - Intermediate-code optimisation.

Techniques actually implemented (each logs what it did):
  1. Constant folding          - 2 * 3 -> 6, -(4) -> -4, constant branch conditions
  2. Constant propagation      - x = 5 ; y = x + 1  ->  y = 5 + 1   (within a basic block)
  3. Copy propagation          - a = b ; c = a + 1  ->  c = b + 1   (within a basic block)
  4. Algebraic simplification  - x + 0, x - 0, x * 1, x / 1, x * 0 (int), x % 1 (int)
  5. Dead-code elimination     - unused temporaries, unreachable code, jump-to-next
  6. Copy elimination (peephole) - "t1 = a + b ; x = t1"  ->  "x = a + b"

Propagation is local: facts are discarded at every label (join point) and after
every unconditional jump, which keeps the transformation sound across loops.
"""
from tac import Instr, is_const, const_type, evaluate

INT_MIN, INT_MAX = -2**31, 2**31 - 1


def _num(x):
    return float(x) if const_type(x) == "float" else int(x)


def _fmt(v):
    if isinstance(v, bool):
        v = int(v)
    if isinstance(v, int):
        return str(v)
    r = repr(v)
    return r if any(c in r for c in ".eE") else r + ".0"


def _fold_bin(op, a, b, ty):
    x, y = _num(a), _num(b)
    if ty == "float":
        x, y = float(x), float(y)
    if op in ("/", "%") and y == 0:
        return None
    r = evaluate(op, x, y, ty)
    if ty == "int":
        return _fmt(r) if INT_MIN <= r <= INT_MAX else None
    return _fmt(r) if abs(r) != float("inf") and r == r else None


def _is_zero(x):  return is_const(x) and _num(x) == 0
def _is_one(x):   return is_const(x) and _num(x) == 1


class Optimizer:
    def __init__(self, code, types, temps):
        self.code = [i.clone() for i in code]
        self.types, self.temps = types, temps
        self.log = []          # (technique, before, after)

    def note(self, tech, before, after):
        self.log.append((tech, str(before), str(after) if after is not None else "(removed)"))

    def flush_pending(self, before, after):
        techs = []
        for t, _ in self.pending:
            if t not in techs:
                techs.append(t)
        self.note(" + ".join(techs) or "Constant folding (int to float conversion)", before, after)

    # -- pass 1: local propagation / folding / algebra ------------------------
    def local_pass(self):
        out, env, changed = [], {}, False

        def kill(v):
            env.pop(v, None)
            for k in [k for k, x in env.items() if x == v]:
                del env[k]

        def subst(x, ins, before):
            if x in env:
                new = env[x]
                tech = "Constant propagation" if is_const(new) else "Copy propagation"
                self.pending.append((tech, before))
                return new
            return x

        for ins in self.code:
            if ins.kind in ("label", "goto"):
                out.append(ins)
                env.clear()
                continue
            before = str(ins)
            self.pending = []
            if ins.kind == "iffalse":
                ins.a, ins.b = subst(ins.a, ins, before), subst(ins.b, ins, before)
                if is_const(ins.a) and is_const(ins.b):
                    taken_false = not evaluate(ins.op, _num(ins.a), _num(ins.b), None)
                    if taken_false:
                        new = Instr("goto", target=ins.target)
                        self.note("Constant folding (branch)", before, new)
                        out.append(new)
                        env.clear()
                    else:
                        self.note("Constant folding (branch)", before, None)
                    changed = True
                    continue
                if str(ins) != before:
                    self.flush_pending(before, ins)
                    changed = True
                out.append(ins)
                continue

            if ins.kind == "copy":
                ins.a = subst(ins.a, ins, before)
                if is_const(ins.a) and self.types[ins.dst] == "float" and const_type(ins.a) == "int":
                    ins.a = _fmt(float(ins.a))
            elif ins.kind == "neg":
                ins.a = subst(ins.a, ins, before)
                if is_const(ins.a):
                    v = -_num(ins.a)
                    if ins.ty == "int" and not (INT_MIN <= v <= INT_MAX):
                        pass
                    else:
                        new = Instr("copy", dst=ins.dst, a=_fmt(v))
                        self.pending.append(("Constant folding", before))
                        ins = new
            elif ins.kind == "bin":
                ins.a, ins.b = subst(ins.a, ins, before), subst(ins.b, ins, before)
                if is_const(ins.a) and is_const(ins.b):
                    r = _fold_bin(ins.op, ins.a, ins.b, ins.ty)
                    if r is not None:
                        self.pending.append(("Constant folding", before))
                        ins = Instr("copy", dst=ins.dst, a=r)
                else:
                    simp = self._algebra(ins)
                    if simp is not None:
                        self.pending.append(("Algebraic simplification", before))
                        ins = simp

            if ins.kind == "copy" and ins.a == ins.dst:
                self.note("Dead-code elimination (self-copy)", before, None)
                changed = True
                continue
            if str(ins) != before:
                self.flush_pending(before, ins)
                changed = True
            kill(ins.dst)
            if ins.kind == "copy":
                env[ins.dst] = ins.a
            out.append(ins)
        self.code = out
        return changed

    def _algebra(self, i):
        a, b, op = i.a, i.b, i.op
        isint = i.ty == "int"
        cp = lambda v: Instr("copy", dst=i.dst, a=v)
        if op == "+":
            if isint and _is_zero(b): return cp(a)
            if isint and _is_zero(a): return cp(b)
        elif op == "-":
            if isint and _is_zero(b): return cp(a)
        elif op == "*":
            if _is_one(b): return cp(a)
            if _is_one(a): return cp(b)
            if isint and (_is_zero(a) or _is_zero(b)): return cp("0")
        elif op == "/":
            if _is_one(b): return cp(a)
        elif op == "%":
            if isint and _is_one(b): return cp("0")
        return None

    # -- pass 2: unreachable code / jump to next -----------------------------------
    def control_pass(self):
        out, dead, changed = [], False, False
        for k, ins in enumerate(self.code):
            if ins.kind == "label":
                dead = False
            elif dead:
                self.note("Dead-code elimination (unreachable)", ins, None)
                changed = True
                continue
            if ins.kind == "goto":
                nxt = self.code[k + 1] if k + 1 < len(self.code) else None
                if nxt is not None and nxt.kind == "label" and nxt.target == ins.target:
                    self.note("Dead-code elimination (jump to next)", ins, None)
                    changed = True
                    continue
                dead = True
            out.append(ins)
        self.code = out
        return changed

    # -- pass 3: unused temporaries --------------------------------------------------
    def dce_pass(self):
        changed = False
        while True:
            used = {u for i in self.code for u in i.uses()}
            keep = []
            removed = False
            for ins in self.code:
                if ins.kind in ("copy", "bin", "neg") and ins.dst in self.temps and ins.dst not in used:
                    self.note("Dead-code elimination (unused temp)", ins, None)
                    removed = True
                else:
                    keep.append(ins)
            self.code = keep
            changed |= removed
            if not removed:
                return changed

    # -- pass 4: t = a op b ; x = t   ->  x = a op b -------------------------------------
    def coalesce_pass(self):
        uses = {}
        for i in self.code:
            for u in i.uses():
                uses[u] = uses.get(u, 0) + 1
        out, changed = [], False
        for ins in self.code:
            if (ins.kind == "copy" and ins.a in self.temps and uses.get(ins.a) == 1
                    and out and out[-1].kind in ("bin", "neg") and out[-1].dst == ins.a):
                prev = out[-1]
                before = f"{prev}   ;   {ins}"
                prev.dst = ins.dst
                self.note("Copy elimination", before, prev)
                changed = True
                continue
            out.append(ins)
        self.code = out
        return changed

    def run(self):
        while True:
            c = self.local_pass()
            c |= self.control_pass()
            c |= self.dce_pass()
            c |= self.coalesce_pass()
            if not c:
                return self.code, self.log


def optimize(code, types, temps):
    return Optimizer(code, types, temps).run()
