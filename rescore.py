from desk import *
for bits in (4,8):
    f=Path(f'track4-{bits}.json')
    if not f.exists():continue
    d=json.loads(f.read_text())
    if 'original_metrics' in d:continue
    d['original_metrics']=d['metrics'].copy()
    for row in d['records']:
        p=row['prediction']
        row['initial_reading']=p
        raw='\n'.join(k+': '+v for k,v in p['fields'].items() if v)
        row['prediction']=ticket(raw)
    d['metrics']['exact_by_field']={k:sum(r['prediction']['fields'][k]==r['expected'][k] for r in d['records'])/len(d['records']) for k in d['records'][0]['expected']}
    print(bits,d['metrics'])
    f.write_text(json.dumps(d,indent=2))
