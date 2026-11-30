# -*- coding: utf-8 -*-
"""Postprocessing only. S11 sum times final solver INP reference ply thickness."""
from __future__ import print_function
import csv
import io
import json
import math
import os
import shutil
import sys
import traceback

sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.abspath(__file__))
CUMULATIVE = os.path.dirname(ROOT)
sys.path.insert(0, os.path.join(CUMULATIVE, 'PEDI1_AZ_OUTER_S11_ONLY'))
sys.path.insert(0, CUMULATIVE)
# Reuse validated, ordinary source files; never invoke the solver or alter sources.
import CREATE_S11_OUTER as common
import V58_WHOLE_HISTORY as history
from abaqusConstants import INTEGRATION_POINT, SCALAR
from odbAccess import openOdb

check, sha, median = common.check, common.sha, common.median
CASES = ('WT17-12', 'MT17-12', 'WT17-3', 'MT17-3')
FIELDS = ('N11_ACC_APPROX', 'N11_CW_ACC_APPROX', 'N11_CUT_ACC_APPROX')
DESCRIPTIONS = (
    'Approx accumulated meridional membrane force per width [N/m]; final-INP reference thickness',
    'Cellwall [N/m]; accumulated S11 at layer1 SNEG times final-INP reference thickness',
    'Cuticle [N/m]; accumulated S11 at layer2 SPOS times final-INP reference thickness')


def read_json(path):
    with open(path) as handle:
        return json.load(handle)


def same_path(a, b):
    return os.path.normcase(os.path.realpath(a)) == os.path.normcase(os.path.realpath(b))


def close(a, b):
    return abs(a-b) <= 2.e-6 * max(1.0, abs(b))


def shell_sections(path):
    """Accept only explicit constant *Shell Section rows in PART-2."""
    sections, active, in_part = [], None, False
    with open(path) as handle:
        for line in handle:
            line = line.strip()
            if not line or line.startswith('**'):
                continue
            if line.startswith('*'):
                active = None
                tokens = [x.strip() for x in line.lower().split(',')]
                params = dict(x.split('=', 1) for x in tokens[1:] if '=' in x)
                params = dict((k.strip(), v.strip()) for k, v in params.items())
                if tokens[0] == '*part':
                    in_part = params.get('name') == 'part-2'
                elif tokens[0] == '*end part':
                    in_part = False
                elif in_part and tokens[0] == '*shell section':
                    check('nodal thickness' not in tokens and 'thickness' not in params,
                          'Variable thickness needs explicit handling')
                    active = dict(elset=params['elset'].upper(), layers=[],
                                  material=params.get('material'), composite='composite' in tokens)
                    sections.append(active)
                continue
            if active is not None:
                values = [x.strip() for x in line.split(',')]
                thickness = float(values[0])
                check(thickness > 0 and not math.isinf(thickness) and not math.isnan(thickness),
                      'Invalid thickness')
                material = values[2] if active['composite'] else active['material']
                active['layers'].append(dict(thickness_um=thickness, material=material))
    check(sections, 'No PART-2 shell sections')
    return sections


def thicknesses(path, inst, selected):
    result = {}
    for section in shell_sections(path):
        check(section['elset'] in inst.elementSets, 'Section set absent in ODB')
        elements = set(e.label for e in inst.elementSets[section['elset']].elements) & selected
        if not elements:
            continue
        layers = section['layers']
        check(section['composite'] and len(layers) == 2, 'ROI must have two plies')
        check('cell_wall' in layers[0]['material'].lower() and
              'cuticle' in layers[1]['material'].lower(), 'CW/CUT layer order changed')
        for element in elements:
            check(element not in result, 'Overlapping section assignments')
            result[element] = dict(elset=section['elset'], layers=layers)
    check(set(result) == selected, 'Missing ROI reference thickness')
    return result


def original_hashes(odb):
    return dict((key, value) for key, value in common.original_field_hashes(odb).items()
                if key.rsplit('/', 1)[-1] not in FIELDS)


def calculate(case, frame, inst, selected, thickness):
    locations = history.section_locations(inst)
    tensor = frame.fieldOutputs['S_ACC_APPROX']
    check(tuple(tensor.componentLabels) == tuple('S_ACC_APPROX'+s for s in ('11','22','33','12')),
          'Cumulative tensor layout changed')
    values = {}
    for value in tensor.values:
        if value.instance.name != inst.name or value.elementLabel not in selected:
            continue
        check(value.position == INTEGRATION_POINT and value.integrationPoint == 1, 'Expected SAX1 IP1')
        layer, fraction = locations[value.elementLabel][value.sectionPoint.number]
        check((layer, fraction) in ((1, 0.0), (2, 1.0)), 'Unexpected saved layer location')
        key = (value.elementLabel, layer)
        check(key not in values, 'Duplicate saved layer stress')
        values[key] = float(value.data[0])
    check(len(values) == 2*len(selected), 'Two saved layer stresses per element required')
    with open(os.path.join(CUMULATIVE, 'OUTPUT', case, 'APPROX_RESET_TENSOR_SUM.csv'), 'rb') as handle:
        csv_values = dict(((int(r['element']), int(r['layer'])), float(r['S11_APPROX']))
                          for r in csv.DictReader(handle) if int(r['element']) in selected)
    check(set(csv_values) == set(values), 'Independent CSV coverage mismatch')
    check(all(close(values[k], csv_values[k]) for k in values), 'S11 differs from accepted sum CSV')
    result = {}
    for e in sorted(selected):
        layers = thickness[e]['layers']
        cw = values[(e, 1)] * layers[0]['thickness_um']
        cut = values[(e, 2)] * layers[1]['thickness_um']
        result[e] = (cw+cut, cw, cut)
        independent = sum(csv_values[(e, k+1)]*layers[k]['thickness_um'] for k in (0, 1))
        check(close(cw+cut, independent), 'Independent weighted sum mismatch')
    return result, values


def summarize(data, regions):
    def stats(elements):
        return dict((field, dict(median_N_per_m=median([data[e][i] for e in elements]),
                    min_N_per_m=min(data[e][i] for e in elements),
                    max_N_per_m=max(data[e][i] for e in elements),
                    compression_count=sum(data[e][i] < 0 for e in elements))) for i, field in enumerate(FIELDS))
    az = dict(('AZ_%02d' % n, stats([e for e in data if regions[e] == 'AZ_%02d' % n]))
              for n in range(1, 16))
    return dict(AZ_by_region=az, AZ_median_of_region_medians_N_per_m=dict(
                (f, median([r[f]['median_N_per_m'] for r in az.values()])) for f in FIELDS),
                PEDI1=stats([e for e in data if regions[e] == 'PEDI1']))


def build(case, entry):
    source = entry['output_odb']
    check(same_path(os.path.dirname(source), os.path.join(CUMULATIVE, 'OUTPUT', case)), 'Wrong package/case')
    check(sha(source) == entry['output_odb_sha256'], 'Cumulative source changed')
    check(sha(entry['source_final_odb']) == entry['source_odb_sha256'], 'Solver source changed')
    status = read_json(entry['source_final_status'])
    initial_complete = status.get('status') == 'SUCCESS_IN_31B_NO_REMESH_REQUIRED'
    inp = (os.path.splitext(entry['source_final_odb'])[0]+'.inp'
           if initial_complete else status['final_input'])
    check((initial_complete or status['status'] == 'success') and
          same_path(status['final_odb'], entry['source_final_odb']),
          'Final status/ODB lineage mismatch')
    check(same_path(os.path.splitext(inp)[0], os.path.splitext(status['final_odb'])[0]), 'Input/ODB stem mismatch')
    inp_hash = sha(inp)
    target_dir = os.path.join(ROOT, case)
    target = os.path.join(target_dir, case+'_FINAL_CUMULATIVE_MEMBRANE_NPM.odb')
    check(not os.path.exists(target), 'Refusing to overwrite: '+target)
    if not os.path.isdir(target_dir):
        os.makedirs(target_dir)
    shutil.copy2(source, target)
    odb = openOdb(path=target, readOnly=False)
    try:
        baseline = original_hashes(odb)
        inst = odb.rootAssembly.instances['PART-2-1']
        geometry = common.mesh_signature(inst)
        nodes, elements = history.input_mesh(inp)
        error = history.mesh_error(nodes, elements,
                    dict((n.label, tuple(n.coordinates[:2])) for n in inst.nodes),
                    dict((e.label, tuple(e.connectivity)) for e in inst.elements))
        check(error is not None and error <= history.TOL, 'Input/ODB reference mesh mismatch')
        selected, outer, selection = common.select_outer(odb)
        inst.ElementSetFromElementLabels(name='PEDI1_AZ_OUTER_VIEW', elementLabels=tuple(sorted(selected)))
        regions = dict((e, 'PEDI1') for e in selection['pedi1_elements'])
        for n in range(1, 16):
            regions.update((e.label, 'AZ_%02d' % n) for e in inst.elementSets['V81_AZ_SET_%02d' % n].elements)
        thickness = thicknesses(inp, inst, selected)
        step = list(odb.steps.values())[-1]
        frame = step.frames[-1]
        check('STH' not in frame.fieldOutputs, 'STH now available: prefer actual current thickness')
        expected, stresses = calculate(case, frame, inst, selected, thickness)
        for i, name in enumerate(FIELDS):
            field = frame.FieldOutput(name=name, description=DESCRIPTIONS[i], type=SCALAR)
            field.addData(position=INTEGRATION_POINT, instance=inst, labels=tuple(sorted(selected)),
                          data=tuple((expected[e][i],) for e in sorted(selected)))
        step.setDefaultField(frame.fieldOutputs[FIELDS[0]])
        odb.save()
    finally:
        odb.close()
    odb = openOdb(path=target, readOnly=True)
    try:
        inst = odb.rootAssembly.instances['PART-2-1']
        frame = list(odb.steps.values())[-1].frames[-1]
        check(common.mesh_signature(inst) == geometry, 'Geometry changed')
        check(original_hashes(odb) == baseline, 'Original numeric fields changed')
        actual = {}
        for i, name in enumerate(FIELDS):
            field = frame.fieldOutputs[name]
            check(str(field.type) == 'SCALAR' and not field.validInvariants, 'Not a scalar resultant')
            values = dict((v.elementLabel, float(v.data)) for v in field.values)
            check(len(values) == len(field.values) == len(selected) and set(values) == selected,
                  'Require one resultant per selected element, no outside data')
            check(all(v.instance.name == inst.name and v.integrationPoint == 1 and
                      v.position == INTEGRATION_POINT for v in field.values), 'Wrong field location')
            check(all(close(values[e], expected[e][i]) for e in selected), 'Reopened value mismatch')
            actual[name] = values
        check(all(close(actual[FIELDS[0]][e], actual[FIELDS[1]][e]+actual[FIELDS[2]][e])
                  for e in selected), 'CW+CUT != total')
        data = dict((e, tuple(actual[f][e] for f in FIELDS)) for e in selected)
        summary = summarize(data, regions)
    finally:
        odb.close()
    check(sha(source) == entry['output_odb_sha256'] and sha(entry['source_final_odb']) == entry['source_odb_sha256']
          and sha(inp) == inp_hash, 'Original input/ODB modified')
    with open(os.path.join(target_dir, 'ELEMENT_MEMBRANE_NPM.csv'), 'wb') as handle:
        writer = csv.writer(handle)
        writer.writerow(('element','region','section_elset','CW_thickness_ref_um','CUT_thickness_ref_um',
                         'CW_S11_acc_MPa','CUT_S11_acc_MPa')+FIELDS)
        for e in sorted(selected):
            writer.writerow((e, regions[e], thickness[e]['elset'], thickness[e]['layers'][0]['thickness_um'],
                             thickness[e]['layers'][1]['thickness_um'], stresses[(e,1)], stresses[(e,2)])+data[e])
    ancestry = read_json(os.path.join(CUMULATIVE, 'OUTPUT', case, 'WHOLE_HISTORY_AUDIT.json'))['approximate_sum']
    check(ancestry['segment_count'] >= 1 and
          ancestry['segment_count'] == len(ancestry['selected_endpoints']),
          'Accepted stress ancestry is empty or inconsistent')
    return dict(case=case, status='PASS', output=target, output_sha256=sha(target),
                source=source, source_sha256=entry['output_odb_sha256'],
                solver_odb=entry['source_final_odb'], solver_sha256=entry['source_odb_sha256'],
                final_input=inp, final_input_sha256=inp_hash, input_odb_mesh_error=error,
                thickness_basis='FINAL_SOLVER_INP_REFERENCE_THICKNESS_NOT_END_FRAME_STH',
                thickness_by_element=thickness, selection=selection, fields=FIELDS, unit='N/m',
                original_fields_unchanged=True, source_files_unchanged=True, geometry_unchanged=True,
                element_count=len(selected), segment_count=ancestry['segment_count'],
                accepted_endpoints=ancestry['selected_endpoints'], summary=summary)


def write_report(results):
    by_case = dict((r['case'], r) for r in results)
    lines = [u'# 누적 선분방향 막력 비교 (근사)', u'',
             u'단위 µN/µm (= N/m, 수치 동일). 누적 S11 × 최종 실제 해석 INP의 층별 기준 두께. 셀월과 큐티클을 합산했다.',
             u'두께는 마지막 재매시 기준값이며 최종 증분의 실제 변형 두께 STH가 아니다.',
             u'응력은 층별 저장 표면값이다. 정확한 단면 적분력 SF1 또는 최종 평형 전달력이 아니다.',
             u'양수는 인장, 음수는 압축. 절댓값 또는 양수 필터를 사용하지 않았다.', u'',
             u'| 케이스 | AZ 셀월 | AZ 큐티클 | AZ 합계 | PEDI1 셀월 | PEDI1 큐티클 | PEDI1 합계 |',
             u'|---|---:|---:|---:|---:|---:|---:|']
    for case in CASES:
        s = by_case[case]['summary']
        a, p = s['AZ_median_of_region_medians_N_per_m'], s['PEDI1']
        lines.append(u'| %s | %.6f | %.6f | %.6f | %.6f | %.6f | %.6f |' %
                     (case, a[FIELDS[1]], a[FIELDS[2]], a[FIELDS[0]], p[FIELDS[1]]['median_N_per_m'],
                      p[FIELDS[2]]['median_N_per_m'], p[FIELDS[0]]['median_N_per_m']))
    lines.extend([u'', u'AZ는 영역별 요소 중앙값을 구한 뒤 15개 영역 중앙값, PEDI1은 요소 중앙값이다.',
                  u'합계는 요소마다 셀월+큐티클을 먼저 더한 뒤 중앙값을 계산했다.',
                  u'원본 해석 및 전체 누적 ODB는 변경하지 않았다. 마지막 프레임에만 새 필드를 추가했다.', u''])
    with io.open(os.path.join(ROOT, 'COMPARISON_NPM_KO.md'), 'w', encoding='utf-8') as handle:
        handle.write(u'\n'.join(lines))


def main():
    manifest = read_json(os.path.join(CUMULATIVE, 'OUTPUT', 'POSTPROCESS_MANIFEST.json'))
    check(manifest['case_count'] == len(CASES) and manifest['failure_count'] == 0, 'Both verified sources required')
    entries = dict((r['case'],r) for r in manifest['results'])
    check(set(entries) == set(CASES), 'Case mismatch')
    audit = os.path.join(ROOT, 'MEMBRANE_NPM_AUDIT.json')
    if os.path.exists(audit):
        previous = read_json(audit)
        check(previous['status'] == 'PASS' and len(previous['results']) == len(CASES) and not previous['failures'],
              'Previous run failed: inspect before retrying; no overwrite')
        check(set(r['case'] for r in previous['results']) == set(entries), 'Audit case mismatch')
        for r in previous['results']:
            entry = entries[r['case']]
            check(same_path(r['source'], entry['output_odb']) and
                  r['source_sha256'] == entry['output_odb_sha256'] and
                  same_path(r['solver_odb'], entry['source_final_odb']) and
                  r['solver_sha256'] == entry['source_odb_sha256'], 'Current manifest linkage changed')
            check(sha(r['output']) == r['output_sha256'] and sha(r['source']) == r['source_sha256'] and
                  sha(r['solver_odb']) == r['solver_sha256'] and sha(r['final_input']) == r['final_input_sha256'],
                  'Existing source/output changed')
        write_report(previous['results'])
        print('PASS: existing two-case membrane ODBs verified; nothing overwritten.')
        return
    results, failures = [], []
    for case in CASES:
        try:
            results.append(build(case, entries[case]))
            print('PASS '+case)
        except Exception as exc:
            failures.append(dict(case=case, error=str(exc)))
            traceback.print_exc()
    with open(audit, 'w') as handle:
        json.dump(dict(status='FAIL' if failures else 'PASS', results=results, failures=failures),
                  handle, indent=2, sort_keys=True)
    if failures:
        raise SystemExit(1)
    write_report(results)


if __name__ == '__main__':
    main()
