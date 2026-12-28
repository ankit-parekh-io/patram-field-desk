"""CORD-v2 retrieval and selective extraction evaluation. Never fit on these pages."""
from desk import *
from evaluate import ocr
def digits(x):
    return re.sub(r'\D','',str(x))
def cases(n):
    from datasets import load_dataset
    ds=load_dataset('naver-clova-ix/cord-v2',split='test',streaming=True)
    for i,row in enumerate(ds):
        if i>=n:break
        gt=json.loads(row['ground_truth'])['gt_parse']
        total=gt.get('total',{})
        if not isinstance(total,dict) or not isinstance(total.get('total_price'),str):continue
        items=gt.get('menu',[])
        if isinstance(items,dict):items=[items]
        names=[x['nm'] for x in items if isinstance(x,dict) and isinstance(x.get('nm'),str)]
        if not names:continue
        yield str(i),row['image'].convert('RGB'),names[0],total['total_price']
def score(rows):
    summary={}
    for key in ['patram','ocr']:
        pages={r['id']:r[key] for r in rows}
        for r in rows:
            hits=search(pages,r['query'])
            r[key+'_hit']=bool(hits and hits[0]['page']==r['id'])
            r[key+'_answer']=bool(r[key+'_hit'] and digits(r['total']) and any(digits(r['total'])==digits(w) for w in pages[r['id']].split()))
        summary[key]=dict(top1=sum(r[key+'_hit'] for r in rows)/len(rows),top1_and_total_present=sum(r[key+'_answer'] for r in rows)/len(rows))
    for key in ['first','both']:
        accepted=[digits(r['a'])==digits(r['total']) for r in rows if digits(r['a']) and (key=='first' or digits(r['a'])==digits(r['b']))]
        summary[key]=dict(coverage=len(accepted)/len(rows),accepted_digit_accuracy=sum(accepted)/len(accepted) if accepted else None,wrong=accepted.count(False))
    return summary
def evaluate(reader=read,n=20):
    rows=[]
    for idx,img,query,total in cases(n):
        rec=dict(id=idx,query=query,total=total,patram=reader(img,prompts[2]),ocr=ocr(img,''))
        rec['a']=reader(img,'Read the final total price from this receipt. Only the printed number, otherwise MISSING.')
        rec['b']=reader(img.convert('L').convert('RGB'),'Copy the total due before cash or change. Return only its number or MISSING.')
        rows.append(rec)
    if not rows:raise RuntimeError('No benchmark rows qualified')
    report=dict(dataset='NAVER CLOVA CORD-v2, CC BY 4.0',tested=len(rows),metrics=score(rows),rows=rows)
    Path('cord-results.json').write_text(json.dumps(report,indent=2))
    print(report['metrics'])
if __name__=='__main__':evaluate()
