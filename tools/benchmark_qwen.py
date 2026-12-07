"""Mierzy lokalną Ollamę; kod odpowiedzi sprawdza na ograniczonym zbiorze AST."""
import ast
import json
import re
import sys
import time
import urllib.request
from pathlib import Path
from local_tutor import SYSTEM, missing_constraints

API = 'http://127.0.0.1:11434'
CASES = [
    ('co_druga_wspak', 'Return [10, 8, 6, 4, 2]. You MUST use both a for loop and an if statement. No arguments.', (), [10, 8, 6, 4, 2]),
    ('filtruj', 'Take a list of integers liczby and return only positive even numbers, preserving order. Use for and if.', ([-3, 0, 2, 7, 10],), [2, 10]),
    ('suma', 'Take a list of integers liczby and return the sum of strictly positive elements. Use for and if.', ([-2, 5, 0, 7],), 12),
]


def request(payload):
    data = json.dumps(payload).encode()
    return urllib.request.urlopen(urllib.request.Request(API + '/api/chat', data,
                                  {'Content-Type': 'application/json'}), timeout=180)


def check_code(text, name, args, expected):
    match = re.search(r'```(?:python)?\s*\n(.*?)```', text, re.S)
    code = match.group(1) if match else text.strip()
    tree = ast.parse(code)
    allowed = (ast.Module, ast.FunctionDef, ast.arguments, ast.arg, ast.Assign, ast.AugAssign,
               ast.Name, ast.Store, ast.Load, ast.Constant, ast.List, ast.For, ast.If, ast.Compare,
               ast.Eq, ast.Gt, ast.GtE, ast.Lt, ast.LtE, ast.NotEq, ast.BinOp, ast.Mod, ast.Add,
               ast.Sub, ast.Mult, ast.UnaryOp, ast.USub, ast.Return, ast.Expr, ast.Call, ast.Attribute,
               ast.BoolOp, ast.And, ast.Or, ast.Not, ast.UnaryOp)
    for node in ast.walk(tree):
        if not isinstance(node, allowed):
            raise ValueError(f'Nieobsługiwane AST: {type(node).__name__}')
        if isinstance(node, ast.Name) and node.id.startswith('_'):
            raise ValueError('Niedozwolona nazwa')
        if isinstance(node, ast.Attribute) and node.attr != 'append':
            raise ValueError('Tylko list.append jest dozwolone')
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id not in ('range', 'reversed'):
            raise ValueError('Niedozwolone wywołanie')
    if not any(isinstance(n, ast.For) for n in ast.walk(tree)) or not any(isinstance(n, ast.If) for n in ast.walk(tree)):
        return False, 'Brak wymaganej pętli for lub warunku if'
    space = {'__builtins__': {'range': range, 'reversed': reversed}}
    exec(compile(tree, '<local-benchmark>', 'exec'), space)
    actual = space[name](*args)
    return actual == expected, repr(actual)


def main():
    model = sys.argv[1] if len(sys.argv) > 1 else 'qwen2.5-coder:3b'
    output = Path(sys.argv[2]) if len(sys.argv) > 2 else Path('benchmark.json')
    rows = []
    for name, prompt, args, expected in CASES:
        payload = {'model': model, 'messages': [
            {'role': 'system', 'content': SYSTEM},
            {'role': 'user', 'content': f'Function name: {name}. {prompt}'}],
            'stream': True, 'keep_alive': '30m',
            'options': {'num_ctx': 4096, 'temperature': 0.1, 'num_predict': 240}}
        start, first, text = time.perf_counter(), None, ''
        for attempt in range(2):
            text = ''
            with request(payload) as response:
                for line in response:
                    item = json.loads(line)
                    if item.get('error'):
                        raise RuntimeError(item['error'])
                    token = item.get('message', {}).get('content', '')
                    if token:
                        if first is None:
                            first = time.perf_counter() - start
                        text += token
            missing = missing_constraints(text, 'for if')
            if not missing or attempt == 1:
                break
            payload['messages'] += [{'role': 'assistant', 'content': text},
                                    {'role': 'user', 'content': 'Rewrite the function. ' + ' '.join(missing)}]
        elapsed = time.perf_counter() - start
        try:
            passed, result = check_code(text, name, args, expected)
        except Exception as exc:
            passed, result = False, str(exc)
        rows.append({'task': name, 'attempts': attempt + 1, 'first_text_seconds': round(first or elapsed, 3),
                     'total_seconds': round(elapsed, 3), 'passed': passed, 'result': result,
                     'tokens_per_second': round(item.get('eval_count', 0) / max(item.get('eval_duration', 1) / 1e9, .001), 1),
                     'code': text})
        print(json.dumps(rows[-1], ensure_ascii=True), flush=True)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps({'model': model, 'context': 4096, 'cases': rows}, ensure_ascii=False, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
