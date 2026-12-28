from desk import *
pages={}
for i in range(30):
    im,truth,lines=example(4,i)
    assert ticket('\n'.join(lines))['fields']==truth
    assert ticket('\n'.join(lines+lines))['summary'].startswith('Check')
    _,truth,lines=example(2,i)
    pages[str(i)]='\n'.join(lines)
for i in range(30):
    truth=example(2,i)[1]
    h=search(pages,truth['query'])[0]
    assert h['page']==str(i) and truth['value'] in h['answer']
assert guard('₹1,23,456.50','123456.5')['answer']==12345650
assert guard('120','1200')['status']=='review'
assert guard('MISSING','1200')['status']=='review'
assert guard('unknown','-4')['status']=='abstain'
assert guard('12,3','12,3')['status']=='abstain'
assert not search(pages,'nonexistent')
print('Logic checks passed. These tests do not run Patram.')
