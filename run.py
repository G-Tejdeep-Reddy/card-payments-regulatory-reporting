"""Reproducible synthetic payment lifecycle; optional public aggregate calibration.
All money is integer EUR cents. No real cardholder data. SQLite is the local engine.
"""
import argparse, csv, json, sqlite3, random, pathlib, time
from datetime import date,timedelta
ROOT=pathlib.Path(__file__).resolve().parents[1]

def run(n=100000, seed=42, benchmark=None, out=ROOT/'outputs'):
    out=pathlib.Path(out); out.mkdir(parents=True,exist_ok=True)
    rng=random.Random(seed); start=time.time()
    # Public aggregates are NOT transaction records. Optional user-supplied ECB
    # totals calibrate only mean ticket and remote share, not lifecycle probabilities.
    mean,remote=65.,.25; provenance='Illustrative assumptions (not ECB observations)'
    if benchmark:
        with open(benchmark) as f: b=json.load(f)
        mean=b['value_eur']/b['volume']; remote=b['remote_volume']/b['volume']
        assert mean>0 and 0<=remote<=1 and b['source_url'] and b['period']
        provenance=b
    db=out/'payments.sqlite'; db.unlink(missing_ok=True); c=sqlite3.connect(db)
    c.executescript((ROOT/'sql/schema.sql').read_text())
    cards=[(i,rng.choices(['Consumer','SBS','Corporate'],[75,18,7])[0],rng.choice(['DE','FR','NL'])) for i in range(1, max(101,n//10)+1)]
    merchants=[(i,rng.choice(['DE','FR','NL','US']),rng.choice(['5411','5812','5732','5999'])) for i in range(1,501)]
    c.executemany('insert into card values(?,?,?)',cards); c.executemany('insert into merchant values(?,?,?)',merchants)
    a=[]; cl=[]; st=[]; fraud=[]; truth=[]; errors=[]; adjustments=[]
    for i in range(1,n+1):
        card,seg,issuer=rng.choice(cards); merchant,pos,mcc=rng.choice(merchants)
        acquirer=pos if rng.random()<.9 else 'NL'; channel='REMOTE' if rng.random()<remote else 'NON_REMOTE'
        day=(date(2025,1,1)+timedelta(days=rng.randrange(175))).isoformat(); amount=max(100,round(rng.expovariate(1/mean)*100))
        status=rng.choices(['CAPTURED','DECLINED','EXPIRED','REVERSED'],[90,5,3,2])[0]
        captured=amount if rng.random()<.95 else amount*80//100
        a.append((i,card,merchant,day,amount,status,captured if status=='CAPTURED' else 0,channel,acquirer))
        if status!='CAPTURED': continue
        isfraud=rng.random()<.003; fee=captured//100
        truth.append((i,day,issuer,acquirer,pos,channel,mcc,seg,captured,int(isfraud)))
        # One capture per payment in this scoped model; partial capture is legitimate.
        row=(i,i,day,captured,'EUR'); settlement=(i,i,day,captured-fee,fee,'EUR')
        kind=rng.choices(['NONE','MISSING_CLEAR','DUP_CLEAR','BAD_CLEAR','MISSING_SETTLE','BAD_SETTLE','BAD_CURRENCY'],[970,5,5,5,5,5,5])[0]
        if kind!='NONE': errors.append((i,kind))
        if kind!='MISSING_CLEAR': cl.append(row if kind not in ('BAD_CLEAR','BAD_CURRENCY') else (i,i,day,captured+100 if kind=='BAD_CLEAR' else captured,'USD' if kind=='BAD_CURRENCY' else 'EUR'))
        if kind=='DUP_CLEAR': cl.append((n+i,i,day,captured,'EUR'))
        if kind!='MISSING_SETTLE': st.append(settlement if kind!='BAD_SETTLE' else (i,i,day,captured-fee+100,fee,'EUR'))
        if isfraud: fraud.append((i,i,day,captured,'CONFIRMED'))
        if rng.random()<.02: adjustments.append((i,i,'REFUND',captured//2))
        elif rng.random()<.005: adjustments.append((i,i,'CHARGEBACK',captured))
    for table,rows in [('authorization',a),('clearing',cl),('settlement',st),('fraud',fraud),('truth',truth),('injected_error',errors),('adjustment',adjustments)]:
        if rows: c.executemany(f'insert into {table} values('+','.join('?' for _ in rows[0])+')',rows)
    c.commit(); c.executescript((ROOT/'sql/pipeline.sql').read_text())
    def scalar(q): return c.execute(q).fetchone()[0]
    tp=scalar('select count(*) from exceptions e join injected_error i using(txn_id)'); fp=scalar('select count(*) from exceptions e left join injected_error i using(txn_id) where i.txn_id is null'); fn=scalar('select count(*) from injected_error i left join exceptions e using(txn_id) where e.txn_id is null')
    metrics={'authorizations':n,'eligible_truth':len(truth),'exceptions':scalar('select count(*) from exceptions'),'true_positive':tp,'false_positive':fp,'false_negative':fn,'precision':tp/max(1,tp+fp),'recall':tp/max(1,tp+fn),'truth_value_cents':scalar('select coalesce(sum(amount),0) from truth'),'raw_value_cents':scalar('select coalesce(sum(amount),0) from clearing'),'validated_value_cents':scalar('select coalesce(sum(amount),0) from curated'),'release_status':'BLOCKED' if scalar('select count(*) from exceptions') else 'READY_FOR_REVIEW','benchmark':provenance,'seed':seed}
    for view in ['exceptions','regulatory_report','internal_fraud_report','impact','control_summary','segment_report']:
        cur=c.execute('select * from '+view)
        with open(out/(view+'.csv'),'w',newline='') as f:
            w=csv.writer(f); w.writerow([x[0] for x in cur.description]); w.writerows(cur)
    (out/'metrics.json').write_text(json.dumps(metrics,indent=2)); c.commit(); c.close(); return metrics

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--transactions',type=int,default=100000); p.add_argument('--seed',type=int,default=42); p.add_argument('--benchmark'); p.add_argument('--out',default=str(ROOT/'outputs')); args=p.parse_args(); assert args.transactions>0; print(json.dumps(run(args.transactions,args.seed,args.benchmark,args.out),indent=2))
