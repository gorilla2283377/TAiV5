"""Рекурсивный спуск, вариант 12. Python 3, без зависимостей."""
import argparse
import re

ROMAN = re.compile(r'(?:xl|l?x{0,3})(?:ix|iv|v?i{0,3})')
TESTS = [('a=iv', True), ('ab=42;cd=-[x+7]*ii', True), ('a=b=12', True), ('lxxxix/3', True), ('-+a', True), ('[a=1]+2', True), ('abc+1', False), ('iiii', False), ('a=;b=2', False), ('[x+2', False), ('1=2', False), ('a**b', False), ('a=1;@;b=2', False), ('', False), ('a=1;', False), ('xy+1', True)]

def lex(s):
    tokens=[]
    for m in re.finditer(r'[a-zA-Z]+|[0-9]+|\s+|.',s):
        w=m.group(); p=m.start()+1
        if w.isspace(): continue
        if w in '+-*/=[];': k=w
        elif re.fullmatch('[0-9]+',w): k='D'
        elif re.fullmatch('[a-z]+',w) and ROMAN.fullmatch(w): k='R'
        elif re.fullmatch('[a-zA-Z]{1,2}',w) and not re.fullmatch('[lxvi]+',w): k='V'
        else: raise ValueError(f'позиция {p}: недопустимая лексема {w!r}')
        tokens.append((k,w,p))
    return tokens+[('$','конец',len(s)+1)]

class Parser:
    def __init__(self,tokens): self.tokens=tokens; self.i=0
    @property
    def k(self): return self.tokens[self.i][0]
    def take(self,k):
        if self.k!=k:
            _,w,p=self.tokens[self.i]; raise ValueError(f'позиция {p}: ожидалось {k}, получено {w!r}')
        self.i+=1
    def expr(self):
        # E -> V A | W T H; A -> = E | T H
        if self.k=='V':
            self.take('V')
            if self.k=='=': self.take('='); self.expr(); return
        else: self.nonvar()
        self.mul_tail(); self.add_tail()
    def add_tail(self):
        while self.k in ('+','-'):
            self.take(self.k); self.unary(); self.mul_tail()
    def mul_tail(self):
        while self.k in ('*','/'):
            self.take(self.k); self.unary()
    def unary(self):
        if self.k=='V': self.take('V')
        else: self.nonvar()
    def nonvar(self):
        if self.k in ('+','-'): self.take(self.k); self.unary()
        elif self.k in ('R','D'): self.take(self.k)
        elif self.k=='[': self.take('['); self.expr(); self.take(']')
        else:
            _,w,p=self.tokens[self.i]; raise ValueError(f'позиция {p}: ожидался операнд, получено {w!r}')
    def run(self): self.expr(); self.take('$')

def analyze(text):
    # Синхронизация по ';': ошибочное выражение пропускается, остальные проверяются.
    errors=[]; offset=0
    for n,chunk in enumerate(text.split(';'),1):
        try: Parser(lex(chunk)).run()
        except (ValueError,RecursionError) as e: errors.append(f'выражение {n}, смещение {offset}: {e}')
        offset+=len(chunk)+1
    return not errors,errors

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('words',nargs='*'); ap.add_argument('--test',action='store_true'); a=ap.parse_args()
    for s,expected in (TESTS if a.test else [(w,None) for w in a.words] if a.words else [(input('Введите выражения: '),None)]):
        ok,errors=analyze(s); print(repr(s), 'Accepted' if ok else 'Rejected')
        for e in errors: print(' ',e)
        if expected is not None: assert ok==expected,(s,ok,expected)
