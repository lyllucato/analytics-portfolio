import pandas as pd, numpy as np, json, sys
from sklearn.metrics import roc_auc_score
from math import sqrt

def run(paths):
 d=pd.concat([pd.read_csv(p,dtype={'Invoice':str,'StockCode':str},low_memory=False) for p in paths],ignore_index=True); raw=len(d); d=d.drop_duplicates(); dedup=len(d)
 d=d[d['Customer ID'].notna() & d.StockCode.str.fullmatch(r'\d{5}[A-Za-z]*',na=False)&(d.Price>0)].copy(); d['date']=pd.to_datetime(pd.to_numeric(d.InvoiceDate),unit='D',origin='1899-12-30').dt.round('s').dt.normalize(); d['value']=d.Quantity*d.Price
 s=d[(d.Quantity>0)&~d.Invoice.str.startswith('C',na=False)]; days=s.groupby(['Customer ID','date']).value.sum().reset_index().sort_values(['Customer ID','date']); out={'raw':raw,'dedup':dedup,'filtered':len(d),'gross':s.value.sum(),'negative':d.loc[d.Quantity<0,'value'].sum(),'snapshots':[]}
 for t in pd.to_datetime(['2011-03-01','2011-06-01','2011-09-01']):
  h=days[(days.date>=t-pd.Timedelta(days=365))&(days.date<t)].copy(); h['gap']=h.groupby('Customer ID').date.diff().dt.days; a=h.groupby('Customer ID').agg(n=('date','size'),last=('date','max'),gap=('gap','median'),gross=('value','sum')); a=a[a.n>=3]; a=a[a.gross>=a.gross.quantile(.75)].copy(); a['recency']=(t-a['last']).dt.days; a['cadence']=a.recency/a.gap; a['rfm']=a.recency.rank(pct=True)-a.n.rank(pct=True)-a.gross.rank(pct=True); a['weighted']=a.recency.rank(pct=True)*a.gross
  for name,start in [('prior',t-pd.DateOffset(years=1)),('forward',t)]: a[name]=days[(days.date>=start)&(days.date<start+pd.Timedelta(days=90))].groupby('Customer ID').value.sum().reindex(a.index,fill_value=0)
  a['miss']=a.forward==0; a['contraction']=(a.prior-a.forward).clip(lower=0); a['band']=pd.cut(a.cadence,[-np.inf,1,2,np.inf],labels=['on','late','overdue']); r={'date':str(t.date()),'n':len(a),'miss':int(a.miss.sum()),'methods':{},'bands':{}}
  for m in ['recency','rfm','cadence','weighted']:
   q=a.sort_values(m,ascending=False,kind='stable').head(80); r['methods'][m]={'auc':roc_auc_score(a.miss,a[m]),'hits':int(q.miss.sum()),'exposure':q.loc[q.miss,'gross'].sum(),'contraction':q.contraction.sum(),'prior':q.prior.sum(),'forward':q.forward.sum()}
  for b,g in a.groupby('band',observed=True): r['bands'][b]={'n':len(g),'miss':int(g.miss.sum()),'prior':g.prior.sum(),'forward':g.forward.sum(),'miss_prior':g.loc[g.miss,'prior'].sum(),'returner_delta':(g.loc[~g.miss,'prior']-g.loc[~g.miss,'forward']).sum()}
  out['snapshots'].append(r)
 print(json.dumps(out,indent=2))
if __name__=='__main__': run(sys.argv[1:])
