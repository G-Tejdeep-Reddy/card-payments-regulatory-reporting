import json,pathlib,streamlit as st,pandas as pd
st.set_page_config(page_title='Payments reporting controls',layout='wide')
p=pathlib.Path(st.text_input('Output folder','outputs'))
if not (p/'metrics.json').exists(): st.error('Run python -m src.run first'); st.stop()
m=json.loads((p/'metrics.json').read_text()); st.title('Payments reporting control centre'); st.caption('Synthetic data • draft only')
st.write('Release status:',m['release_status']); a,b,c=st.columns(3); a.metric('Authorizations',m['authorizations']); b.metric('Exceptions',m['exceptions']); c.metric('Designed error recall',f"{m['recall']:.1%}")
for name in ['control_summary','impact','segment_report','regulatory_report','internal_fraud_report','exceptions']:
    st.subheader(name.replace('_',' ').title()); df=pd.read_csv(p/(name+'.csv')); st.dataframe(df); st.download_button('Download '+name,df.to_csv(index=False),name+'.csv')
