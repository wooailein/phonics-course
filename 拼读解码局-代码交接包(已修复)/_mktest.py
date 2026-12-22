# -*- coding: utf-8 -*-
"""从 _content.py 导出每节的"应有长相"，供 _test.js 对照。"""
import io, os, json, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from _content import LESSONS

out = []
for L in LESSONS:
    q = L['q1'][0]
    lw = q['w'].lower(); lc = q['c'].lower()
    i = q.get('i', lw.find(lc))
    out.append({
        'id': L['id'], 'badge': L['badge'], 'name': L['name'],
        'grid': len(L['grid']), 'need': L['need'],
        'tease': len(L['tease']),
        'n1': len(L['q1']), 'n2': len(L['build']), 'npic': len(L['pic']),
        'n3': len(L['ear']), 'n4': len(L['read']),
        'hl': q['w'][i:i+len(lc)],          # 第 1 题该高亮的串
        'ans0': q['ans'],
    })
p = os.path.join(HERE, '_expect.json')
io.open(p, 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False, indent=0))
print('wrote', p, len(out), '节')
