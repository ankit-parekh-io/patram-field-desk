from desk import *
import sys,subprocess,statistics
def run(k,n,reader):
    data=[];pages={};times=[]
    for i in range(n):
        im,gold,lines=example(k,i)
        t=time.perf_counter();pred=process(k,im,reader);times.append(time.perf_counter()-t)
        data.append(dict(index=i,expected=gold,prediction=pred,seconds=times[-1]))
        if k==2:pages[str(i)]=pred
    metrics={'pages':n,'pages_per_minute':60*n/sum(times),'mean_seconds':statistics.mean(times)}
    if k==2:
        for row in data:
            hits=search(pages,row['expected']['query'])
            row['top']=hits[:1]
            row['correct']=bool(hits and hits[0]['page']==str(row['index']) and row['expected']['value'] in hits[0]['answer'])
        metrics['top1_cited_exact']=sum(r['correct'] for r in data)/n
    if k==3:
        for label in ['direct','agreement']:
            ans=[(amount(r['prediction']['readings'][0]) if label=='direct' else r['prediction']['answer'],r['expected']) for r in data]
            accepted=[a==b for a,b in ans if a!=None]
            metrics[label]=dict(coverage=len(accepted)/n,accepted_accuracy=sum(accepted)/len(accepted) if accepted else None,silent_errors=accepted.count(False))
        metrics['routes']=dict(collections.Counter(r['prediction']['status'] for r in data))
    if k==4:
        metrics['exact_by_field']={f:sum(r['expected'][f]==r['prediction']['fields'][f] for r in data)/n for f in data[0]['expected']}
        if 'USD_PER_HOUR' in os.environ:metrics['USD_per_1000_pages']=float(os.environ['USD_PER_HOUR'])*sum(times)/n/3.6
    return dict(metrics=metrics,records=data)
def ocr(im,prompt):
    buf=io.BytesIO();im.save(buf,'PNG')
    return subprocess.check_output(['tesseract','stdin','stdout','--psm','6'],input=buf.getvalue()).decode()
if __name__=='__main__':
    k=int(sys.argv[1]);mode=sys.argv[2]
    if mode=='tesseract' and k!=2:raise ValueError('Baseline only for PageTrail')
    reader={'patram':read,'tesseract':ocr}[mode]
    result=run(k,{2:12,3:15,4:30}[k],reader)
    result['reader']=mode
    print(result['metrics'])
    Path(f'track{k}-{mode}.json').write_text(json.dumps(result,indent=2))
