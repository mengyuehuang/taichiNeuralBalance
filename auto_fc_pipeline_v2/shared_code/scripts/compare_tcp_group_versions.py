"""Descriptive matched TCP old/reviewed comparison; processing is untouched."""
from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from build_reviewed_cohort_delivery import V2, DISPLAY, audited_runs, reference_functions, frozen_check, sha

def main():
 frozen_check();audit,runs=audited_runs();fz,dc,_,_=reference_functions()
 dest=DISPLAY/'comparison_old_new';dest.mkdir(exist_ok=True)
 ids=audit['cohorts']['TCP'];iu=np.triu_indices(100,1);stats={};groups={};sources=[]
 names=np.load(DISPLAY/'TCP_alpha_pairwise_group_fc.npz')['parcel_names'].astype(str)
 labels=[n.split('_')[1]+' '+n.split('_')[2] for n in names]
 same=np.array([labels[i]==labels[j] for i,j in zip(*iu)])
 hemi=np.array([names[i].split('_')[1]==names[j].split('_')[1] for i,j in zip(*iu)])
 def metrics(stack):
  e=stack[:,iu[0],iu[1]];rng=np.random.default_rng(20261121);splits=[]
  for _ in range(500):
   p=rng.permutation(len(e));splits.append(float(np.corrcoef(e[p[:9]].mean(0),e[p[9:]].mean(0))[0,1]))
  loo=[float(np.corrcoef(x,(e.sum(0)-x)/(len(e)-1))[0,1]) for x in e]
  m=e.mean(0)
  return dict(subject_split_median=float(np.median(splits)),subject_split_5_95=np.percentile(splits,[5,95]).tolist(),leave_one_out_median=float(np.median(loo)),within_minus_between=float(m[same].mean()-m[hemi&~same].mean()))
 for band in ['alpha','beta']:
  stacks={}
  for version in ['old','new']:
   rows=[]
   for sid in ids:
    folder=(V2/'output/TCP_output/tcp_rank_harmonized/outputs'/sid[3:]) if version=='old' else Path(runs[sid]['run'])/'outputs'/sid
    zs=[]
    for hc in ['HC1','HC2','HC3','HC4']:
     files=list((folder/'04_static_fc/pairwise_100parcels').glob(f'*_{hc}_*_{band}_fc.npz'));assert len(files)==1
     p=files[0]
     with np.load(p) as d:
      original=list(d['parcel_names'].astype(str));assert set(original)==set(names)
      order=[original.index(n) for n in names];m=d['fc100_signed'][np.ix_(order,order)]
      assert np.isfinite(m[iu]).all() and np.allclose(m,m.T,equal_nan=True)
      zs.append(fz(m))
     sources.append(dict(version=version,subject=sid,block=hc,band=band,file=str(p),sha256=sha(p)))
    rows.append(dc(np.mean(zs,axis=0)))
   stacks[version]=np.array(rows)
  with np.load(DISPLAY/f'TCP_{band}_pairwise_group_fc.npz') as d:
   np.testing.assert_allclose(stacks['new'],d['participant_centered_fisher_z'],atol=1e-14,equal_nan=True)
  groups[band]={k:v.mean(0) for k,v in stacks.items()}
  a,b=[groups[band][v][iu] for v in ['old','new']]
  stats[band]=dict(old=metrics(stacks['old']),new=metrics(stacks['new']),old_new_edge_r=float(np.corrcoef(a,b)[0,1]),rms_change=float(np.sqrt(np.mean((b-a)**2))))
  np.savez_compressed(dest/f'{band}_comparison.npz',**groups[band],old_participants=stacks['old'],new_participants=stacks['new'],participant_ids=ids,parcel_names=names)
 limit=float(np.percentile(abs(np.concatenate([groups[b][v][iu] for b in groups for v in ['old','new']])),99))
 fig,axes=plt.subplots(2,2,figsize=(14.5,14.5));starts=[i for i in range(100) if i==0 or labels[i]!=labels[i-1]];ticks=(np.array(starts)+np.array(starts[1:]+[100])-1)/2
 for row,version in enumerate(['old','new']):
  for col,band in enumerate(groups):
   ax=axes[row,col];im=ax.imshow(groups[band][version],cmap='RdBu_r',vmin=-limit,vmax=limit,interpolation='nearest')
   ax.xaxis.tick_top();ax.set_xticks(ticks,[labels[i] for i in starts],rotation=90,fontsize=7);ax.set_yticks(ticks,[labels[i] for i in starts],fontsize=7);ax.tick_params(length=0)
   for s in starts[1:]:
    ax.axhline(s-.5,color='black',lw=.8 if s==50 else .25);ax.axvline(s-.5,color='black',lw=.8 if s==50 else .25)
   ax.set_xlabel(f'{version.title()} TCP {band} | n=18',fontsize=13)
 fig.subplots_adjust(left=.11,right=.87,bottom=.08,top=.86,wspace=.34,hspace=.44)
 fig.colorbar(im,cax=fig.add_axes([.915,.24,.018,.48]),extend='both',label='Centered Fisher z | shared scale')
 fig.suptitle('TCP old vs reviewed | pairwise-corrected Schaefer-100',y=.985,fontsize=17)
 fig.text(.5,.95,'Same 18 participants, HC1-HC4; reference averaging and double-centering',ha='center')
 fig.text(.5,.025,'Shared 99th-percentile color scale; descriptive comparison, not proof of denoising accuracy.',ha='center',fontsize=10)
 fig.savefig(dest/'old_new_matched.png',dpi=180);plt.close(fig)
 result=dict(metrics=stats,participants=ids,source_version='Historical tcp_rank_harmonized vs current reviewed epoch_union',color_limit=limit,sources=sources,frozen_scripts_verified=frozen_check())
 (dest/'comparison_metrics.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
 text='# TCP old/new matched comparison - 2026-12-08\n\nOld: local tcp_rank_harmonized outputs. New: final audited reviewed epoch_union outputs. Both contain the same 18 participants and HC1-HC4. This identifies the old numeric source explicitly; exact provenance of an earlier screenshot is not independently established.\n\n[Comparison figure](old_new_matched.png): old above, reviewed below; alpha left, beta right. Same reference Fisher-z, equal four-block average, per-person double-centering and equal participant mean. Shared symmetric 99th-percentile scale; numeric values are not clipped.\n\n| Band | Old-new edge r | Old/new participant-split median r | Old/new leave-one-out median r | Old/new within-minus-between network z |\n|---|---:|---|---|---|\n'
 for band,s in stats.items():
  a,b=s['old'],s['new'];text+=f"| {band} | {s['old_new_edge_r']:.3f} | {a['subject_split_median']:.3f} / {b['subject_split_median']:.3f} | {a['leave_one_out_median']:.3f} / {b['leave_one_out_median']:.3f} | {a['within_minus_between']:.4f} / {b['within_minus_between']:.4f} |\n"
 text+='\nParticipant-split: 500 identical seeded 9-versus-9 splits for each version; correlate the 4,950 unique off-diagonal group edges. This is not a recording time-half measure. Leave-one-out correlates each person with the other 17-person mean. Network contrast is within hemisphere. Percentile ranges in JSON describe random partitions, not confidence intervals for a causal improvement.\n\nThese checks assess group pattern reproducibility, not artifact-removal accuracy. Shared artifacts can also be reproducible. Matching people and blocks does not match retained durations, channel/interval/ICA decisions or every historical processing detail. No causal attribution to one change is justified. No old temporal stability was recomputed, and FC-matrix rank is not substituted for ROI time-series rank. Existing full-cohort rank/stability audits remain authoritative. All 58 frozen scripts and current matrix hashes verified unchanged.\n\nThis comparison is supplementary to the existing 20261208 delivery ZIP; the verified ZIP is unchanged. Files here include figure, numeric comparisons and input hashes.\n'
 (dest/'README.md').write_text(text,encoding='utf-8');print(json.dumps(stats,indent=2))
if __name__=='__main__':main()
