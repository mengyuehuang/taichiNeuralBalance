"""Display/package audited PCD+TCP results without recomputing individual FC.

Reference transformations are loaded directly from Step0b notebook cell 0b.6.
Run --figures-only, visually inspect PNG/PDF, then --package-only.
"""
from pathlib import Path
import argparse
import ast
import csv
import hashlib
import json
import shutil
import zipfile
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[3]
V2 = ROOT / 'auto_fc_pipeline_v2'
REFERENCE = ROOT / 'references/Step0b_Connectome_Sanity_Check_100parcels.ipynb'
AUDIT = V2 / 'maintenance/final_cohort_audit_20261208_completed'
DISPLAY = V2 / 'output/TCP_output/reviewed_group_fc_display'
BANDS = ('alpha', 'beta')
BLOCKS = ('HC1', 'HC2', 'HC3', 'HC4')
NETWORKS = ('Vis', 'SomMot', 'DorsAttn', 'SalVentAttn', 'Limbic', 'Cont', 'Default')
VERSIONS = {'pairwise': 'fc100_signed', 'uncorrected': 'fc100_uncorrected'}


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def save(path, data):
    path.write_text(json.dumps(data, indent=2), encoding='utf-8')


def sha(path):
    with path.open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def frozen_check():
    folder = ROOT / 'auto_fc_pipeline_v1/maintenance/tcp_protocol_freeze_20261123'
    allowed = {r['path']: r['after'] for r in read(folder / 'authorized_changes.json')}
    records = read(folder / 'script_sha256.json')
    for r in records:
        assert sha(ROOT / r['path']) == allowed.get(r['path'], r['sha256']), r['path']
    return len(records)


def audited_runs():
    audit = read(AUDIT / 'audit.json')
    assert len(audit['cohorts']['PCD']) == 33 and len(audit['cohorts']['TCP']) == 18
    runs = {r['subject']: r for r in audit['runs']}
    assert len(runs) == 51
    for r in runs.values():
        assert len(r['matrices']) == 24
        for m in r['matrices']:
            assert sha(Path(m['file'])) == m['sha256'], m['file']
    return audit, runs


def reference_functions():
    cells = read(REFERENCE)['cells']
    matches = [(i, ''.join(c.get('source', []))) for i, c in enumerate(cells)
               if 'def double_center(' in ''.join(c.get('source', []))]
    assert len(matches) == 1
    index, source = matches[0]
    nodes = [n for n in ast.parse(source).body
             if isinstance(n, ast.FunctionDef) and n.name in ('fisher_z', 'double_center')]
    assert len(nodes) == 2
    namespace = {'np': np}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(REFERENCE), 'exec'), namespace)
    return namespace['fisher_z'], namespace['double_center'], index, source


def build_figures():
    frozen = frozen_check()
    audit, runs = audited_runs()
    fisher_z, double_center, cell, source = reference_functions()
    arrays = {v: {c: {b: [] for b in BANDS} for c in ('TCP', 'PCD')} for v in VERSIONS}
    names = order = labels = None
    inputs = []
    for cohort in ('TCP', 'PCD'):
        for sid in audit['cohorts'][cohort]:
            run = Path(runs[sid]['run'])
            folder = run / 'outputs' / sid / '04_static_fc/pairwise_100parcels'
            for band in BANDS:
                per_block = {v: [] for v in VERSIONS}
                for hc in BLOCKS:
                    files = list(folder.glob(f'{sid}_{hc}_*_{band}_fc.npz'))
                    assert len(files) == 1, (sid, hc, band)
                    path = files[0]
                    with np.load(path) as data:
                        current = data['parcel_names'].astype(str)
                        if names is None:
                            names = current.copy()
                            assert len(names) == len(set(names)) == 100
                            hemi = [n.split('_')[1] for n in names]
                            network = [n.split('_')[2] for n in names]
                            order = np.array(sorted(range(100), key=lambda i:
                                (('LH', 'RH').index(hemi[i]), NETWORKS.index(network[i]), i)))
                            labels = [hemi[i] + ' ' + network[i] for i in order]
                            assert hemi.count('LH') == hemi.count('RH') == 50
                        np.testing.assert_array_equal(names, current)
                        for version, key in VERSIONS.items():
                            m = data[key]
                            off = m[~np.eye(100, dtype=bool)]
                            assert m.shape == (100, 100) and np.isfinite(off).all()
                            assert np.max(abs(off)) <= 1.000001
                            assert np.allclose(m, m.T, atol=1e-7, equal_nan=True)
                            per_block[version].append(fisher_z(m[np.ix_(order, order)]))
                    inputs.append(dict(cohort=cohort, subject=sid, block=hc, band=band,
                                       file=str(path), sha256=sha(path)))
                for version in VERSIONS:
                    arrays[version][cohort][band].append(double_center(np.mean(per_block[version], axis=0)))
    assert len(inputs) == 408
    DISPLAY.mkdir(parents=True, exist_ok=True)
    starts = [i for i in range(100) if i == 0 or labels[i] != labels[i-1]]
    ticks = (np.array(starts) + np.array(starts[1:] + [100]) - 1) / 2
    iu = np.triu_indices(100, 1)
    checks = {}
    limits = {}
    for version in VERSIONS:
        groups = {(c, b): np.mean(arrays[version][c][b], axis=0)
                  for c in ('TCP', 'PCD') for b in BANDS}
        limit = float(np.nanpercentile(np.abs(np.concatenate([m[iu] for m in groups.values()])), 99))
        assert np.isfinite(limit) and limit > 0
        limits[version] = limit
        fig, axes = plt.subplots(2, 2, figsize=(14.5, 14.5))
        for row, cohort in enumerate(('TCP', 'PCD')):
            for col, band in enumerate(BANDS):
                ax = axes[row, col]
                matrix = groups[cohort, band]
                assert np.isfinite(matrix[iu]).all() and np.allclose(matrix, matrix.T, equal_nan=True)
                # PCD aggregation must be numerically unchanged from the prior reviewed display.
                if cohort == 'PCD':
                    old = V2 / f'output/PCD_output/group_fc_display/PCD_{band}_{version}_group_fc.npz'
                    with np.load(old) as previous:
                        np.testing.assert_allclose(matrix, previous['centered_fisher_z'], atol=1e-14,
                                                   rtol=1e-12, equal_nan=True)
                        np.testing.assert_array_equal(previous['participant_ids'], audit['cohorts']['PCD'])
                im = ax.imshow(matrix, cmap='RdBu_r', vmin=-limit, vmax=limit, interpolation='nearest')
                ax.xaxis.tick_top()
                ax.set_xticks(ticks, [labels[i] for i in starts], rotation=90, fontsize=7)
                ax.set_yticks(ticks, [labels[i] for i in starts], fontsize=7)
                ax.tick_params(length=0)
                for start in starts[1:]:
                    width = .9 if start == 50 else .25
                    ax.axhline(start-.5, color='black', lw=width, alpha=.6)
                    ax.axvline(start-.5, color='black', lw=width, alpha=.6)
                ax.set_xlabel(f'{cohort} {band} | n={len(audit["cohorts"][cohort])}', fontsize=13, labelpad=10)
                stem = f'{cohort}_{band}_{version}_group_fc'
                np.savez_compressed(DISPLAY / (stem+'.npz'), centered_fisher_z=matrix,
                    participant_centered_fisher_z=np.asarray(arrays[version][cohort][band]),
                    participant_ids=np.array(audit['cohorts'][cohort]), parcel_names=names[order],
                    blocks=np.array(BLOCKS), color_limit=limit)
                # Labeled CSV accompanies NPZ for readers who do not use Python.
                with (DISPLAY / (stem+'.csv')).open('w', newline='', encoding='utf-8') as handle:
                    writer = csv.writer(handle)
                    writer.writerow(['parcel'] + list(names[order]))
                    for name, values in zip(names[order], matrix):
                        writer.writerow([name] + ['' if np.isnan(v) else float(v) for v in values])
                checks[stem] = dict(minimum=float(matrix[iu].min()), maximum=float(matrix[iu].max()),
                    saturated_edges=int((abs(matrix[iu]) > limit).sum()), total_edges=len(iu[0]))
        fig.subplots_adjust(left=.11, right=.87, bottom=.08, top=.86, wspace=.34, hspace=.44)
        cax = fig.add_axes([.915, .24, .018, .48])
        fig.colorbar(im, cax=cax, extend='both', label='Centered Fisher z (relative connectivity)')
        title = 'Pairwise leakage-corrected FC' if version == 'pairwise' else 'Uncorrected envelope FC'
        fig.suptitle(f'{title} | reviewed TCP and PCD', fontsize=17, y=.985)
        fig.text(.5, .956, 'Schaefer-100, hemisphere/network order | HC1-HC4 equally averaged per participant', ha='center', fontsize=10)
        fig.text(.5, .938, 'Reference double-centering; equal participant weights; one shared scale across all four panels', ha='center', fontsize=10)
        fig.text(.5, .037, 'Descriptive visualization / QC, not a group-difference significance test or perturbation contrast.', ha='center', fontsize=9)
        fig.text(.5, .021, 'Color limits: 99th percentile of absolute upper-triangle group values. Extremes saturate; numeric matrices are unchanged.', ha='center', fontsize=9)
        stem = 'FC_group_matrices_leakage_corrected' if version == 'pairwise' else 'FC_group_matrices_uncorrected'
        fig.savefig(DISPLAY / (stem+'.png'), dpi=200)
        fig.savefig(DISPLAY / (stem+'.pdf'))
        plt.close(fig)
    provenance = dict(cohorts=audit['cohorts'], counts={'PCD': 33, 'TCP': 18}, input_count=len(inputs),
        sources=inputs, reference=str(REFERENCE), reference_sha256=sha(REFERENCE), reference_cell_index=cell,
        reference_cell_sha256=hashlib.sha256(source.encode()).hexdigest(), script_sha256=sha(Path(__file__)),
        audit_sha256=sha(AUDIT/'audit.json'), color_limits=limits, checks=checks,
        method='Fisher z per HC -> equal four-HC mean per participant -> reference double-centering -> equal participant mean',
        adaptations='EC/EO replaced by HC1-HC4; groups replaced by TCP/PCD rows and alpha/beta columns; shared reference-style 99th-percentile scale across four panels per version',
        existing_pcd_group_values_unchanged=True, frozen_scripts_verified=frozen_check())
    save(DISPLAY/'provenance.json', provenance)
    (DISPLAY/'README.md').write_text('''# Current reviewed TCP + PCD group matrices

TCP 18 participants and PCD 33 participants; every participant has HC1-HC4. Only current audited epoch-union matrices are used. No historical TCP or Clean BP substitution.

Main figure: `FC_group_matrices_leakage_corrected.png` / `.pdf`. Uncorrected comparison: `FC_group_matrices_uncorrected.png` / `.pdf`. TCP is the upper row, PCD the lower row; alpha is the left column and beta the right. Every figure has one shared symmetric scale across all four panels. It is not fixed to -1/+1; values beyond the reference 99th-percentile absolute off-diagonal limit saturate for display only.

Method: the Fisher-z and double-centering functions are loaded directly, without edits, from references/Step0b_Connectome_Sanity_Check_100parcels.ipynb cell 0b.6 (code cell index 15). Transform each HC, average four blocks equally per person, double-center each person, then average people equally within cohort. Parcels are ordered LH then RH, each in the seven-network order. The reference EC/EO average is adapted to HC1-HC4, as in the prior reviewed PCD display. Existing PCD numeric group matrices match the prior display; only the shared plotting range now also includes TCP.

The group NPZ files contain the centered group matrix, participant matrices, participant IDs, parcel labels, blocks and color limit. CSVs contain the same group values with row/column labels; the intentionally masked diagonal is blank. These are centered Fisher-z display matrices, not raw correlations. Pairwise correction and double-centering are separate operations. The latter is a display transformation, not an additional signal correction.

This all-HC overview is descriptive QC. It neither tests a TCP-PCD group difference nor estimates a perturbation effect. Primary individual 14-ROI and secondary 100-parcel matrices are unchanged. The cohorts also differ in composition; figure appearance alone does not establish a causal effect.

`provenance.json` records all 408 source paths and SHA-256 values, the reference, script, audit, panel checks and color limits. Individual EEG processing and all 58 frozen scripts remain unchanged.

Supplementary [TCP old/new comparison](comparison_old_new/README.md) and [upstream diagnostic audit](comparison_old_new/change_diagnostics/upstream_102_105.md) are included in the updated results delivery.
''', encoding='utf-8')
    print(json.dumps(dict(display=str(DISPLAY), inputs=len(inputs), limits=limits, checks=checks), indent=2), flush=True)


def package(date):
    assert len(date) == 8 and date.isdigit()
    frozen_check()
    audit, runs = audited_runs()
    provenance = read(DISPLAY/'provenance.json')
    assert provenance['cohorts'] == audit['cohorts'] and provenance['script_sha256'] == sha(Path(__file__))
    for record in provenance['sources']:
        assert sha(Path(record['file'])) == record['sha256']
    dest = ROOT/'deliverables'/f'PCD_TCP_reviewed_results_{date}'
    archive = dest.with_suffix('.zip')
    assert not dest.exists() and not archive.exists(), 'One delivery per date; inspect an existing delivery before replacing.'
    dest.mkdir(parents=True)
    manifest = []

    def copy(src, relative):
        target = dest/relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, target)
        digest = sha(src)
        assert sha(target) == digest
        manifest.append(dict(file=target.relative_to(dest).as_posix(), source=str(src), bytes=target.stat().st_size, sha256=digest))

    count = 0
    qc = []
    for cohort in ('PCD', 'TCP'):
        for sid in audit['cohorts'][cohort]:
            run = Path(runs[sid]['run'])
            participant = run/'outputs'/sid
            for sub in (participant/'04_static_fc', run/'quality_review'):
                for src in sorted(sub.rglob('*')):
                    if src.is_file():
                        copy(src, Path('participants')/sid/sub.name/src.relative_to(sub))
                        if sub.name == '04_static_fc' and src.suffix == '.npz':
                            count += 1
            for src in run.iterdir():
                if src.is_file() and src.suffix in ('.json', '.md'):
                    copy(src, Path('participants')/sid/'run_metadata'/src.name)
            for src in (participant/'02_source_model').glob('*.json'):
                copy(src, Path('participants')/sid/'source_model_audit'/src.name)
            with (run/'quality_review/split_stability.csv').open() as handle:
                qc.extend(dict(cohort=cohort, participant=sid, **r) for r in csv.DictReader(handle))
    assert count == 1224 and len(qc) == 1224
    for src in DISPLAY.rglob('*'):
        if src.is_file():
            copy(src, Path('group_fc_display')/src.relative_to(DISPLAY))
    historical = V2/'output/PCD_output/group_fc_display/comparison_old_new'
    for src in historical.rglob('*'):
        if src.is_file():
            copy(src, Path('historical_comparisons/PCD_old_new')/src.relative_to(historical))
    for cohort in ('PCD', 'TCP'):
        for name in ('README.md', 'raw_review_fc_diagnostics.md'):
            copy(V2/f'output/{cohort}_output'/name, Path('documentation')/f'{cohort}_{name}')
    copy(V2/'output/PCD_output/participant_policy.json', Path('documentation/PCD_participant_policy.json'))
    for folder in (AUDIT, V2/'maintenance/final_cohort_audit_20261208'):
        for src in folder.iterdir():
            if src.is_file():
                copy(src, Path('documentation/audits')/folder.name/src.name)
    copy(REFERENCE, Path('method_reference')/REFERENCE.name)
    copy(Path(__file__), Path('method_reference')/Path(__file__).name)
    for name in ('compare_tcp_group_versions.py', 'diagnose_tcp_group_changes.py', 'audit_tcp102_105_versions.py'):
        copy(Path(__file__).parent/name, Path('method_reference')/name)
    # Consolidated QC is copied from existing saved results, not recomputed.
    with (dest/'qc_summary.csv').open('w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(qc[0]))
        writer.writeheader()
        writer.writerows(qc)
    (dest/'README.md').write_text(f'''# Reviewed PCD + TCP results delivery - {date}

## Start here

This package contains the current reviewed results for **PCD 33 people** and **TCP 18 people**: 51 participants, 204 HC blocks, and **1,224 individual FC matrix NPZ files** (792 PCD + 432 TCP; 612 per route). Each participant has HC1-HC4, broadband/alpha/beta, and both 14-ROI and 100-parcel routes. Historical comparison matrices are separate and are not counted in 1,224.

1. Open [the main group figure](group_fc_display/FC_group_matrices_leakage_corrected.png), or its [PDF](group_fc_display/FC_group_matrices_leakage_corrected.pdf). TCP is above PCD; alpha left, beta right. All four panels share one data-driven symmetric color scale.
2. [Uncorrected comparison](group_fc_display/FC_group_matrices_uncorrected.png) and [plot method](group_fc_display/README.md) explain the display. The eight group NPZ/CSV pairs preserve numeric group matrices, with participant matrices and labels also in NPZ.
3. `participants/PCDxxx` and `participants/TCPxxx` contain individual FC matrices, exported tables/figures, QC and provenance. See [consolidated QC](qc_summary.csv) for every participant/block/band/route.
4. `documentation/audits/final_cohort_audit_20261208_completed/README.md` records the full-cohort completeness check. `documentation` also contains cohort history and rank/stability registers.
5. `historical_comparisons/PCD_old_new` preserves the existing PCD old/new comparison, including its archived small source matrices. It is not part of the new TCP/PCD primary analysis. [TCP old/new comparison](group_fc_display/comparison_old_new/README.md) and [TCP102/TCP105 upstream audit](group_fc_display/comparison_old_new/change_diagnostics/upstream_102_105.md) are included as supplementary descriptive diagnostics. These do not replace current results or authorize participant exclusions.

## Method and interpretation

Primary individual route: symmetric 14-ROI FC. Secondary route: Schaefer-100 pairwise leakage-corrected FC; group plots use this 100-parcel route. The reference Step0b cell 0b.6 functions are used unchanged: Fisher-z each HC, equal HC1-HC4 average per participant, double-center per participant, equal participant average. The reference EC/EO conditions are replaced by HC1-HC4 as previously agreed. Numeric group matrices contain centered Fisher-z values, not raw r. Color limits use the reference 99th percentile across all four panels and are not fixed to -1/+1. Double-centering is a display step, separate from leakage correction. These figures are descriptive QC, not statistical significance maps, perturbation contrasts or evidence of causation.

Processing methods and numerical parameters are unchanged. TCP409/411/413 FC and QC gaps are closed. TCP411 uses the existing shared-channel/common-inverse policy (AF7 excluded downstream across blocks); its HC4 ICA and reviewed BP are unchanged. The group display is regenerated from all current 51 participants, not historical TCP matrices. Existing 58 frozen production scripts pass hash verification.

PCD exclusions: PCD103/104/107/202/210 per confirmed study notes, PCD211 because only HC1 is available, and PCD108 unavailable locally. Approved two-run combinations: PCD101 HC4, PCD102 HC1 and PCD208 HC4. Acquisitions were processed separately, boundaries preserved and gaps omitted from observations. Each person counts once. PCD101 run01's incomplete TTL code limits timing verification; its approved combination is complete. PCD109 HC4 uses run02 only. Exact included IDs are listed in file_manifest.json and group_fc_display/provenance.json.

Rank and temporal stability are different checks. TCP409 and TCP411 have limited split-half agreement despite full 14-ROI time-series rank; QC does not automatically exclude them. Earlier audit notes about PCD101 note-only CSV differences and the final `resolved` review tables remain documented; no matrices were changed on that basis.

## Contents and portability

This is a **results-sharing package, not a complete processing backup**. Raw EEG, filtered/BP/source time series, ICA models/review workbooks and large anatomical/source-model files remain in the workspace and are not included. Do not delete production data based on this ZIP. Scripts are shared through Git; a copy of this display/package adapter and the reference notebook is included for method traceability, but the package alone cannot rerun EEG preprocessing.

Copied run metadata retains original absolute paths and historical links for provenance; those may not resolve on another computer. Main package links above are relative. `file_manifest.json` lists included files, sizes, source paths and SHA-256. ZIP content is CRC-tested and every file's decompressed SHA-256 checked against the manifest; the ZIP SHA-256 is stored alongside it. No Drive upload is performed.
''', encoding='utf-8')
    # Include generated README/QC in the manifest; the manifest cannot hash itself.
    for name in ('README.md', 'qc_summary.csv'):
        p = dest/name
        manifest.append(dict(file=name, source='generated by display/package adapter', bytes=p.stat().st_size, sha256=sha(p)))
    save(dest/'file_manifest.json', dict(cohorts=audit['cohorts'], individual_matrix_count=count,
        counts={'PCD': 792, 'TCP': 432}, files=manifest))
    with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=1, allowZip64=True) as z:
        for p in sorted(dest.rglob('*')):
            if p.is_file():
                z.write(p, arcname=(Path(dest.name)/p.relative_to(dest)).as_posix())
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert len(z.namelist()) == len(manifest)+1
        for row in manifest:
            with z.open(dest.name+'/'+row['file']) as handle:
                assert hashlib.file_digest(handle, 'sha256').hexdigest() == row['sha256'], row['file']
        assert json.loads(z.read(dest.name+'/file_manifest.json')) == read(dest/'file_manifest.json')
    digest = sha(archive)
    archive.with_suffix('.zip.sha256').write_text(digest+'  '+archive.name+'\n', encoding='utf-8')
    frozen_check()
    print(json.dumps(dict(folder=str(dest), zip=str(archive), zip_bytes=archive.stat().st_size,
        files=len(manifest)+1, matrix_count=count, sha256=digest, crc_and_manifest_check='passed'), indent=2), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--figures-only', action='store_true')
    mode.add_argument('--package-only', action='store_true')
    parser.add_argument('--date', default='20261208')
    args = parser.parse_args()
    build_figures() if args.figures_only else package(args.date)
