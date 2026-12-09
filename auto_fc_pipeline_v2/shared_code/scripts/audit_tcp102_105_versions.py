"""Read-only historical/current TCP102/105 processing evidence audit."""
import os
os.environ['MNE_USE_NUMBA']='false'
import json,csv
from pathlib import Path
from collections import Counter
import numpy as np
import mne
from build_reviewed_cohort_delivery import ROOT,DISPLAY,frozen_check,sha
mne.set_log_level('ERROR')
base=ROOT/'auto_fc_pipeline_v1/outputs/TCP_output';dest=DISPLAY/'comparison_old_new/change_diagnostics';records=[]
def intervals(mask,sf):
 a=np.flatnonzero(np.diff(np.r_[False,mask,False].astype(int))==1);b=np.flatnonzero(np.diff(np.r_[False,mask,False].astype(int))==-1)
 return [[float(x/sf),float(y/sf)] for x,y in zip(a,b)]
for sid in ['102','105']:
 for hc in ['HC1','HC2','HC3','HC4']:
  record=dict(subject='TCP'+sid,block=hc);masks={}
  for ver,folder in [('old',base),('new',base/f'outputs/tcp{sid}_review/{hc}/reviewed_fit')]:
   stem=f'{sid}_{hc}';ip=folder/f'ICA/{stem}-ica.fif';bp=folder/f'Backprojected/{stem}_backproject_raw.fif';pp=folder/f'PreICA/{stem}_preica_raw.fif'
   cp=folder/('ICA_Review/'+(sid+'/' if ver=='old' else '')+stem+'_ica_review.csv')
   rows=list(csv.DictReader(cp.open(encoding='utf-8-sig')));i=mne.preprocessing.read_ica(ip,verbose=False);r=mne.io.read_raw_fif(bp,preload=False,verbose=False)
   ids=[int(x['component']) for x in rows];assert set(ids)==set(range(i.n_components_)) and len(set(ids))==len(ids)
   ex=sorted(int(x['component']) for x in rows if any(str(x.get('review_exclude'+str(n),'')).lower().strip() in ['true','1','1.0','yes','y'] for n in [1,2,3]))
   sf=r.info['sfreq'];mask=np.zeros(r.n_times,bool);ann=[]
   for a,d,t in zip(r.annotations.onset,r.annotations.duration,r.annotations.description):
    if t.lower().startswith('bad'):
     start=max(0,round((a-r.first_time)*sf));stop=min(r.n_times,round((a-r.first_time+d)*sf));mask[start:stop]=True;ann.append([round(float(a-r.first_time),6),round(float(a-r.first_time+d),6),str(t)])
   masks[ver]=mask
   # Validate saved review exclusions against stored backprojection at three short excerpts.
   pre=mne.io.read_raw_fif(pp,preload=False,verbose=False);checks=[]
   for ref in [False,True]:
    errors=[]
    for t in [10,100,200]:
     x=pre.copy().crop(tmin=t,tmax=t+1).load_data()
     if ref:x.set_eeg_reference('average',projection=False,verbose=False)
     i.apply(x,exclude=ex,verbose=False)
     y=r.get_data(picks=i.ch_names,start=round(t*sf),stop=round(t*sf)+x.n_times)
     z=x.get_data(picks=i.ch_names);errors.append(float(np.linalg.norm(z-y)/max(np.linalg.norm(y),1e-30)))
    checks.append(dict(average_reference=ref,max_relative_error=max(errors)))
   best=min(checks,key=lambda x:x['max_relative_error'])
   ev=i.pca_explained_variance_;cum=np.cumsum(ev)/ev.sum()
   top=i.get_components();loadings={str(k):[(i.ch_names[j],float(abs(top[j,k])/np.max(abs(top[:,k])))) for j in np.argsort(abs(top[:,k]))[-3:][::-1]] for k in range(i.n_components_)}
   record[ver]=dict(ica_channels=i.ch_names,bp_bad_channels=r.info['bads'],n_components=i.n_components_,saved_ica_exclude=i.exclude,review_excluded=ex,retained_components=sorted(set(ids)-set(ex)),retained_count=len(ids)-len(ex),excluded_label_counts=dict(Counter(x['iclabel'] for x in rows if int(x['component']) in ex)),component_rows=rows,ica_top_channel_loadings=loadings,ica_pca_first_fraction=float(cum[0]),ica_pca_cumulative_at_n=float(cum[i.n_components_-1]),bp_duration=r.n_times/sf,bad_seconds=float(mask.sum()/sf),bad_intervals=intervals(mask,sf),annotations=ann,review_bp_check=checks,best_check=best,paths=dict(ica=str(ip),bp=str(bp),preica=str(pp),review=str(cp)),sha256=dict(ica=sha(ip),bp=sha(bp),review=sha(cp)))
  assert len(masks['old'])==len(masks['new'])
  record['interval_changes']=dict(newly_excluded=intervals(masks['new']&~masks['old'],sf),no_longer_excluded=intervals(masks['old']&~masks['new'],sf))
  records.append(record)
  print(json.dumps({k:v for k,v in record.items() if k not in ['old','new']}),flush=True)
  for ver in ['old','new']:
   d=record[ver];print(ver,{k:d[k] for k in ['n_components','retained_count','review_excluded','bad_seconds','ica_pca_first_fraction','best_check']},flush=True)
(dest/'upstream_102_105.json').write_text(json.dumps(dict(records=records,frozen_scripts_verified=frozen_check()),indent=2),encoding='utf-8')
