"""Regroup audited participant displays by ID hundreds; never recompute FC."""
from pathlib import Path
import csv
import re
import numpy as np
import matplotlib.pyplot as plt
import build_reviewed_cohort_delivery as base

DEST = base.V2 / 'output/demographic_group_fc_display'
GROUPS = {1: ('Healthy Young Adults', '100s'),
          2: ('Healthy Older Adults', '200s'),
          4: ('Tai Chi Practitioners', '400s')}


def main():
    frozen = base.frozen_check()
    audit, runs = base.audited_runs()
    prior = base.read(base.DISPLAY / 'provenance.json')
    assert prior['cohorts'] == audit['cohorts']
    for record in prior['sources']:
        assert base.sha(Path(record['file'])) == record['sha256']
    fisher_z, double_center, cell, source = base.reference_functions()
    subjects = sorted(runs)
    members = {g: [s for s in subjects if int(re.search(r'\d+', s)[0]) // 100 == g]
               for g in GROUPS}
    assert [len(members[g]) for g in GROUPS] == [21, 18, 12]
    assert set(sum(members.values(), [])) == set(subjects)
    DEST.mkdir(parents=True, exist_ok=True)
    arrays = {v: {} for v in base.VERSIONS}
    names = None
    # Verify the cached per-participant displays against the audited individual FC inputs.
    for cohort in ('PCD', 'TCP'):
        for band in base.BANDS:
            for version, key in base.VERSIONS.items():
                cached = base.DISPLAY / f'{cohort}_{band}_{version}_group_fc.npz'
                with np.load(cached) as data:
                    current = data['parcel_names'].astype(str)
                    if names is None:
                        names = current.copy()
                    np.testing.assert_array_equal(current, names)
                    np.testing.assert_array_equal(data['participant_ids'], audit['cohorts'][cohort])
                    for sid, displayed in zip(data['participant_ids'], data['participant_centered_fisher_z']):
                        folder = Path(runs[str(sid)]['run']) / 'outputs' / str(sid) / '04_static_fc/pairwise_100parcels'
                        blocks = []
                        for hc in base.BLOCKS:
                            paths = list(folder.glob(f'{sid}_{hc}_*_{band}_fc.npz'))
                            assert len(paths) == 1
                            with np.load(paths[0]) as raw:
                                original = list(raw['parcel_names'].astype(str))
                                order = [original.index(n) for n in names]
                                blocks.append(fisher_z(raw[key][np.ix_(order, order)]))
                        expected = double_center(np.mean(blocks, axis=0))
                        np.testing.assert_allclose(displayed, expected, atol=1e-14, rtol=1e-12, equal_nan=True)
                        arrays[version][str(sid), band] = displayed.copy()
    labels = [' '.join(n.split('_')[1:3]) for n in names]
    starts = [i for i in range(100) if i == 0 or labels[i] != labels[i-1]]
    ticks = (np.array(starts) + np.array(starts[1:] + [100]) - 1) / 2
    iu = np.triu_indices(100, 1)
    limits = {}
    for version in base.VERSIONS:
        stacks = {(g,b): np.array([arrays[version][s,b] for s in members[g]])
                  for g in GROUPS for b in base.BANDS}
        means = {k: v.mean(axis=0) for k,v in stacks.items()}
        limit = float(np.percentile(np.abs(np.concatenate([m[iu] for m in means.values()])),99))
        limits[version] = limit
        fig, axes = plt.subplots(3,2,figsize=(14,19))
        for row, (g, (title, series)) in enumerate(GROUPS.items()):
            for col, band in enumerate(base.BANDS):
                m = means[g,band]
                assert np.isfinite(m[iu]).all() and np.allclose(m,m.T,equal_nan=True)
                ax = axes[row,col]
                im = ax.imshow(m,cmap='RdBu_r',vmin=-limit,vmax=limit,interpolation='nearest')
                ax.xaxis.tick_top()
                ax.set_xticks(ticks,[labels[i] for i in starts],rotation=90,fontsize=7)
                ax.set_yticks(ticks,[labels[i] for i in starts],fontsize=7)
                ax.tick_params(length=0)
                for start in starts[1:]:
                    width = .9 if start == 50 else .25
                    ax.axhline(start-.5,color='black',lw=width,alpha=.6)
                    ax.axvline(start-.5,color='black',lw=width,alpha=.6)
                ax.set_xlabel(f'{title} ({series}), n={len(members[g])}\n{band}',fontsize=12,labelpad=9)
                stem = f'{series}_{band}_{version}_group_fc'
                np.savez_compressed(DEST/(stem+'.npz'),centered_fisher_z=m,
                    participant_centered_fisher_z=stacks[g,band],participant_ids=members[g],
                    parcel_names=names,blocks=base.BLOCKS,color_limit=limit)
                with (DEST/(stem+'.csv')).open('w',newline='',encoding='utf-8') as handle:
                    writer=csv.writer(handle)
                    writer.writerow(['parcel']+list(names))
                    writer.writerows([n]+['' if np.isnan(x) else float(x) for x in values] for n,values in zip(names,m))
        fig.subplots_adjust(left=.11,right=.87,bottom=.065,top=.90,wspace=.34,hspace=.40)
        cax=fig.add_axes([.92,.30,.018,.40])
        fig.colorbar(im,cax=cax,extend='both',label='Centered Fisher z (relative connectivity)')
        label='Pairwise leakage-corrected FC' if version=='pairwise' else 'Uncorrected envelope FC'
        fig.suptitle(label+' | three participant groups',fontsize=17,y=.985)
        fig.text(.5,.966,'Schaefer-100 | HC1-HC4 equally averaged per person | equal participant weights',ha='center',fontsize=10)
        fig.text(.5,.951,'Reference double-centering | one shared color scale across all six panels',ha='center',fontsize=10)
        fig.text(.5,.025,'Descriptive group means, not a significance test. Color limits: 99th percentile of absolute group edge values.',ha='center',fontsize=9)
        stem='FC_three_groups_'+('leakage_corrected' if version=='pairwise' else 'uncorrected')
        fig.savefig(DEST/(stem+'.png'),dpi=180)
        fig.savefig(DEST/(stem+'.pdf'))
        plt.close(fig)
    with (DEST/'participant_groups.csv').open('w',newline='',encoding='utf-8') as handle:
        writer=csv.writer(handle)
        writer.writerow(['subject_id','source_study','id_series','display_group'])
        for g,(label,series) in GROUPS.items():
            writer.writerows([s,s[:3],series,label] for s in members[g])
    base.save(DEST/'provenance.json',dict(groups=members,color_limits=limits,
        method=prior['method'],source_provenance=str(base.DISPLAY/'provenance.json'),
        source_provenance_sha256=base.sha(base.DISPLAY/'provenance.json'),
        reference_sha256=base.sha(base.REFERENCE),reference_cell=cell,
        audited_individual_matrices_verified=1224,participant_displays_reverified=204,
        frozen_scripts_verified=base.frozen_check(),script_sha256=base.sha(Path(__file__)),
        individual_FC_unchanged=True))
    (DEST/'README.md').write_text('''# Reviewed FC grouped by subject-ID hundreds — 2026-12-09

This additional view reorganizes the same 51 reviewed participants: Healthy Young Adults (100s), n=21 (PCD 16 + TCP 5); Healthy Older Adults (200s), n=18 (PCD 17 + TCP 1); Tai Chi Practitioners (400s), n=12 (TCP 12). `participant_groups.csv` lists every member. Study prefixes are retained: PCD101 and TCP101 are different participants. PCD101, PCD203 and PCD213 are also distinct participants; the previously incorrect global IDs are not used to merge them.

The grouping follows the requested ID-based categories. Local reference demographics support the age grouping; `Participant Experience - TCOA 401-416.xlsx`, sheet `Participant Experience (TC)_EEG`, documents Tai Chi experience for all 12 included 400-series participants. The word Healthy follows the requested cohort label, not a new medical eligibility assessment.

Main plot: `FC_three_groups_leakage_corrected.png` / `.pdf`. Companion: `FC_three_groups_uncorrected.png` / `.pdf`. Rows are 100s, 200s, 400s; columns are alpha, beta. A shared symmetric 99th-percentile color limit covers all six panels within each figure. Extremes saturate in color only; numeric values are retained.

The reference method is unchanged: Fisher z per HC, equal average of HC1-HC4 per participant, reference double-centering per participant, equal participant mean within group. Parcel order is LH/RH and seven networks. No EEG processing, exclusions, ICA, source reconstruction, individual FC, or processing parameters changed. All 1,224 audited matrix hashes and 58 frozen scripts were checked. The 204 cached participant display matrices were independently reconstructed from audited FC inputs and matched before regrouping.

Twelve NPZ/CSV group pairs contain alpha/beta for three groups and corrected/uncorrected versions. NPZ includes participant display matrices, IDs, labels and color limits. Diagonals are intentionally masked. These are descriptive centered Fisher-z display matrices, not raw r or significance tests; demographic categories and source study are different classifications.

Earlier PCD/TCP plots and comparisons remain in `../TCP_output/reviewed_group_fc_display/`. The uploaded 20261208 ZIP predates this regrouping and does not contain these additional figures. This folder is the standalone supplemental result; no earlier archive has been silently replaced.
''',encoding='utf-8')
    print({'groups':members,'output':str(DEST),'limits':limits,'frozen_scripts':frozen})


if __name__=='__main__':
    main()
