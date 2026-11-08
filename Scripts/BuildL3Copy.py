"""Rebuild L3's bilingual catalogue from the scene copy document."""
from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
data=json.loads((root/'Content/Narrative/L3Copy.json').read_text(encoding='utf-8'))
rows=[]
for node in data['nodes'].values():
 rows.append((node['title_zh'],node['title_zh'],node['title_en']))
 if node['zh']:
  rows.append((node['zh'],node['zh'],node['en']))
  rows.extend((old,node['zh'],node['en']) for old in node['original_texts'])
rows.extend((item['old'],item['zh'],item['en']) for item in data['messages'])
escape=lambda s:json.dumps(s,ensure_ascii=False)
(root/'Source/WaterMirrorTown/WML3CopyData.inl').write_text(''.join('{TEXT(%s),TEXT(%s),TEXT(%s)},\n'%tuple(map(escape,row)) for row in rows),encoding='utf-8')
print('L3 bilingual entries:',len(rows))
