import json, os, re, sys

ROOT = os.path.dirname(os.path.abspath(__file__))

def parse_frontmatter(text):
    m = re.match(r'^---\s*\n(.*?)\n---\s*\n?(.*)$', text, re.DOTALL)
    if not m:
        return {}, text
    fm_raw, body = m.group(1), m.group(2)
    fm = {}
    # very small yaml subset parser: top-level key: value, with basic
    # multi-line folded scalars (indented continuation lines) and
    # simple `key: [a, b, c]` inline lists. Good enough for these files.
    lines = fm_raw.split('\n')
    key = None
    buf = []
    def flush():
        nonlocal key, buf
        if key is not None:
            val = ' '.join(l.strip() for l in buf).strip()
            fm[key] = val
        key, buf = None, []
    for line in lines:
        if re.match(r'^[A-Za-z_][A-Za-z0-9_-]*:', line):
            flush()
            k, _, v = line.partition(':')
            key = k.strip()
            buf = [v.strip()] if v.strip() else []
        elif line.startswith('  ') and key is not None:
            buf.append(line.strip())
        # ignore nested metadata sub-keys (indented under `metadata:`) for now
    flush()
    return fm, body.strip()

def strip_prompt_defense(body):
    # agents embed a repeated boilerplate "Prompt Defense Baseline" block; drop it
    return re.sub(r'## Prompt Defense Baseline\s*\n(?:\s*- .*\n?)+\n*', '', body).strip()

catalog = []

# --- skills: skills/<name>/SKILL.md ---
skills_dir = os.path.join(ROOT, 'skills')
for name in sorted(os.listdir(skills_dir)):
    path = os.path.join(skills_dir, name, 'SKILL.md')
    if not os.path.isfile(path):
        continue
    text = open(path, encoding='utf-8', errors='replace').read()
    fm, body = parse_frontmatter(text)
    catalog.append({
        'category': 'skill',
        'id': fm.get('name', name),
        'description': fm.get('description', ''),
        'body': body,
    })

# --- agents: agents/<name>.md ---
agents_dir = os.path.join(ROOT, 'agents')
for fname in sorted(os.listdir(agents_dir)):
    if not fname.endswith('.md'):
        continue
    path = os.path.join(agents_dir, fname)
    text = open(path, encoding='utf-8', errors='replace').read()
    fm, body = parse_frontmatter(text)
    catalog.append({
        'category': 'agent',
        'id': fm.get('name', fname[:-3]),
        'description': fm.get('description', ''),
        'model': fm.get('model', ''),
        'tools': fm.get('tools', ''),
        'body': strip_prompt_defense(body),
    })

# --- commands: commands/<name>.md ---
commands_dir = os.path.join(ROOT, 'commands')
for fname in sorted(os.listdir(commands_dir)):
    if not fname.endswith('.md'):
        continue
    path = os.path.join(commands_dir, fname)
    text = open(path, encoding='utf-8', errors='replace').read()
    fm, body = parse_frontmatter(text)
    catalog.append({
        'category': 'command',
        'id': fname[:-3],
        'description': fm.get('description', ''),
        'argumentHint': fm.get('argument-hint', ''),
        'body': body,
    })

out_path = os.path.join(ROOT, 'catalog.json')
with open(out_path, 'w', encoding='utf-8') as f:
    json.dump(catalog, f, ensure_ascii=False, indent=2)

by_cat = {}
for item in catalog:
    by_cat[item['category']] = by_cat.get(item['category'], 0) + 1

print('Total items:', len(catalog))
print(by_cat)
print('Wrote', out_path)
