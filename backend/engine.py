"""Bounded JSON algorithm interpreter. Never eval/exec generated source."""
import ast
import copy
import json
import operator

class ExecutionError(ValueError):
    pass

class Engine:
    def __init__(self, data):
        self.state = {'input': copy.deepcopy(data)}
        self.frames = []
        self.steps = 0
        self.last_instruction = None
        self.last_expression = None

    def tick(self):
        self.steps += 1
        if self.steps > 10000:
            raise ExecutionError('Execution exceeded 10,000 operations. Try a smaller input.')
        if len(json.dumps(self.state)) > 40000:
            raise ExecutionError('State exceeded the size limit.')

    def expr(self, source):
        self.last_expression = source
        # JSON literals are safe values; strings retain expression semantics.
        if source is None or isinstance(source,(bool,int,float,list,dict)):
            self.tick()
            return copy.deepcopy(source)
        if not isinstance(source, str) or len(source) > 2000:
            raise ExecutionError('Invalid expression.')
        def walk(n):
            self.tick()
            if isinstance(n, ast.Constant): return n.value
            if isinstance(n, ast.Name): return copy.deepcopy(self.state[n.id])
            if isinstance(n, (ast.List, ast.Tuple)): return [walk(x) for x in n.elts]
            if isinstance(n, ast.Dict): return {walk(k): walk(v) for k,v in zip(n.keys,n.values)}
            if isinstance(n, ast.Subscript): return walk(n.value)[walk(n.slice)]
            if isinstance(n, ast.IfExp):
                return walk(n.body) if walk(n.test) else walk(n.orelse)
            if isinstance(n, ast.UnaryOp):
                if isinstance(n.op, ast.Not): return not walk(n.operand)
                if isinstance(n.op, ast.USub): return -walk(n.operand)
            if isinstance(n, ast.BoolOp):
                if isinstance(n.op, ast.And):
                    for x in n.values:
                        v = walk(x)
                        if not v: return v
                    return v
                for x in n.values:
                    v = walk(x)
                    if v: return v
                return v
            if isinstance(n, ast.BinOp):
                a,b = walk(n.left),walk(n.right)
                ops = {ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Mod:operator.mod,ast.FloorDiv:operator.floordiv}
                if type(n.op) not in ops: raise ExecutionError('Unsupported operator.')
                if isinstance(n.op,ast.Mult) and (isinstance(a,(list,str)) or isinstance(b,(list,str))):
                    sequence,count=(a,b) if isinstance(a,(list,str)) else (b,a)
                    if type(count) is not int:
                        raise ExecutionError('Sequence repetition requires an integer count.')
                    if count<=0: return [] if isinstance(sequence,list) else ''
                    if len(sequence)*count>4000 or len(json.dumps(sequence))*count>40000:
                        raise ExecutionError('Sequence repetition exceeds the visualization size limit.')
                    if isinstance(sequence,str): return sequence*count
                    return [copy.deepcopy(item) for _ in range(count) for item in sequence]
                v = ops[type(n.op)](a,b)
                if isinstance(v,int) and v.bit_length()>256: raise ExecutionError('Number too large.')
                return v
            if isinstance(n, ast.Compare):
                a=walk(n.left)
                ops={ast.Eq:operator.eq,ast.NotEq:operator.ne,ast.Lt:operator.lt,ast.LtE:operator.le,ast.Gt:operator.gt,ast.GtE:operator.ge,ast.In:lambda a,b:a in b,ast.NotIn:lambda a,b:a not in b}
                for op,bn in zip(n.ops,n.comparators):
                    b=walk(bn)
                    if type(op) not in ops: raise ExecutionError('Unsupported comparison operator.')
                    if not ops[type(op)](a,b): return False
                    a=b
                return True
            if isinstance(n, ast.Call) and isinstance(n.func,ast.Name) and not n.keywords:
                funcs={'len':len,'min':min,'max':max,'abs':abs,'str':str}
                if n.func.id in funcs: return funcs[n.func.id](*[walk(x) for x in n.args])
            raise ExecutionError('Unsupported expression; only data operations are allowed.')
        return walk(ast.parse(source,mode='eval').body)

    def container(self, target):
        """Resolve a writable data path without eval, attributes, or method calls."""
        if not isinstance(target,str) or len(target)>200:
            raise ExecutionError('Invalid container target.')
        def resolve(node,depth=0):
            if depth>15: raise ExecutionError('Container path is too deep.')
            if isinstance(node,ast.Name):
                if node.id=='input' or node.id.startswith('_'):
                    raise ExecutionError('Input is read-only.')
                return self.state[node.id]
            if isinstance(node,ast.Subscript):
                return resolve(node.value,depth+1)[self.expr(ast.unparse(node.slice))]
            raise ExecutionError('Container targets support only variables and data indexing.')
        return resolve(ast.parse(target,mode='eval').body)

    def block(self, code, depth=0):
        if depth > 15: raise ExecutionError('Algorithm nesting is too deep.')
        for ins in code:
            self.tick()
            self.last_instruction = ins
            op=ins['op']
            if op == 'set':
                target=ins['target']
                if not target.isidentifier() or target.startswith('_') or target=='input':
                    raise ExecutionError('Invalid variable name.')
                self.state[target]=self.expr(ins['value'])
            elif op == 'put':
                self.container(ins['target'])[self.expr(ins['index'])]=self.expr(ins['value'])
            elif op == 'append': self.container(ins['target']).append(self.expr(ins['value']))
            elif op == 'pop':
                v=self.container(ins['target']).pop(self.expr(ins.get('index','-1')))
                if ins.get('into'): self.state[ins['into']]=v
            elif op == 'if': self.block(ins.get('then',[]) if self.expr(ins['test']) else ins.get('else',[]),depth+1)
            elif op == 'while':
                while self.expr(ins['test']):
                    self.tick()
                    self.block(ins['body'],depth+1)
            elif op == 'emit':
                if len(self.frames)>=400: raise ExecutionError('Trace exceeds 400 frames. Try a smaller input.')
                raw_focus=ins.get('focus',[])
                if isinstance(raw_focus,list):
                    focus=[]
                    for item in raw_focus:
                        resolved=self.expr(item) if isinstance(item,str) else item
                        focus.extend(resolved if isinstance(resolved,list) else [resolved])
                else:
                    focus=self.expr(raw_focus)
                if not isinstance(focus,list) or any(type(index) is not int for index in focus):
                    raise ExecutionError('Focus entries must resolve to integer indices.')
                self.frames.append({'state':copy.deepcopy(self.state),'caption':ins['caption'], 'focus':focus})
            else: raise ExecutionError('Unknown instruction.')

    def run(self, program):
        try:
            self.block(program)
            if not self.frames: raise ExecutionError('The algorithm produced no visual states.')
            return self.frames
        except ExecutionError as error:
            error.diagnostic=f'{error}; instruction={self.last_instruction!r}; expression={self.last_expression!r}; state={repr(self.state)[:2000]}'
            raise
        except (KeyError,IndexError,TypeError,SyntaxError,ZeroDivisionError,RecursionError,AttributeError,OverflowError) as e:
            error=ExecutionError('Input or generated algorithm is incompatible: '+type(e).__name__)
            error.diagnostic=f'{type(e).__name__}: {e}; instruction={self.last_instruction!r}; expression={self.last_expression!r}; state={repr(self.state)[:2000]}'
            raise error from e
