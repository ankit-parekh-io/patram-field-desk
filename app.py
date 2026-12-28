import streamlit as st
from desk import *
st.set_page_config('Patram Field Desk',layout='wide')
tool=st.sidebar.radio('Choose a tool',['PageTrail','PaiseProof','JalNotice'])
k=['PageTrail','PaiseProof','JalNotice'].index(tool)+2
st.caption('PATRAM 1.5   /   TRACK '+str(k))
st.title(tool)
st.write({2:'Find scholarship deadlines across circulars. Each excerpt links to its source image.',3:'Compare two readings of a payment total. Values are stored in paise. Always verify before paying.',4:'Turn an English water interruption notice into a short, readable service update.'}[k])
files=st.file_uploader('Public or synthetic pages only. One image per page.',type=['png','jpeg','jpg'],accept_multiple_files=True,key=tool)
pages={f'{i+1} · {f.name}':Image.open(f).convert('RGB') for i,f in enumerate(files)}
if not pages:pages={f'Sample {i+1}':example(k,i)[0] for i in range(5 if k==2 else 1)}
import hashlib
key=tool+hashlib.sha256(b''.join(n.encode()+v.tobytes() for n,v in pages.items())).hexdigest()
left,right=st.columns([1,1])
with left:
    pick=st.selectbox('Source page',list(pages),key=key+'pick')
    st.image(pages[pick])
with right:
    if st.button('Read with Patram',type='primary'):
        try:
            with st.spinner('Reading pages'):
                st.session_state[key]={n:process(k,v) for n,v in pages.items()}
        except Exception as e:st.error('Reader unavailable. Check the Patram endpoint. '+str(e)[:160])
    if key in st.session_state:
        result=st.session_state[key]
        if k==2:
            q=st.text_input('Find a deadline by circular number','S2100 last date')
            hits=search(result,q)
            if not hits:st.warning('No matching evidence.')
            for hit in hits:
                st.caption(f"{hit['page']} • around line {hit['line']}")
                st.write(hit['answer'])
                with st.expander('View evidence '+hit['page']):st.image(pages[hit['page']])
        elif k==3:
            item=result[pick]
            st.subheader(item['status'].upper())
            st.write(item['reason'])
            st.json(item)
            st.caption('Shared model errors can survive agreement. No payments are triggered.')
        else:
            item=result[pick]
            st.subheader(item['summary'])
            st.json(item['fields'])
            st.download_button('Save accessible text',item['summary'],'notice.txt')
    else:st.info('Select a sample or supply your own page, then start the reader.')
