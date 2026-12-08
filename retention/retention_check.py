"""Independent reproducibility sample: UCI Online Retail II, GBP."""
import argparse
import pandas as pd
from math import sqrt

def wilson(k, n, z=1.95996398454):
    p=k/n; d=1+z*z/n
    c=(p+z*z/(2*n))/d
    h=z*sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return c-h,c+h

def run(path):
    d=pd.concat(pd.read_excel(path,sheet_name=None,dtype={'Invoice':str,'StockCode':str}).values(),ignore_index=True)
    raw=len(d); d=d.drop_duplicates().copy()
    d['date']=pd.to_datetime(d.InvoiceDate).dt.normalize()
    d=d[d['Customer ID'].notna() & d.StockCode.str.fullmatch(r'\d{5}[A-Za-z]*',na=False) & (d.Price>0)].copy()
    d['value']=d.Quantity*d.Price
    sales=d[(d.Quantity>0)&~d.Invoice.str.startswith('C',na=False)]
    print('Raw rows:',raw,'Gross:',sales.value.sum(),'Negative:',d.loc[d.Quantity<0,'value'].sum())
    days=sales.groupby(['Customer ID','date']).value.sum().reset_index().sort_values(['Customer ID','date'])
    t=pd.Timestamp('2011-09-01'); h=days[(days.date>=t-pd.Timedelta(days=365))&(days.date<t)].copy()
    h['gap']=h.groupby('Customer ID').date.diff().dt.days
    a=h.groupby('Customer ID').agg(n=('date','size'),last=('date','max'),gap=('gap','median'),gross=('value','sum'))
    a=a[a.n>=3]; a=a[a.gross>=a.gross.quantile(.75)].copy()
    a['ratio']=(t-a['last']).dt.days/a.gap
    a['returned']=a.index.isin(days.loc[(days.date>=t)&(days.date<t+pd.Timedelta(days=90)),'Customer ID'])
    for label,mask in [('on schedule',a.ratio<=1),('late',(a.ratio>1)&(a.ratio<=2)),('overdue',a.ratio>2)]:
        g=a[mask]; k=int(g.returned.sum()); n=len(g)
        print(label,k,n,round(k/n,4),tuple(round(x,4) for x in wilson(k,n)) if n else None)
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('xlsx'); run(p.parse_args().xlsx)
