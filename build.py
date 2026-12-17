"""Build the reproducible retail case. All amounts are integer INR."""
import random, sqlite3, json, hashlib
from pathlib import Path
import pandas as pd

ROOT=Path(__file__).resolve().parent
DATA=ROOT/'data'
def generate():
    r=random.Random(20261217)
    rows=[]
    for i in range(6000):
        day=pd.Timestamp('2025-01-01')+pd.Timedelta(days=r.randrange(365))
        region=r.choice(['North','South','West','East'])
        category=r.choice(['Footwear','Kitchen','Audio','Bags'])
        channel=r.choice(['Marketplace','Direct'])
        late=r.random()<(.26 if region=='East' else .12)
        delay=r.randint(1,5) if late else r.randint(-2,0)
        price=r.randrange(5,46)*100
        returned=r.random()<(.065+.09*(category=='Footwear')+.07*late+.025*(channel=='Marketplace'))
        reason=r.choice(['Damaged','Changed mind','Wrong item']+(['Fit']*5 if category=='Footwear' else [])) if returned else 'Kept'
        rows.append([f'R{i+1:05}',day.date().isoformat(),region,category,channel,delay,price,reason,price if returned else 0,r.randint(55,160) if returned else 0])
    columns='id date region category channel delay billed reason refund handling'.split()
    raw=pd.DataFrame(rows,columns=columns)
    raw.loc[:99,'region']=raw.loc[:99,'region'].str.lower()+' '
    bad=raw.iloc[:12].copy()
    bad['id']=['X'+str(i) for i in range(12)]
    bad.loc[:5,'refund']=9999
    bad.loc[6:,'date']='2025-02-30'
    return pd.concat([raw,raw.tail(48),bad],ignore_index=True)

def clean(raw):
    df=raw.copy()
    df.region=df.region.str.strip().str.title()
    valid=(pd.to_datetime(df.date,format='%Y-%m-%d',errors='coerce').notna() &
           df.id.notna() & df.refund.between(0,df.billed) & (df.billed>0) &
           (df.handling>=0) & (df.refund==df.billed*(df.reason!='Kept')))
    rejects=df[~valid]
    orders=df[valid].drop_duplicates().copy()
    if orders.id.duplicated().any():
        raise ValueError('Conflicting order IDs require manual review')
    orders['retained']=orders.billed-orders.refund-orders.handling
    return orders,rejects

def main():
    raw=generate()
    raw.to_csv(DATA/'raw.csv',index=False)
    df,bad=clean(pd.read_csv(DATA/'raw.csv'))
    df.to_csv(DATA/'orders.csv',index=False)
    bad.to_csv(DATA/'rejects.csv',index=False)
    with sqlite3.connect(DATA/'lab.db') as conn:
        df.to_sql('orders',conn,index=False,if_exists='replace')
        conn.executescript((ROOT/'sql/analysis.sql').read_text())
        for view in ['monthly','breakdown','risk']:
            pd.read_sql('SELECT * FROM '+view,conn).to_csv(DATA/(view+'.csv'),index=False)
        totals=conn.execute('select count(*),sum(refund),sum(retained) from orders').fetchone()
        assert totals==(len(df),df.refund.sum(),df.retained.sum())
    html=(ROOT/'template.html').read_text(encoding='utf8')
    (ROOT/'dashboard.html').write_text(html.replace('/*DATA*/',df.to_json(orient='records').replace('</','<\\/')),encoding='utf8')
    print(totals,hashlib.sha256((DATA/'raw.csv').read_bytes()).hexdigest())

if __name__=='__main__':
    main()
