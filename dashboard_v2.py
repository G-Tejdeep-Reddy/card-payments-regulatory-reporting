import pathlib,json,streamlit as st,pandas as pd
st.title('Payment reporting control centre — v2')
p=pathlib.Path(st.text_input('Output folder','outputs/v2'))
if not (p/'advanced_metrics.json').exists(): st.stop()
m=json.loads((p/'advanced_metrics.json').read_text()); st.caption('Synthetic simulation; not a regulatory submission')
r=st.selectbox('Reporting run',[1,2]); v=m['runs'][r-1]; st.write(v); st.dataframe(pd.DataFrame(m['runs']))
for name in ['exceptions_v2','regulatory_v2','fraud_v2','adjustments_v2']:
 st.subheader(name); df=pd.read_csv(p/f'{name}_r{r}.csv'); st.dataframe(df); st.download_button('Download '+name,df.to_csv(index=False),name+'.csv')
