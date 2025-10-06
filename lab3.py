import math
from collections import deque, defaultdict
from typing import Dict, List, Optional, Tuple

class RegisterAllocator:
    def __init__(self, reg_names=('R1', 'R2', 'R3'), upcoming_uses: Optional[Dict[str, deque]] = None):
        self.regs: Dict[str, Optional[str]] = {r: None for r in reg_names}
        self.var2reg: Dict[str, str] = {}
        self.memory_dirty: Dict[str, bool] = defaultdict(lambda: False)
        self.upcoming = upcoming_uses or {}

    def _next_use_distance(self, var: str) -> float:
        if var not in self.upcoming or not self.upcoming[var]:
            return math.inf
        return self.upcoming[var][0]

    def _consume_use(self, var: str, pos: int):
        if var in self.upcoming and self.upcoming[var] and self.upcoming[var][0] == pos:
            self.upcoming[var].popleft()

    def _bind(self, var: str, reg: str):
        self.regs[reg] = var
        self.var2reg[var] = reg

    def _unbind(self, reg: str):
        v = self.regs[reg]
        if v is not None and v in self.var2reg:
            del self.var2reg[v]
        self.regs[reg] = None

    def get_register(self, var: str, use_pos: Optional[int] = None) -> str:
        if var in self.var2reg:
            if use_pos is not None:
                self._consume_use(var, use_pos)
            return self.var2reg[var]
        for reg, v in self.regs.items():
            if v is None:
                self._bind(var, reg)
                if use_pos is not None:
                    self._consume_use(var, use_pos)
                return reg
        victim_reg = None
        worst_dist = -1.0
        for reg, v in self.regs.items():
            dist = self._next_use_distance(v)
            if dist is math.inf:
                victim_reg = reg
                break
            if dist > worst_dist:
                worst_dist = dist
                victim_reg = reg
        victim_var = self.regs[victim_reg]
        if victim_var is not None:
            self.memory_dirty[victim_var] = True
        self._unbind(victim_reg)
        self._bind(var, victim_reg)
        if use_pos is not None:
            self._consume_use(var, use_pos)
        return victim_reg

    def mark_clean(self, var: str):
        self.memory_dirty[var] = False

class Emitter:
    def __init__(self):
        self.code: List[str] = []

    def emit(self, op: str, *args: str):
        args_str = ", ".join(args) if args else ""
        self.code.append(f"{op} {args_str}".rstrip())

    def dump(self) -> str:
        return "\n".join(self.code)

def ejemplo3(alloc: RegisterAllocator) -> str:
    emit = Emitter()
    r_a = alloc.get_register('a')
    emit.emit("LD", r_a, "a")
    r_b = alloc.get_register('b')
    emit.emit("LD", r_b, "b")
    emit.emit("SUB", r_b, r_a, r_b)
    r_c = alloc.get_register('c')
    emit.emit("LD", r_c, "c")
    emit.emit("SUB", r_a, r_a, r_c)
    r_v = None
    for reg, val in alloc.regs.items():
        if val is None:
            r_v = reg
            alloc._bind('v', r_v)
            break
    if r_v is None:
        r_v = alloc.get_register('v')
    emit.emit("ADD", r_v, r_b, r_a)
    r_d = alloc.get_register('d')
    emit.emit("LD", r_d, "d")
    emit.emit("ST", "a", r_d)
    alloc.mark_clean('a')
    emit.emit("ADD", r_d, r_v, r_a)
    emit.emit("ST", "d", r_d)
    alloc.mark_clean('d')
    return emit.dump()

def bloque_java(alloc: RegisterAllocator) -> str:
    emit = Emitter()
    r_a = alloc.get_register('a')
    emit.emit("LDI", r_a, "4")
    emit.emit("ST", "a", r_a); alloc.mark_clean('a')
    r_b = alloc.get_register('b')
    emit.emit("LDI", r_b, "8")
    emit.emit("ST", "b", r_b); alloc.mark_clean('b')
    r_c = alloc.get_register('c')
    emit.emit("LD", r_a, "a")
    emit.emit("LD", r_b, "b")
    emit.emit("ADD", r_c, r_a, r_b)
    emit.emit("ST", "c", r_c); alloc.mark_clean('c')
    r_d = alloc.get_register('d')
    emit.emit("SUB", r_d, r_c, r_a)
    emit.emit("ST", "d", r_d); alloc.mark_clean('d')
    r_e = alloc.get_register('e')
    emit.emit("LD", r_d, "d")
    emit.emit("LD", r_b, "b")
    emit.emit("ADD", r_e, r_d, r_b)
    emit.emit("ST", "e", r_e); alloc.mark_clean('e')
    r_f = alloc.get_register('f')
    emit.emit("LD", r_e, "e")
    emit.emit("LD", r_c, "c")
    emit.emit("ADD", r_f, r_e, r_c)
    emit.emit("ST", "f", r_f); alloc.mark_clean('f')
    r_g = alloc.get_register('g')
    emit.emit("LD", r_f, "f")
    emit.emit("LD", r_d, "d")
    emit.emit("SUB", r_g, r_f, r_d)
    emit.emit("ST", "g", r_g); alloc.mark_clean('g')
    r_h = alloc.get_register('h')
    emit.emit("LD", r_g, "g")
    emit.emit("LD", r_e, "e")
    emit.emit("ADD", r_h, r_g, r_e)
    emit.emit("ST", "h", r_h); alloc.mark_clean('h')
    return emit.dump()

def main():
    alloc1 = RegisterAllocator(reg_names=('R1','R2','R3'))
    txt = "== Ejemplo 3 ==\n" + ejemplo3(alloc1) + "\n\n"
    alloc2 = RegisterAllocator(reg_names=('R1','R2','R3'))
    txt += "== Bloque Java ==\n" + bloque_java(alloc2)
    with open("salida_obtenReg.txt", "w", encoding="utf-8") as f:
        f.write(txt)

if __name__ == "__main__":
    main()
