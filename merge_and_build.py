import json, os
from daily_picks import DAILY_PICKS

ROOT = os.path.dirname(os.path.abspath(__file__))
catalog = json.load(open(os.path.join(ROOT, 'catalog.json'), encoding='utf-8'))

pt_map = {}
missing_batches = []
for i in range(5):
    path = os.path.join(ROOT, f'batch_{i}_pt.json')
    if not os.path.isfile(path):
        missing_batches.append(i)
        continue
    pt_map.update(json.load(open(path, encoding='utf-8')))

print('batches merged, missing:', missing_batches)
print('pt_map size:', len(pt_map))

no_pt = []
for item in catalog:
    pt = pt_map.get(item['id'])
    if pt:
        item['description_pt'] = pt
    else:
        no_pt.append(item['id'])
        item['description_pt'] = item['description']  # fallback: original
    item['daily'] = item['id'] in DAILY_PICKS
    if item['id'] in DAILY_PICKS:
        item['dailyReason'] = DAILY_PICKS[item['id']]

print('items without translation (using EN fallback):', len(no_pt))
if no_pt:
    print(no_pt[:20])

daily_count = sum(1 for x in catalog if x['daily'])
print('daily picks tagged:', daily_count, 'of', len(DAILY_PICKS))

out_path = os.path.join(ROOT, 'catalog.json')
with open(out_path, 'w', encoding='utf-8') as f:
    json.dump(catalog, f, ensure_ascii=False, indent=2)
print('wrote', out_path)
