"""Read-only sensitivity attribution of TCP old/new group reproducibility."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
from pathlib import Path
import json
import numpy as np
from build_reviewed_cohort_delivery import V2, DISPLAY, reference_functions, audited_runs, frozen_check, sha
D=DISPLAY/'comparison_old_new';out=D/'change_diagnostics';out.mkdir(exist_ok=True)
fz,dc,_,_=reference_functions();audit,runs=audited_runs();frozen_check()
source=json.loads((D/'comparison_metrics.json').read_text());ids=source['participants'];iu=np.triu_indices(100,1)
names=np.load(D/'alpha_comparison.npz')['parcel_names'].astype(str)
rng=np.random.default_rng(20261121);w=np.zeros((500,18))
for row in w: row[rng.permutation(18)[:9]]=1/9
v=1/9-w

def correlations(a,b):
 a=a-a.mean(-1,keepdims=True);b=b-b.mean(-1,keepdims=True)
 return (a*b).sum(-1)/np.sqrt((a*a).sum(-1)*(b*b).sum(-1))
def score(e): return float(np.median(correlations(w@e,v@e)))
result={};meta=[]
for band in ['alpha','beta']:
 x={}
 for version in ['old','new']:
  arr=np.empty((18,4,4950))
  for i,sid in enumerate(ids):
   for h,hc in enumerate(['HC1','HC2','HC3','HC4']):
    rec=next(r for r in source['sources'] if r['version']==version and r['subject']==sid and r['block']==hc and r['band']==band)
    p=Path(rec['file']);assert sha(p)==rec['sha256']
    with np.load(p) as d:
     order=[list(d['parcel_names'].astype(str)).index(n) for n in names]
     arr[i,h]=dc(fz(d['fc100_signed'][np.ix_(order,order)]))[iu]
     meta.append(dict(version=version,subject=sid,block=hc,band=band,samples_used=int(d['samples_used']) if 'samples_used' in d else None,envelope_hz=float(d['envelope_hz_actual']) if 'envelope_hz_actual' in d else None,n_segments=int(d['n_segments']) if 'n_segments' in d else None))
  x[version]=arr
 old,new=x['old'].mean(1),x['new'].mean(1)
 for ver,e in [('old',old),('new',new)]:
  np.testing.assert_allclose(e,np.load(D/f'{band}_comparison.npz')[ver+'_participants'][:,iu[0],iu[1]],atol=1e-14)
 baseline=score(new);a=w@new;b=v@new
 def restore(i,delta): return float(np.median(correlations(a+w[:,i,None]*delta,b+v[:,i,None]*delta)))-baseline
 people=[];blocks=[]
 for i,sid in enumerate(ids):
  template=(new.sum(0)-new[i])/17
  people.append(dict(subject=sid,restore_old_gain=restore(i,old[i]-new[i]),old_new_r=float(correlations(old[i],new[i])),old_to_fixed_new_others_r=float(correlations(old[i],template)),new_to_fixed_new_others_r=float(correlations(new[i],template)),old_edge_sd=float(old[i].std()),new_edge_sd=float(new[i].std())))
  for h in range(4):
   blocks.append(dict(subject=sid,block=f'HC{h+1}',restore_old_gain=restore(i,(x['old'][i,h]-x['new'][i,h])/4),old_new_r=float(correlations(x['old'][i,h],x['new'][i,h]))))
 hc=[]
 for h in range(4):
  hc.append(dict(block=f'HC{h+1}',old_score=score(x['old'][:,h]),new_score=score(x['new'][:,h]),restore_all_old_gain=score(new+(x['old'][:,h]-x['new'][:,h])/4)-baseline))
 def variance(e):
  centered=e-e.mean(1,keepdims=True)
  return dict(group_edge_variance=float(centered.mean(0).var()),between_participant_residual_variance=float(np.mean((centered-centered.mean(0))**2)))
 people.sort(key=lambda r:r['restore_old_gain'],reverse=True);blocks.sort(key=lambda r:r['restore_old_gain'],reverse=True)
 result[band]=dict(old_score=score(old),new_score=baseline,participants=people,blocks=blocks,hc=hc,old_variance=variance(old),new_variance=variance(new))
 print(band,json.dumps(dict(people=people[:6],blocks=blocks[:8],hc=hc,old_variance=variance(old),new_variance=variance(new)),indent=2),flush=True)
(out/'diagnostics.json').write_text(json.dumps(dict(bands=result,input_metadata=meta,frozen_scripts_verified=frozen_check()),indent=2),encoding='utf-8')
text='# TCP old/new change diagnostics\n\nRead-only diagnostic substitutions, not production changes or recommended exclusions. Same 500 seeded 9-vs-9 splits and 4,950 edges as the comparison. Restore-old gain means replacing only one participant (all four HC) or one HC with its historical matrix in an otherwise reviewed cohort, and measuring the change in median split correlation. Positive gain identifies a version change associated with lower current reproducibility; it does not prove bad data or a processing error. Effects are conditional and non-additive.\n'
for band,s in result.items():
 text+=f"\n## {band}\n\nOld/new split r: {s['old_score']:.4f} / {s['new_score']:.4f}.\n\n| Participant | Restore-old gain | Old/new similarity | Old / new correlation to fixed new other-17 mean |\n|---|---:|---:|---|\n"
 for r in s['participants']:
  text+=f"| {r['subject']} | {r['restore_old_gain']:+.4f} | {r['old_new_r']:.3f} | {r['old_to_fixed_new_others_r']:.3f} / {r['new_to_fixed_new_others_r']:.3f} |\n"
 text+='\n| HC | Old split r | New split r | Restore all participants old HC gain |\n|---|---:|---:|---:|\n'
 for r in s['hc']:text+=f"| {r['block']} | {r['old_score']:.3f} | {r['new_score']:.3f} | {r['restore_all_old_gain']:+.4f} |\n"
 text+='\n| Participant / HC | Restore-old gain | Old/new edge r |\n|---|---:|---:|\n'
 for r in s['blocks'][:12]:text+=f"| {r['subject']} {r['block']} | {r['restore_old_gain']:+.4f} | {r['old_new_r']:.3f} |\n"
text+='\nNo EEG preprocessing, ICA, FC parameters, inclusion decisions or production matrices were modified. Group reproducibility is not denoising accuracy, and shared noise may raise it. Source input metadata and descriptive variance decomposition are saved in diagnostics.json. Not included in the existing delivery ZIP.\n'
(out/'README.md').write_text(text,encoding='utf-8')
