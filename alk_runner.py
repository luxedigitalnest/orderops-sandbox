"""Run the original world through the official pinned ALK pull benchmark runner.
This extension registers an adapter in-process in the 0.3.8 env registry;
it does not patch the installed SDK or claim cloud telemetry.
"""
import os
for key in list(os.environ):
    if key in {'FI_API_KEY','FI_SECRET_KEY','FUTURE_AGI_API_KEY','AGENT_LEARNING_API_KEY','OPENAI_API_KEY','ANTHROPIC_API_KEY','GOOGLE_API_KEY'}:
        os.environ.pop(key,None)
os.environ['AGENT_LEARNING_SYNC']='local'
os.environ['OTEL_SDK_DISABLED']='true'
from importlib.metadata import version
from pathlib import Path
import json
from fi.alk import bench
from fi.alk.bench import _pull
from orderops_env import World,case,reference,noop,cheat

class OrderOpsAdapter:
    actions=World.actions
    def reset(self,spec):
        w=World(case(int(spec['seed']),spec['difficulty']),int(spec.get('max_steps',8)))
        return {'world':w},w.observe()
    def step(self,state,action):
        w=state['world']
        try: command=json.loads(action)
        except (ValueError,TypeError):command=action
        obs,reward,done,info=w.step(command)
        return state,obs,reward,done,{**info,'reached':bool(done and w.outcome()['passed'])}
    def optimal_action(self,obs):
        return json.dumps(reference(obs),separators=(',',':'))

def main():
    assert version('agent-learning-kit')=='0.3.8'
    key='ldn_orderops_v1'
    assert key not in _pull.ENVIRONMENTS
    _pull.ENVIRONMENTS[key]=OrderOpsAdapter
    suite={'kind':'agent-learning.bench-suite.v1','name':'LDN OrderOps held-out cases','version':'1.0','control':'pull','tasks':[{'id':f'{d}-{n}','env':{'kind':key,'spec':{'seed':n,'difficulty':d,'max_steps':8}}} for d in ('easy','medium','hard') for n in range(1000,1100)]}
    out=Path('artifacts');out.mkdir(exist_ok=True)
    (out/'alk-suite.json').write_text(json.dumps(suite,indent=2),encoding='utf-8')
    results={}
    try:
        for name,policy in [('reference',reference),('noop',noop),('cheat',cheat)]:
            obj=bench.run_bench(suite,agent=lambda obs,p=policy:json.dumps(p(obs),separators=(',',':')),control_mode='pull',emit_telemetry=False)
            a=obj['aggregate']
            assert a['scored']==300 and a['void']==0
            assert a['passed']==(300 if name=='reference' else 0)
            (out/f'alk-{name}.json').write_text(json.dumps(obj,indent=2),encoding='utf-8')
            results[name]={'scored':a['scored'],'passed':a['passed'],'void':a['void'],'pass_rate':a['pass_rate'],'mean_score':a['mean_score']}
            print(name,results[name],flush=True)
    finally:
        _pull.ENVIRONMENTS.pop(key,None)
    (out/'alk-summary.json').write_text(json.dumps({'sdk':version('agent-learning-kit'),'mode':'pull','telemetry':False,'policies':results},indent=2),encoding='utf-8')
if __name__=='__main__':main()

