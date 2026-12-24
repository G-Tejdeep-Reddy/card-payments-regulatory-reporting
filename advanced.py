"""Advanced portable SQL simulation. FX rates and lifecycle probabilities are illustrative.
Oracle is used only for evaluation; repairs are independently supplied source revisions.
"""
import argparse, csv, json, random, sqlite3, pathlib, datetime, uuid
from decimal import Decimal, ROUND_HALF_UP
ROOT=pathlib.Path(__file__).resolve().parents[1]
RATES={'EUR':1000000,'USD':920000,'GBP':1170000}
def convert(amount,rate): return (amount*rate+500000)//1000000

def run(n=100000,seed=42,out='outputs/v2',benchmark=None):
    if n<1: raise ValueError('positive transaction count required')
    p=pathlib.Path(out); p.mkdir(parents=True,exist_ok=True); rng=random.Random(seed)
    mean,remote=65,.25; provenance='illustrative assumptions'
    if benchmark:
        b=json.loads(pathlib.Path(benchmark).read_text()); mean=b['value_eur']/b['volume']; remote=b['remote_volume']/b['volume']; provenance=b
        if not (mean>0 and 0<=remote<=1 and b['source_url'] and b['period']): raise ValueError('invalid benchmark')
    db=p/'advanced.sqlite'; db.unlink(missing_ok=True); c=sqlite3.connect(db)
    c.executescript((ROOT/'sql/advanced_schema.sql').read_text())
    rows={k:[] for k in ['auth','capture','clearing','settlement','adjustment','fraud','oracle','injected']}
    for i in range(1,n+1):
        cur=rng.choice(list(RATES)); rate=RATES[cur]; amt=max(100,int(rng.expovariate(1/mean)*100000000/rate)); day=(datetime.date(2025,1,1)+datetime.timedelta(days=rng.randrange(90))).isoformat(); seg=rng.choice(['Consumer','SBS','Corporate']); issuer=rng.choice(['DE','FR','NL']); pos=rng.choice(['DE','FR','NL','GB','US']); channel='REMOTE' if rng.random()<remote else 'NON_REMOTE'; mcc=rng.choice(['5411','5812','5732']); status=rng.choices(['CAPTURED','DECLINED','EXPIRED','REVERSED'],[90,5,3,2])[0]
        total=amt if rng.random()<.9 else amt*8//10
        rows['auth'].append((i,day,cur,amt,status,seg,issuer,pos,channel,mcc,rate))
        if status!='CAPTURED': continue
        parts=[total] if rng.random()<.8 else [total//2,total-total//2]
        kind=rng.choices(['NONE','MISSING_CLEAR','DUP_CLEAR','BAD_AMOUNT','BAD_CURRENCY','MISSING_SETTLE','BAD_SETTLE','LATE'],[965,5,5,5,5,5,5,5])[0]
        if kind!='NONE': rows['injected'].append((i,kind))
        for j,a in enumerate(parts):
            eid=i*10+j; fee=a//100; rows['capture'].append((eid,i,a,cur)); good=(eid,eid,i,a,cur,day,day,1); settle=(eid,eid,i,a-fee,fee,cur,day,1)
            if j==0 and kind!='NONE':
                if kind=='MISSING_CLEAR': pass
                elif kind=='DUP_CLEAR': rows['clearing'].append((eid+n*10,*good[1:])); rows['clearing'].append(good)
                elif kind=='BAD_AMOUNT': rows['clearing'].append((*good[:3],a+100,*good[4:])); pass
                elif kind=='BAD_CURRENCY': rows['clearing'].append((*good[:4],'XXX',*good[5:])); pass
                elif kind=='LATE': rows['clearing'].append((*good[:6],'2025-04-10',1))
                else: rows['clearing'].append(good)
                if kind=='MISSING_SETTLE': pass
                elif kind=='BAD_SETTLE': rows['settlement'].append((*settle[:3],a-fee+100,*settle[4:]))
                else: rows['settlement'].append(settle)
            else: rows['clearing'].append(good); rows['settlement'].append(settle)
        fraud=int(rng.random()<.003); rows['oracle'].append((i,convert(total,rate),fraud))
        if fraud: rows['fraud'].append((i,total,cur,'CONFIRMED'))
        if rng.random()<.03: rows['adjustment'].append((i,rng.choice(['REFUND','CHARGEBACK']),total//2,cur))
    for t,rs in rows.items():
        if rs: c.executemany('INSERT INTO '+t+' VALUES('+','.join('?' for _ in rs[0])+')',rs)
    c.commit()
    def export(name,query):
        q=c.execute(query); f=p/(name+'.csv')
        with f.open('w',newline='') as h: w=csv.writer(h); w.writerow([x[0] for x in q.description]); w.writerows(q)
    results=[]
    for version,cutoff in [(1,'2025-04-05'),(2,'2025-04-15')]:
        c.execute('DELETE FROM run_context'); c.execute('INSERT INTO run_context VALUES (?,?)',(version,cutoff)); c.executescript((ROOT/'sql/advanced_pipeline.sql').read_text())
        for name in ['exceptions_v2','regulatory_v2','fraud_v2','adjustments_v2','lineage_v2']: export(name+'_r'+str(version),'SELECT * FROM '+name)
        q=lambda s:c.execute(s).fetchone()[0]
        count=q('SELECT COUNT(*) FROM exceptions_v2'); truth=q('SELECT COUNT(*) FROM oracle'); valid=q('SELECT COUNT(*) FROM curated_v2'); value=q('SELECT COALESCE(SUM(eur_cents),0) FROM curated_v2'); oracle=q('SELECT COALESCE(SUM(eur_cents),0) FROM oracle'); fp=q('SELECT COUNT(*) FROM exceptions_v2 e LEFT JOIN injected i USING(txn_id) WHERE i.txn_id IS NULL'); fn=q("SELECT COUNT(*) FROM injected i LEFT JOIN exceptions_v2 e USING(txn_id) WHERE e.txn_id IS NULL AND (i.kind<>'LATE' OR (SELECT version FROM run_context)=1)")
        r=dict(version=version,cutoff=cutoff,authorizations=n,truth_volume=truth,validated_volume=valid,exceptions=count,false_positive=fp,false_negative=fn,truth_eur_cents=oracle,validated_eur_cents=value,release='BLOCKED' if count else 'READY_FOR_REVIEW'); results.append(r)
        c.execute('INSERT INTO run_history VALUES (?,?,?,?,?,?)',(version,cutoff,count,valid,value,r['release'])); c.execute('INSERT INTO exception_history SELECT ?,txn_id,control_id FROM exceptions_v2',(version,)); c.commit()
    export('run_history','SELECT * FROM run_history'); export('exception_history','SELECT * FROM exception_history'); c.close(); result={'seed':seed,'benchmark':provenance,'runs':results}; (p/'advanced_metrics.json').write_text(json.dumps(result,indent=2)); return result
if __name__=='__main__':
    a=argparse.ArgumentParser(); a.add_argument('--transactions',type=int,default=100000); a.add_argument('--seed',type=int,default=42); a.add_argument('--out',default='outputs/v2'); a.add_argument('--benchmark'); x=a.parse_args(); print(json.dumps(run(x.transactions,x.seed,x.out,x.benchmark),indent=2))
