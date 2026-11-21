"""OpenAPI-driven EP / 3-point BVA test-data generator for the SQE Build Order API tests.

Reads tests/team/api/openapi/sqe-build-api.json (OpenAPI 3.0) and a fixture context, and writes
deterministic test cases to tests/team/api/generated/test_data.json. The API tests in
test_generated_data.py are parameterised from that file.

Algorithm (one leaf input at a time):
  1. Flatten every operation's path/query parameters and request-body fields into leaf inputs
     (nested arrays become e.g. items[0].quantity). $ref is resolved; readOnly fields are skipped.
  2. Build ONE valid base request per operation from x-sqe-valid-example values (required fields only).
  3. For each leaf, derive partitions and boundaries from its schema keywords and produce cases that
     change only that leaf, leaving every other input valid:
       number  : BVA below/at/above the lower bound and the effective upper bound
                 (min(maximum, x-sqe-runtime-maximum from the fixture context)), step = multipleOf;
                 EP valid representative, below minimum, above runtime and schema maximum,
                 too many decimal places, wrong type, null, omitted
       integer : with minimum/maximum -> BVA step 1; ids -> valid fixture reference, nonexistent id,
                 x-sqe-invalid-references, wrong type, null, omitted; enum -> each member + non-member
       boolean : true, false, non-boolean, null, omitted
       string  : enum members + non-member; maxLength/minLength -> BVA on length
       array   : minItems -> empty list; wrong type; omitted
  4. Unknown schema keywords or types raise UnsupportedSchema (nothing is silently ignored).
Decimal values are computed with decimal.Decimal and emitted as strings, so boundaries are exact.

Usage:
  python tests/team/api/generate_test_data.py [--spec S] [--context C] [--out O] [--inventory-md M]
  python tests/team/api/generate_test_data.py diff OLD.json NEW.json
Standard library only.
"""

import argparse
import copy
import hashlib
import json
import re
import sys
from decimal import Decimal

HERE = 'tests/team/api'
DEFAULTS = {'spec': f'{HERE}/openapi/sqe-build-api.json', 'context': f'{HERE}/openapi/fixture-context.json',
            'out': f'{HERE}/generated/test_data.json'}
SUPPORTED = {'type', 'format', 'minimum', 'maximum', 'exclusiveMinimum', 'exclusiveMaximum', 'multipleOf',
             'enum', 'default', 'nullable', 'maxLength', 'minLength', 'minItems', 'items', 'properties',
             'required', 'description', 'readOnly'}
TYPES = {'integer', 'number', 'boolean', 'string', 'array', 'object'}
METHODS = ('get', 'post', 'put', 'patch', 'delete')
OMIT = '<omitted>'


class UnsupportedSchema(ValueError):
    """Raised for schema features this generator does not implement."""


# ------------------------------------------------------------------ schema helpers
def resolve(spec, node):
    while isinstance(node, dict) and '$ref' in node:
        target = spec
        for part in node['$ref'].lstrip('#/').split('/'):
            target = target[part]
        node = target
    return node


def check(where, schema):
    unknown = sorted(k for k in schema if k not in SUPPORTED and not k.startswith('x-sqe-'))
    if unknown:
        raise UnsupportedSchema(f'{where}: unsupported schema keyword(s) {unknown}')
    if schema.get('type') not in TYPES:
        raise UnsupportedSchema(f"{where}: unsupported or missing type {schema.get('type')!r}")


def leaves(spec, schema, prefix):
    """Flatten a body schema into [(path, schema, required)]; arrays add path[0].<field> leaves."""
    schema = resolve(spec, schema)
    check(prefix or 'body', schema)
    out = []
    required = set(schema.get('required', []))
    for name, sub in schema.get('properties', {}).items():
        sub = resolve(spec, sub)
        path = f'{prefix}.{name}' if prefix else name
        check(path, sub)
        if sub.get('readOnly'):
            continue
        out.append((path, sub, name in required))
        if sub['type'] == 'array':
            out += leaves(spec, sub['items'], f'{path}[0]')
        elif sub['type'] == 'object':
            out += leaves(spec, sub, path)
    return out


def example(spec, schema, where):
    """Valid base value: x-sqe-valid-example, or an object/array built from its required parts."""
    schema = resolve(spec, schema)
    if 'x-sqe-valid-example' in schema:
        return schema['x-sqe-valid-example']
    if schema['type'] == 'object':
        return {n: example(spec, s, f'{where}.{n}') for n, s in schema.get('properties', {}).items()
                if n in schema.get('required', [])}
    if schema['type'] == 'array':
        return [example(spec, schema['items'], f'{where}[0]')]
    raise UnsupportedSchema(f'{where}: required input has no x-sqe-valid-example')


def set_path(body, path, value):
    """Set (or with OMIT, delete) a value at a path such as items[0].quantity."""
    tokens = re.findall(r'[^.\[\]]+|\[\d+\]', path)
    node = body
    for tok in tokens[:-1]:
        node = node[int(tok[1:-1])] if tok.startswith('[') else node[tok]
    last = tokens[-1]
    if value is OMIT:
        node.pop(last, None)
    else:
        node[last] = value


def fmt(value, step):
    places = max(0, -step.as_tuple().exponent)
    return f'{value:.{places}f}'


# ------------------------------------------------------------------ partitions per input
def partitions(schema, required, ctx):
    """Return [(technique, label, value, expected, note)] for one leaf input."""
    t, out = schema['type'], []
    nullable = schema.get('nullable', False)

    def common(wrong_type='abc'):
        out.append(('EP', 'invalid-wrong-type', wrong_type, 'invalid', 'type'))
        out.append(('EP', 'null', None, 'valid' if nullable else 'invalid', 'nullable' if nullable else 'not nullable'))
        out.append(('EP', 'omitted', OMIT, 'invalid' if required else 'valid', 'required' if required else 'optional (default used)'))

    if t == 'number':
        if 'multipleOf' not in schema or 'minimum' not in schema:
            raise UnsupportedSchema('number input needs multipleOf (BVA step) and minimum')
        step, lo = Decimal(str(schema['multipleOf'])), Decimal(str(schema['minimum']))
        lo_ex = bool(schema.get('exclusiveMinimum'))
        hi_static = Decimal(str(schema['maximum'])) if 'maximum' in schema else None
        hi_static_ex = bool(schema.get('exclusiveMaximum'))
        hi, hi_ex, hi_src = hi_static, hi_static_ex, 'maximum'
        rt = schema.get('x-sqe-runtime-maximum')
        if rt:
            if rt['context'] not in ctx.get('runtime', {}):
                raise UnsupportedSchema(f"runtime maximum {rt['context']!r} missing from the fixture context")
            hi_rt = Decimal(ctx['runtime'][rt['context']])
            if hi is None or hi_rt < hi:
                hi, hi_ex, hi_src = hi_rt, not rt.get('inclusive', True), f"runtime:{rt['context']}"
        if hi is None:
            raise UnsupportedSchema('number input needs maximum or x-sqe-runtime-maximum for upper-boundary BVA')

        def ok(v):
            return ((v > lo) if lo_ex else (v >= lo)) and ((v < hi) if hi_ex else (v <= hi)) \
                and (hi_static is None or (v < hi_static if hi_static_ex else v <= hi_static)) and v % step == 0

        for name, b in (('lower', lo), ('upper', hi)):
            for off, lab in ((-step, 'below'), (Decimal(0), 'at'), (step, 'above')):
                v = b + off
                out.append(('BVA', f'{name}-{lab}', fmt(v, step), 'valid' if ok(v) else 'invalid',
                            f"{name} bound {fmt(b, step)} ({'minimum' if name == 'lower' else hi_src}, "
                            f"{'exclusive' if (lo_ex if name == 'lower' else hi_ex) else 'inclusive'}), step {step}"))
        mid = ((lo + hi) / 2).quantize(step)
        out.append(('EP', 'valid-representative', fmt(mid, step), 'valid' if ok(mid) else 'invalid', 'inside the valid range'))
        out.append(('EP', 'invalid-below-minimum', fmt(lo - 1, step), 'invalid', 'clearly below the minimum'))
        if rt:
            out.append(('EP', 'invalid-above-runtime-maximum', fmt(hi + 1, step), 'invalid', f'above {hi_src}'))
        if hi_static is not None and (hi_static != hi):
            out.append(('EP', 'invalid-above-schema-maximum', fmt(hi_static + step, step), 'invalid', 'more integer digits than the schema allows'))
        fine = step / 10
        out.append(('EP', 'invalid-too-many-decimal-places', fmt(mid + fine, fine), 'invalid', f'precision finer than {step}'))
        common()
    elif t == 'integer' and 'enum' in schema:
        for v in schema['enum']:
            out.append(('EP', f'enum-{v}', v, 'valid', 'enum member'))
        out.append(('EP', 'invalid-not-in-enum', max(schema['enum']) + 1, 'invalid', 'integer outside the enum'))
        common()
    elif t == 'integer' and ('minimum' in schema or 'maximum' in schema):
        for name, key in (('lower', 'minimum'), ('upper', 'maximum')):
            if key in schema:
                b = schema[key]
                for off, lab in ((-1, 'below'), (0, 'at'), (1, 'above')):
                    v = b + off
                    valid = (v >= schema.get('minimum', v)) and (v <= schema.get('maximum', v))
                    out.append(('BVA', f'{name}-{lab}', v, 'valid' if valid else 'invalid', f'{key} {b}, step 1'))
        out.append(('EP', 'invalid-wrong-type', 'abc', 'invalid', 'type'))
        out.append(('EP', 'omitted', OMIT, 'invalid' if required else 'valid', 'required' if required else 'optional'))
    elif t == 'integer':
        if 'x-sqe-valid-example' in schema:
            out.append(('EP', 'valid-reference', schema['x-sqe-valid-example'], 'valid', 'existing compatible record'))
        out.append(('EP', 'invalid-nonexistent-id', ctx['nonexistent_id'], 'invalid', 'no such record'))
        for ref in schema.get('x-sqe-invalid-references', []):
            out.append(('EP', f"invalid-{ref['label']}", ref['value'], 'invalid',
                        ref.get('rule') or ref.get('assumption', '') + (f" [known defect {ref['known_defect']}]" if ref.get('known_defect') else '')))
        common()
    elif t == 'boolean':
        out.append(('EP', 'true', True, 'valid', 'boolean'))
        out.append(('EP', 'false', False, 'valid', 'boolean'))
        common(wrong_type='not-a-boolean')
    elif t == 'string' and 'enum' in schema:
        for v in schema['enum']:
            out.append(('EP', f'enum-{v}', v, 'valid', 'enum member'))
        out.append(('EP', 'invalid-not-in-enum', 'not-a-choice', 'invalid', 'string outside the enum'))
        out.append(('EP', 'null', None, 'valid' if nullable else 'invalid', 'nullable' if nullable else 'not nullable'))
        out.append(('EP', 'omitted', OMIT, 'invalid' if required else 'valid', 'required' if required else 'optional (default used)'))
    elif t == 'string':
        out.append(('EP', 'valid-text', 'SQE test text', 'valid', 'ordinary text'))
        for key, cmp_ in (('minLength', 'min'), ('maxLength', 'max')):
            if key in schema:
                n = schema[key]
                for off, lab in ((-1, 'below'), (0, 'at'), (1, 'above')):
                    length = n + off
                    if length < 0:
                        continue
                    valid = length >= schema.get('minLength', 0) and length <= schema.get('maxLength', length)
                    out.append(('BVA', f'length-{cmp_}-{lab}', 'x' * length, 'valid' if valid else 'invalid', f'{key} {n}, step 1 character'))
        out.append(('EP', 'omitted', OMIT, 'invalid' if required else 'valid', 'required' if required else 'optional'))
    elif t == 'array':
        if 'minItems' in schema:
            out.append(('EP', 'invalid-empty-list', [], 'invalid' if schema['minItems'] > 0 else 'valid', f"minItems {schema['minItems']}"))
        out.append(('EP', 'invalid-wrong-type', 'abc', 'invalid', 'type'))
        out.append(('EP', 'omitted', OMIT, 'invalid' if required else 'valid', 'required' if required else 'optional'))
    elif t == 'object':
        out.append(('EP', 'omitted', OMIT, 'invalid' if required else 'valid', 'required' if required else 'optional'))
    return out


def bounds(schema, ctx):
    """Lower bound, upper bound and step for the inventory table (numeric inputs only)."""
    if schema['type'] not in ('number', 'integer') or 'enum' in schema:
        return '-', '-', '-'
    if schema['type'] == 'integer' and 'minimum' not in schema and 'maximum' not in schema:
        return '-', '-', '-'
    lo = schema.get('minimum', '-')
    if schema.get('exclusiveMinimum'):
        lo = f'> {lo}'
    hi = schema.get('maximum', '-')
    rt = schema.get('x-sqe-runtime-maximum')
    if rt:
        hi = f"<= {rt['context']} (fixture: {ctx['runtime'][rt['context']]}); schema max {hi}"
    return lo, hi, schema.get('multipleOf', 1)


# ------------------------------------------------------------------ generation
def generate(spec, ctx):
    cases, inventory, seen = [], [], set()
    for path_tmpl, item in spec['paths'].items():
        for method in METHODS:
            op = item.get(method)
            if not op:
                continue
            op_id = op['operationId']
            params = [resolve(spec, p) for p in op.get('parameters', [])]
            base_path = {p['name']: example(spec, p['schema'], p['name']) for p in params if p['in'] == 'path'}
            base_query = {p['name']: example(spec, p['schema'], p['name']) for p in params if p['in'] == 'query' and p.get('required')}
            body_schema = op.get('requestBody', {}).get('content', {}).get('application/json', {}).get('schema')
            base_body = example(spec, body_schema, op_id) if body_schema else None
            inputs = [(p['in'], p['name'], resolve(spec, p['schema']), p.get('required', False)) for p in params]
            if body_schema:
                inputs += [('body', path, sch, req) for path, sch, req in leaves(spec, body_schema, '')]
            for loc, name, sch, req in inputs:
                check(f'{op_id}:{name}', sch)
                parts = partitions(sch, req, ctx)
                if loc == 'path':   # a URL path segment cannot be null or omitted (that is a different route)
                    parts = [p for p in parts if p[1] not in ('null', 'omitted')]
                lo, hi, step = bounds(sch, ctx)
                inventory.append({
                    'endpoint': path_tmpl, 'method': method.upper(), 'operation': op_id, 'input': name, 'location': loc,
                    'type': sch['type'] + (f"/{sch['format']}" if 'format' in sch else ''), 'required': req,
                    'valid_classes': sorted({lab for tech, lab, _, exp, _ in parts if exp == 'valid' and tech == 'EP'}),
                    'invalid_classes': sorted({lab for tech, lab, _, exp, _ in parts if exp == 'invalid' and tech == 'EP'}),
                    'lower': lo, 'upper': hi, 'step': step,
                    'bva_points': [lab for tech, lab, *_ in parts if tech == 'BVA'],
                    'source': sch.get('x-sqe-source', 'live schema'),
                    'requirement': sch.get('x-sqe-requirement', ''),
                    'techniques': sorted({tech for tech, *_ in parts}),
                })
                for tech, label, value, expected, note in parts:
                    case_id = f'{op_id}:{loc}:{name}:{tech}:{label}'
                    if case_id in seen:
                        raise UnsupportedSchema(f'duplicate case id {case_id}')
                    seen.add(case_id)
                    body, pathp, query = copy.deepcopy(base_body), dict(base_path), dict(base_query)
                    if loc == 'body':
                        set_path(body, name, value)
                    elif loc == 'path':
                        pathp[name] = value
                    elif value is OMIT:
                        query.pop(name, None)
                    else:
                        query[name] = value
                    cases.append({
                        'id': case_id, 'operation': op_id, 'method': method.upper(), 'endpoint': path_tmpl,
                        'input': name, 'location': loc, 'technique': tech, 'partition': label,
                        'value': value if value is not OMIT else None, 'omitted': value is OMIT,
                        'expected': expected, 'note': note,
                        'requirement': sch.get('x-sqe-requirement', ''), 'source': sch.get('x-sqe-source', ''),
                        'path_params': pathp, 'query': query, 'body': body,
                    })
    return {
        'generator': 'tests/team/api/generate_test_data.py',
        'spec_title': spec['info']['title'], 'spec_version': spec['info']['version'],
        'spec_sha256': hashlib.sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest(),
        'context': ctx,
        'summary': {
            'operations': len({c['operation'] for c in cases}), 'inputs': len(inventory), 'cases': len(cases),
            'ep_cases': sum(c['technique'] == 'EP' for c in cases),
            'bva_cases': sum(c['technique'] == 'BVA' for c in cases),
            'bva_sets': sum(len(i['bva_points']) // 3 for i in inventory),
            'valid': sum(c['expected'] == 'valid' for c in cases), 'invalid': sum(c['expected'] == 'invalid' for c in cases),
        },
        'inventory': inventory,
        'cases': cases,
    }


def write_json(data, path):
    import os
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, indent=1, sort_keys=True, ensure_ascii=False)
        f.write('\n')


def inventory_markdown(data):
    rows = ['| Endpoint | Method | Input | In | Type | Req. | Valid classes | Invalid classes | Lower | Upper | Step | BVA points | Technique | Source | FR/BR |',
            '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for i in data['inventory']:
        rows.append('| ' + ' | '.join(str(x) for x in (
            f"`{i['endpoint']}`", i['method'], f"`{i['input']}`", i['location'], i['type'], 'yes' if i['required'] else 'no',
            ', '.join(i['valid_classes']) or '-', ', '.join(i['invalid_classes']) or '-', i['lower'], i['upper'], i['step'],
            ', '.join(i['bva_points']) or '-', ' + '.join(i['techniques']), i['source'], i['requirement'])) + ' |')
    return '\n'.join(rows) + '\n'


def diff(old, new):
    """Compare two generated files case by case (used for the constraint-change demonstration)."""
    o = {c['id']: c for c in old['cases']}
    n = {c['id']: c for c in new['cases']}
    lines = [f"old spec {old['spec_sha256'][:12]} -> new spec {new['spec_sha256'][:12]}",
             f"cases: {len(o)} -> {len(n)}"]
    for cid in sorted(set(o) - set(n)):
        lines.append(f"REMOVED  {cid}  value={o[cid]['value']!r} expected={o[cid]['expected']}")
    for cid in sorted(set(n) - set(o)):
        lines.append(f"ADDED    {cid}  value={n[cid]['value']!r} expected={n[cid]['expected']}")
    for cid in sorted(set(o) & set(n)):
        a, b = o[cid], n[cid]
        if (a['value'], a['expected']) != (b['value'], b['expected']):
            lines.append(f"CHANGED  {cid}  value {a['value']!r} -> {b['value']!r}, expected {a['expected']} -> {b['expected']}")
    return '\n'.join(lines)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] == 'diff':
        old, new = (json.load(open(p, encoding='utf-8')) for p in argv[1:3])
        print(diff(old, new))
        return 0
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--spec', default=DEFAULTS['spec'])
    ap.add_argument('--context', default=DEFAULTS['context'])
    ap.add_argument('--out', default=DEFAULTS['out'])
    ap.add_argument('--inventory-md')
    args = ap.parse_args(argv)
    spec = json.load(open(args.spec, encoding='utf-8'))
    ctx = json.load(open(args.context, encoding='utf-8'))
    data = generate(spec, ctx)
    write_json(data, args.out)
    if args.inventory_md:
        with open(args.inventory_md, 'w', encoding='utf-8', newline='\n') as f:
            f.write(inventory_markdown(data))
    print(f"generated {data['summary']} -> {args.out}")
    return 0


if __name__ == '__main__':
    sys.exit(main())
