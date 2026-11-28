"""Generate EP and 3-point BVA test cases from the focused OpenAPI spec (standard library only).

    python tests/team/api/generate_cases.py [SPEC] [OUT_JSON] [--inventory OUT_MD]
    defaults: tests/team/api/openapi/sqe-units-api.json -> tests/team/api/generated/cases.json

How cases are derived (one input changed at a time; every other input keeps its valid value):
  * baseline        the operation's x-sqe-valid-request with x-sqe-valid-expect.
  * path params     valid example; non-existing value (x-sqe-nonexistent); for integers a non-integer string.
                    Invalid path values expect 404.
  * integers        3-point BVA at `minimum` and at `maximum` (or x-sqe-maximum-runtime, evaluated from
                    x-sqe-runtime); wrong type; omitted when optional. x-sqe-lenient inputs are never refused:
                    the expected page size is computed (ignored below the minimum, clamped above the maximum).
  * enums           one partition per enum value, plus not-in-enum, wrong type, null, omitted. The expected outcome of
                    each value comes from x-sqe-state-rules (no numeric BVA for categorical values).
  * arrays          item-count BVA at minItems/maxItems; null, wrong type, omitted (x-sqe-expect).
  * string items    3-point length BVA at minLength, at the quality-check limit N (x-sqe-check-maxLength) and at the
                    hard limit H, recomputed from x-sqe-hard-limit-formula (H = 10 * (N + 100)), so changing N
                    changes both boundaries. Lengths in (N, H] expect the check-exceeded state.
  * other x-sqe     x-sqe-partitions (listed values), x-sqe-lenient-types, x-sqe-expect overrides.
Each case records an ID, the endpoint, input, value, partition or boundary, expected result, requirement and rule.
Output is deterministic (sorted keys, no timestamps), so a regenerated file can be diffed.
"""

import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_SPEC = os.path.join(HERE, 'openapi', 'sqe-units-api.json')
DEFAULT_OUT = os.path.join(HERE, 'generated', 'cases.json')
FILL = 'G'   # one ASCII letter: length in characters equals length in code points


def text(n):
    """A string of n characters, stored compactly; tests expand {"$repeat": "G", "count": n}."""
    return {'$repeat': FILL, 'count': n} if n > 40 else FILL * n


def show(value):
    if isinstance(value, dict) and '$repeat' in value:
        return f"<{value['count']} x '{value['$repeat']}'>"
    if isinstance(value, list):
        return [show(v) for v in value]
    return value


class Generator:
    def __init__(self, spec):
        self.spec = spec
        self.cases = []

    # -------------------------------------------------------------- case construction
    def add(self, op, location, name, technique, partition, change, expect, meta):
        request = json.loads(json.dumps(op['x-sqe-valid-request']))
        request.setdefault('query', {})
        if change is not None:
            kind, value = change
            section = request.setdefault('body' if location == 'body' else location, {})
            field = name.split('[', 1)[0]   # 'target[0]' cases send the whole 'target' list (one item changed)
            if kind == 'omit':
                section.pop(field, None)
            else:
                section[field] = value
        case_id = f"{op['operationId']}:{location}.{name}:{technique}:{partition}"
        assert case_id not in {c['id'] for c in self.cases}, case_id
        self.cases.append({
            'id': case_id, 'operation': op['operationId'], 'method': op['method'], 'path': op['path'],
            'actor': op['x-sqe-actor'], 'location': location, 'input': name, 'technique': technique,
            'partition': partition, 'value': 'OMITTED' if change and change[0] == 'omit' else show(change[1]) if change else 'BASELINE',
            'request': request, 'expect': expect,
            'requirement': meta.get('x-sqe-requirement', op.get('x-sqe-requirement', '')),
            'rule': meta.get('x-sqe-rule', ''), 'source': meta.get('x-sqe-source', ''),
        })

    def invalid(self, location, error=None):
        return {'status': 404} if location == 'path' else dict({'status': 400, 'unchanged': True}, **({'error': error} if error else {}))

    # -------------------------------------------------------------- inputs
    def path_param(self, op, p):
        s = p['schema']
        self.add(op, 'path', p['name'], 'EP', 'valid-reference', ('set', s['x-sqe-valid-example']), op['x-sqe-valid-expect'], s)
        self.add(op, 'path', p['name'], 'EP', 'invalid-nonexistent', ('set', s['x-sqe-nonexistent']), self.invalid('path'), s)
        if s['type'] == 'integer':
            self.add(op, 'path', p['name'], 'EP', 'invalid-wrong-type', ('set', 'abc'), self.invalid('path'), s)

    def query_param(self, op, p):
        s, name = p['schema'], p['name']
        runtime = op.get('x-sqe-runtime', {})
        valid = op['x-sqe-valid-expect']
        self.add(op, 'query', name, 'EP', 'omitted', ('omit', None), valid, s)
        for part in s.get('x-sqe-partitions', []):
            self.add(op, 'query', name, 'EP', part['label'], ('set', part['value']), part['expect'], s)
        if s.get('type') != 'integer':
            return
        lo = s.get('minimum')
        hi = s.get('maximum')
        if 'x-sqe-maximum-runtime' in s:
            hi = int(eval(s['x-sqe-maximum-runtime'], {'ceil': math.ceil}, dict(runtime)))   # spec expression, e.g. ceil(5 / 50)
        total, default = runtime['units_total'], runtime['default_page_size']

        def expect(v):
            if 'x-sqe-lenient' in s:   # page_size: never refused; ignored below the minimum, clamped above the maximum
                size = default if not isinstance(v, int) or v < lo else min(v, hi)
                return {'status': 200, 'count': total, 'results': min(size, total)}
            if isinstance(v, int) and lo <= v <= hi:
                return {'status': 200, 'count': total, 'results': min(default, total)}
            return {'status': s.get('x-sqe-invalid-status', 400)}

        points = {}
        for label, bound in (('min', lo), ('max', hi)):
            if bound is not None:
                for pos, v in (('below', bound - 1), ('at', bound), ('above', bound + 1)):
                    # one case per distinct value; when min and max coincide (page: 1..1) the case serves both
                    points[v] = f'{points[v]}+{label}-{pos}' if v in points else f'{label}-{pos}'
        for v, label in sorted(points.items()):
            self.add(op, 'query', name, 'BVA', f'{label}={v}', ('set', v), expect(v), s)
        self.add(op, 'query', name, 'EP', 'wrong-type', ('set', 'abc'), expect('abc'), s)

    def body_prop(self, op, name, s):
        overrides = s.get('x-sqe-expect', {})
        if s.get('type') == 'array' and 'items' in s and s['items'].get('type') == 'string':
            return self.text_array(op, name, s, overrides)
        if 'enum' in s:
            return self.enum(op, name, s, overrides)
        # optional field that may only be sent for other unit kinds (explanation, labels, extra_flags)
        self.add(op, 'body', name, 'EP', 'omitted', ('omit', None), op['x-sqe-valid-expect'], s)
        self.add(op, 'body', name, 'EP', 'provided-valid', ('set', s['x-sqe-valid-example']), dict(overrides['provided'], unchanged=True), s)
        self.add(op, 'body', name, 'EP', 'null', ('set', None), self.invalid('body', f'{name}: This field may not be null.'), s)

    def text_array(self, op, name, s, overrides):
        base = op['x-sqe-valid-expect']
        for label in ('omitted', 'null', 'wrong-type'):
            o = overrides[label]
            change = ('omit', None) if label == 'omitted' else ('set', None) if label == 'null' else ('set', o['value'])
            self.add(op, 'body', name, 'EP', label, change, self.invalid('body', o['error']), s)
        # item count: 3-point BVA at minItems and maxItems
        counts = {}
        for bound in (s['minItems'], s['maxItems']):
            for v in (bound - 1, bound, bound + 1):
                counts[v] = None
        for n in sorted(counts):
            if n < s['minItems']:
                exp = self.invalid('body', overrides['items-below-min']['error'])
            elif n > s['maxItems']:
                exp = self.invalid('body', overrides['items-above-max']['error'])
            else:
                exp = dict(base, target=[f'{FILL}{i}' for i in range(n)])
            self.add(op, 'body', name, 'BVA', f'item-count={n}', ('set', [f'{FILL}{i}' for i in range(n)]), exp, s)
        # item length: 3-point BVA at minLength, at the check limit N and at the hard limit H
        it = s['items']
        n_check = it['x-sqe-check-maxLength']
        hard = eval(it['x-sqe-hard-limit-formula'], {}, {'check': n_check}) if 'x-sqe-hard-limit-formula' in it else it['maxLength']
        item_over = it.get('x-sqe-expect', {})

        def by_length(n):
            if n < it['minLength']:
                return self.invalid('body', item_over['below-minLength']['error'])
            if n > hard:
                return self.invalid('body', item_over['above-maxLength']['error'])
            state = base['state'] if n <= n_check else it['x-sqe-check-exceeded-state']
            return dict(base, state=state, target=[text(n)])

        for label, bound in (('minLength', it['minLength']), ('check', n_check), ('hard', hard)):
            for pos, n in (('below', bound - 1), ('at', bound), ('above', bound + 1)):
                self.add(op, 'body', f'{name}[0]', 'BVA', f'length-{label}-{pos}={n}', ('set', [text(n)]), by_length(n), s)
        self.add(op, 'body', f'{name}[0]', 'EP', 'valid-representative', ('set', ['Bienvenido']), dict(base, target=['Bienvenido']), s)
        for label, lenient in it.get('x-sqe-lenient-types', {}).items():
            self.add(op, 'body', f'{name}[0]', 'EP', f'lenient-{label}', ('set', [lenient['value']]), lenient['expect'], s)

    def enum(self, op, name, s, overrides):
        rules, msgs = s['x-sqe-state-rules'], s['x-sqe-messages']
        base = op['x-sqe-valid-expect']
        for v in s['enum']:
            if v in rules['system-only']:
                exp = self.invalid('body', msgs['system-only'])
            elif v not in rules['manual']:
                exp = self.invalid('body', msgs['not-manual'])
            elif v in rules['empty-text-only']:   # the valid request carries text, so an empty-only state is refused
                exp = self.invalid('body', msgs['empty-text-only'])
            elif v in rules['needs-review-permission'] and op['x-sqe-actor'] != 'reviewer':
                exp = self.invalid('body', msgs['needs-review-permission'])
            else:
                exp = dict(base, state=v)
            self.add(op, 'body', name, 'EP', f'enum-{v}', ('set', v), exp, s)
        for label in ('omitted', 'null', 'wrong-type', 'not-in-enum'):
            o = overrides[label]
            change = ('omit', None) if label == 'omitted' else ('set', None) if label == 'null' else ('set', o['value'])
            self.add(op, 'body', name, 'EP', label, change, self.invalid('body', o['error']), s)
        for label, lenient in s.get('x-sqe-lenient-types', {}).items():
            self.add(op, 'body', name, 'EP', f'lenient-{label}', ('set', lenient['value']), dict(base, **lenient['expect']), s)

    # -------------------------------------------------------------- driver
    def run(self):
        for path, item in self.spec['paths'].items():
            for method, op in item.items():
                op = dict(op, path=path, method=method.upper())
                self.add(op, 'request', 'all', 'EP', 'baseline', None, op['x-sqe-valid-expect'], op)
                for p in op.get('parameters', []):
                    (self.path_param if p['in'] == 'path' else self.query_param)(op, p)
                body = op.get('requestBody', {}).get('content', {}).get('application/json', {}).get('schema')
                for name, s in (body or {}).get('properties', {}).items():
                    self.body_prop(op, name, s)
        return self.cases


def inventory(cases):
    """Markdown inventory: one row per input with its partitions and BVA points."""
    rows = {}
    for c in cases:
        key = (c['method'], c['path'], c['location'], c['input'])
        r = rows.setdefault(key, {'valid': [], 'invalid': [], 'bva': [], 'ids': 0, 'req': c['requirement']})
        r['ids'] += 1
        ok = c['expect']['status'] < 400
        (r['bva'] if c['technique'] == 'BVA' else r['valid'] if ok else r['invalid']).append(c['partition'] + ('' if c['technique'] != 'BVA' else (' ✓' if ok else ' ✗')))
    out = ['| Method | Endpoint | Input | In | Valid classes | Invalid classes | 3-point BVA (✓ accepted, ✗ refused) | Cases | FR |', '|---|---|---|---|---|---|---|---|---|']
    for (m, p, loc, name), r in rows.items():
        out.append(f"| {m} | `{p}` | `{name}` | {loc} | {', '.join(r['valid']) or '-'} | {', '.join(r['invalid']) or '-'} | {', '.join(r['bva']) or '-'} | {r['ids']} | {r['req']} |")
    return '\n'.join(out) + '\n'


def main(argv):
    inventory_md = None
    if '--inventory' in argv:
        i = argv.index('--inventory')
        inventory_md = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    args = argv
    spec_path = args[0] if args else DEFAULT_SPEC
    out_path = args[1] if len(args) > 1 else DEFAULT_OUT
    spec = json.load(open(spec_path, encoding='utf-8'))
    cases = Generator(spec).run()
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'spec': os.path.basename(spec_path), 'spec_title': spec['info']['title'], 'cases': cases}, f, indent=1, sort_keys=True, ensure_ascii=False)
        f.write('\n')
    if inventory_md:
        os.makedirs(os.path.dirname(inventory_md) or '.', exist_ok=True)
        open(inventory_md, 'w', encoding='utf-8', newline='\n').write(inventory(cases))
    by_tech = {}
    for c in cases:
        by_tech[c['technique']] = by_tech.get(c['technique'], 0) + 1
    print(f"{len(cases)} cases ({', '.join(f'{k} {v}' for k, v in sorted(by_tech.items()))}) "
          f"over {len({(c['method'], c['path'], c['input']) for c in cases})} inputs of {len({c['operation'] for c in cases})} operations -> {out_path}")


if __name__ == '__main__':
    main(sys.argv[1:])
