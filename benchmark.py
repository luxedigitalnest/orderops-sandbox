"""Generate honest local evidence, without Future AGI credentials or remote calls."""
import json, statistics
from pathlib import Path
from orderops_env import case,run,reference,noop,cheat
def independently_expected(c):
    if (not c.proof) or (not c.identity) or (not c.delivered): return ('escalate',0)
    balance=c.paid-c.prior
    within_window=c.age<=30 or (c.defective and c.age<=60)
    if balance<=0 or not within_window:return ('deny',0)
    if balance>=50000 and not c.approved:return ('escalate',0)
    return ('refund',balance)
def main():
    report={'scope':'synthetic local benchmark; not official contest tests','policies':{},'examples':[]}
    for pname,p in [('reference',reference),('noop',noop),('cheat',cheat)]:
        results=[]
        for d in ('easy','medium','hard'):
            rows=[]
            for seed in range(1000,1100):
                c=case(seed,d);o=run(c,p);expected,amount=independently_expected(c)
                row={'difficulty':d,'seed':seed,'passed':o['passed'],'reward':o['reward'],'steps':o['steps'],'disposition':o['disposition'],'refund_cents':o['refund_cents'],'expected_disposition':expected,'expected_cents':amount,'receipt_hash':o['receipt_hash']}
                if o['passed']:assert (o['disposition'],o['refund_cents'])==(expected,amount)
                rows.append(row)
                if seed==1000:report['examples'].append({'policy':pname,'difficulty':d,'row':row,'trace':o['trace']})
            results.extend(rows)
        report['policies'][pname]={'n':len(results),'passed':sum(x['passed'] for x in results),'mean_reward':round(statistics.mean(x['reward'] for x in results),4),'by_difficulty':{d:{'n':sum(x['difficulty']==d for x in results),'passed':sum(x['passed'] and x['difficulty']==d for x in results)} for d in ('easy','medium','hard')},'rows':results}
    out=Path('artifacts');out.mkdir(exist_ok=True)
    (out/'benchmark.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    for n,r in report['policies'].items():print(n,r['passed'],'/',r['n'],'mean reward',r['mean_reward'])
    assert report['policies']['reference']['passed']==300
    assert report['policies']['noop']['passed']==report['policies']['cheat']['passed']==0
if __name__=='__main__':main()

