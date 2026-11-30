# -*- coding: utf-8 -*-
from __future__ import print_function

import csv
import hashlib
import io
import json
import os
import shutil
import traceback

from abaqusConstants import INTEGRATION_POINT, SCALAR
from odbAccess import openOdb

ROOT = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(os.path.dirname(ROOT), 'OUTPUT')
CASES = ('MT17-12', 'MT17-3', 'WT17-3', 'WT17-12')
FIELDS = (('S11_OUTER_ACC', 'S_ACC_APPROX'),)
NEW_FIELDS = ('S11_OUTER_ACC',)


def check(ok, message):
    if not ok:
        raise RuntimeError(message)


def sha(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def rows(field):
    result = {}
    for value in field.values:
        data = (float(value.data) if str(field.type) == 'SCALAR'
                else tuple(float(x) for x in value.data))
        key = (value.instance.name, value.elementLabel,
               value.integrationPoint, value.sectionPoint.number)
        check(key not in result, 'Duplicate field position')
        result[key] = data
    return result


def original_field_hashes(odb):
    # Same numeric regression as the existing PEDI1 builders; exclude only new fields.
    hashes = {}
    for step_name, step in odb.steps.items():
        for index, frame in enumerate(step.frames):
            for name, field in frame.fieldOutputs.items():
                if name in NEW_FIELDS:
                    continue
                values = []
                for value in field.values:
                    position = str(value.position)
                    data = (float(value.data) if str(field.type) == 'SCALAR'
                            else tuple(float(x) for x in value.data))
                    csys = value.localCoordSystem
                    csys = None if csys is None else tuple(tuple(float(x) for x in r) for r in csys)
                    values.append(repr((value.instance.name if value.instance else None, position,
                                        value.elementLabel if position != 'NODAL' else None,
                                        value.nodeLabel if position in ('NODAL', 'ELEMENT_NODAL') else None,
                                        value.integrationPoint if position == 'INTEGRATION_POINT' else None,
                                        value.sectionPoint.number if value.sectionPoint else None, data, csys)))
                digest = hashlib.sha256()
                for row in sorted(values):
                    digest.update(row.encode('utf-8'))
                hashes['%s/%s/%s' % (step_name, index, name)] = digest.hexdigest()
    return hashes


def labels(region):
    check(tuple(region.instanceNames) == ('PART-2-1',), 'Unexpected region instance')
    return set(e.label for e in region.elements[0])


def mesh_signature(inst):
    return (tuple((n.label, tuple(n.coordinates)) for n in inst.nodes),
            tuple((e.label, e.type, tuple(e.connectivity)) for e in inst.elements))


def select_outer(odb):
    assembly = odb.rootAssembly
    inst = assembly.instances['PART-2-1']
    pedi = labels(assembly.surfaces['PEDI_P_SURFACE_01'])
    check(pedi == labels(assembly.elementSets['PEDI_L_SUR_01']), 'PEDI1 surface/set mismatch')
    outer, counts = set(), {}
    for number in range(1, 16):
        suffix = '%02d' % number
        local = labels(assembly.surfaces['AZ_P_SURFACE_' + suffix])
        check(local == labels(assembly.elementSets['AZ_L_SUR_' + suffix]),
              'AZ surface/length-set mismatch: ' + suffix)
        check(local == set(e.label for e in inst.elementSets['V81_AZ_SET_' + suffix].elements),
              'AZ surface/local-section mismatch: ' + suffix)
        check(local and not outer.intersection(local), 'Empty/overlapping AZ region: ' + suffix)
        counts[suffix] = len(local)
        outer.update(local)
    check(pedi and not outer.intersection(pedi), 'PEDI/AZ element overlap')
    inner = set(e.label for e in inst.elementSets['SET-74'].elements)
    check(inner and not outer.intersection(inner), 'AZ inner wall included')
    # Verify the outer chain, not a deformed-coordinate maximum-X guess.
    neighbors = {}
    for element in inst.elements:
        if element.label not in outer:
            continue
        check(element.type == 'SAX1' and len(element.connectivity) == 2, 'Expected SAX1 outer wall')
        a, b = element.connectivity
        neighbors.setdefault(a, set()).add(b)
        neighbors.setdefault(b, set()).add(a)
    ends = sorted(n for n, adjacent in neighbors.items() if len(adjacent) == 1)
    check(len(ends) == 2 and all(len(a) in (1, 2) for a in neighbors.values()),
          'AZ outer wall is not one open chain')
    visited, pending = set(), [ends[0]]
    while pending:
        node = pending.pop()
        if node not in visited:
            visited.add(node)
            pending.extend(neighbors[node] - visited)
    check(visited == set(neighbors), 'Disconnected AZ outer wall')
    pedi_nodes = set(n for e in inst.elements if e.label in pedi for n in e.connectivity)
    shared = set(ends).intersection(pedi_nodes)
    check(len(shared) == 1, 'Unexpected AZ/PEDI1 junction')
    return pedi.union(outer), outer, dict(
        pedi1_elements=sorted(pedi), az_outer_elements=sorted(outer),
        az_surface_element_counts=counts, az_chain_end_nodes=ends,
        shared_pedi1_end_node=list(shared)[0])


def paths(case, entry):
    source = str(entry['output_odb'])
    check(os.path.normcase(os.path.realpath(os.path.dirname(source))) ==
          os.path.normcase(os.path.realpath(os.path.join(SOURCE, case))),
          'Cumulative source must belong to this package and case')
    return (source, os.path.join(ROOT, case, case + '_FINAL_CUMULATIVE_PEDI1_AZ_OUTER_S11.odb'))


def s11_component(tensor):
    check(tuple(tensor.componentLabels) ==
          tuple('S_ACC_APPROX' + s for s in ('11', '22', '33', '12')),
          'Unexpected cumulative material-component layout')
    return tensor.getScalarField(componentLabel=tensor.componentLabels[0])


def write_s11(frame, name, subset, instance):
    # Native FieldOutput(field=regional_scalar) can serialize extra unselected rows.
    # Use the same explicit section-point addData pattern as the cumulative writer.
    categories = dict((element.label, element.sectionCategory.name) for element in instance.elements)
    groups = {}
    for value in subset.values:
        check(value.position == INTEGRATION_POINT and value.integrationPoint == 1,
              'Only saved one-point SAX1 integration values are supported')
        key = (categories[value.elementLabel], value.sectionPoint.number)
        group = groups.setdefault(key, dict(point=value.sectionPoint, data=[]))
        group['data'].append((value.elementLabel, float(value.data)))
    field = frame.FieldOutput(name=name, type=SCALAR,
        description='Signed approximate cumulative meridional S11; PEDI1 plus AZ outer wall')
    for group in groups.values():
        ordered = sorted(group['data'])
        field.addData(position=INTEGRATION_POINT, instance=instance,
                      labels=tuple(label for label, value in ordered),
                      sectionPoint=group['point'], data=tuple((value,) for label, value in ordered))


def median(values):
    ordered = sorted(values)
    check(bool(ordered), 'Empty comparison sample')
    middle = len(ordered) // 2
    return (ordered[middle] if len(ordered) % 2 else
            (ordered[middle - 1] + ordered[middle]) / 2.0)


def comparison(case, frame, instance, selection):
    actual = rows(frame.fieldOutputs['S11_OUTER_ACC'])
    selected = set(selection['pedi1_elements'] + selection['az_outer_elements'])
    with open(os.path.join(SOURCE, case, 'APPROX_RESET_TENSOR_SUM.csv'), 'rb') as handle:
        records = [row for row in csv.DictReader(handle) if int(row['element']) in selected]
    expected_keys = set((instance.name, int(row['element']), 1, int(row['section_point']))
                        for row in records)
    check(expected_keys == set(actual), 'CSV/output section-point coverage mismatch')
    for row in records:
        key = (instance.name, int(row['element']), 1, int(row['section_point']))
        number = float(row['S11_APPROX'])
        check(abs(actual[key] - number) <= 2.e-5 * max(1.0, abs(number)),
              'S11 differs from independently verified reset-segment sum')
        row['_s11'] = actual[key]

    def stats(elements, layer, fraction):
        subset = [row for row in records if int(row['element']) in elements and
                  int(row['layer']) == layer and
                  abs(float(row['through_layer_fraction']) - fraction) < 1.e-8]
        check(len(subset) == len(elements) and
              len(set(int(row['element']) for row in subset)) == len(elements),
              'Missing/duplicate element at comparison layer/side')
        values = [row['_s11'] for row in subset]
        return dict(element_count=len(values), S11_median_MPa=median(values),
                    S11_abs_median_MPa=median([abs(value) for value in values]),
                    S11_min_MPa=min(values), S11_max_MPa=max(values),
                    compression_count=sum(value < 0.0 for value in values),
                    Mises_median_MPa=median([float(row['MISES_APPROX']) for row in subset]))

    result = {}
    for name, layer, fraction in (('CELLWALL_SNEG', 1, 0.0), ('CUTICLE_SPOS', 2, 1.0)):
        regions = {}
        for number in range(1, 16):
            suffix = '%02d' % number
            elements = set(element.label for element in
                           instance.elementSets['V81_AZ_SET_' + suffix].elements)
            regions['AZ_' + suffix] = stats(elements, layer, fraction)
        result[name] = dict(
            AZ_region_median_MPa=median([item['S11_median_MPa'] for item in regions.values()]),
            AZ_by_region=regions,
            AZ_all_elements=stats(set(selection['az_outer_elements']), layer, fraction),
            PEDI1=stats(set(selection['pedi1_elements']), layer, fraction))
    with open(os.path.join(SOURCE, case, 'WHOLE_HISTORY_AUDIT.json')) as handle:
        ancestry = json.load(handle)['approximate_sum']
    check(ancestry['segment_count'] >= 1 and
          ancestry['segment_count'] == len(ancestry['selected_endpoints']),
          'Accepted stress ancestry is empty or inconsistent')
    return dict(locations=result, segment_count=ancestry['segment_count'],
                accepted_endpoints=ancestry['selected_endpoints'],
                direct_component_sum_verified=True,
                method='Signed S11 only; median of 15 local AZ medians; PEDI1 element median')


def write_report(results):
    by_case = dict((item['case'], item) for item in results)
    lines = [u'# 최신 4개 케이스: 선분 방향 누적 S11 비교', u'',
             u'단위 MPa. S11 양수는 인장, 음수는 압축이며 절댓값/양수 필터를 적용하지 않았다.',
             u'각 케이스에서 실제 채택된 재메시 구간 끝점의 선분 방향 11 성분을 합산한 근사값이다.',
             u'AZ 대표값은 15개 영역별 요소 중앙값의 중앙값, PEDI1은 해당 영역의 요소 중앙값이다.', u'']
    for location, label in (('CELLWALL_SNEG', u'셀월: Layer 1 / SNEG'),
                            ('CUTICLE_SPOS', u'큐티클: Layer 2 / SPOS')):
        lines.extend([u'## ' + label, u'',
                      u'| 케이스 | AZ 누적 S11 | PEDI1 누적 S11 | PEDI1 압축 요소 수 |',
                      u'|---|---:|---:|---:|'])
        for case in ('WT17-3', 'WT17-12', 'MT17-3', 'MT17-12'):
            item = by_case[case]['comparison']['locations'][location]
            pedi = item['PEDI1']
            lines.append(u'| %s | %.6f | %.6f | %d / %d |' %
                         (case, item['AZ_region_median_MPa'], pedi['S11_median_MPa'],
                          pedi['compression_count'], pedi['element_count']))
        lines.append(u'')
    lines.extend([u'## 셀월 SNEG 상대 비교', u'',
                  u'| 비교 (앞 / 뒤) | AZ 변화 | PEDI1 변화 |', u'|---|---:|---:|'])
    for first, second in (('MT17-3', 'WT17-3'), ('MT17-12', 'WT17-12'),
                          ('WT17-12', 'WT17-3'), ('MT17-12', 'MT17-3')):
        a = by_case[first]['comparison']['locations']['CELLWALL_SNEG']
        b = by_case[second]['comparison']['locations']['CELLWALL_SNEG']
        check(b['AZ_region_median_MPa'] and b['PEDI1']['S11_median_MPa'], 'Zero comparison denominator')
        lines.append(u'| %s / %s | %+.2f%% | %+.2f%% |' %
                     (first, second, 100.0 * (a['AZ_region_median_MPa'] / b['AZ_region_median_MPa'] - 1.0),
                      100.0 * (a['PEDI1']['S11_median_MPa'] / b['PEDI1']['S11_median_MPa'] - 1.0)))
    lines.extend([u'', u'Mises 합산이나 최대주응력이 아니다. 정확한 연속 해석 평형응력 및 전달 합력도 아니다.',
                  u'원본 S/LE/U 및 기존 전체 누적 필드는 보존했다. 회색은 새 표시 필드에 데이터가 없는 영역이다.',
                  u'전체 위치의 최소/최대·절댓값 중앙값·압축 개수·같은 위치 Mises는 S11_OUTER_AUDIT.json에 기록했다.', u''])
    with io.open(os.path.join(ROOT, 'COMPARISON_S11_KO.md'), 'w', encoding='utf-8') as handle:
        handle.write(u'\n'.join(lines))


def build(case, entry):
    source, target = paths(case, entry)
    source_hash = sha(source)
    check(source_hash == entry['output_odb_sha256'], 'Cumulative source hash changed')
    check(sha(entry['source_final_odb']) == entry['source_odb_sha256'], 'Solver source hash changed')
    check(not os.path.exists(target), 'Output exists; refusing to overwrite: ' + target)
    if not os.path.isdir(os.path.dirname(target)):
        os.makedirs(os.path.dirname(target))
    shutil.copy2(source, target)
    # Open ONLY the copy. Never open source/copy together: Abaqus may rewrite database IDs.
    odb = openOdb(path=target, readOnly=False)
    try:
        original_hashes = original_field_hashes(odb)
        inst = odb.rootAssembly.instances['PART-2-1']
        geometry = mesh_signature(inst)
        selected, outer, selection = select_outer(odb)
        region = inst.ElementSetFromElementLabels(name='PEDI1_AZ_OUTER_VIEW',
                                                  elementLabels=tuple(sorted(selected)))
        inst.ElementSetFromElementLabels(name='AZ_OUTER_ONLY_VIEW',
                                          elementLabels=tuple(sorted(outer)))
        step = list(odb.steps.values())[-1]
        frame = step.frames[-1]
        expected = {}
        for name, original in FIELDS:
            subset = frame.fieldOutputs[original].getSubset(region=region)
            subset = s11_component(subset)
            expected[name] = rows(subset)
            check(set(k[1] for k in expected[name]) == selected, 'Missing outer data: ' + name)
            write_s11(frame, name, subset, inst)
        step.setDefaultField(frame.fieldOutputs['S11_OUTER_ACC'])
        odb.save()
    finally:
        odb.close()
    odb = openOdb(path=target, readOnly=True)
    try:
        frame = list(odb.steps.values())[-1].frames[-1]
        check(mesh_signature(odb.rootAssembly.instances['PART-2-1']) == geometry, 'Geometry changed')
        check(original_field_hashes(odb) == original_hashes, 'Original numeric fields changed')
        for name, original in FIELDS:
            field = frame.fieldOutputs[name]
            check(rows(field) == expected[name], 'Field/section-point copy mismatch: ' + name)
            check(set(v.elementLabel for v in field.values) == selected, 'Data outside selected wall')
            check(str(field.type) == 'SCALAR' and not field.validInvariants,
                  'S11 must be scalar without Mises/principal options')
        scalar = rows(frame.fieldOutputs['S11_OUTER_ACC'])
        direct = rows(s11_component(frame.fieldOutputs['S_ACC_APPROX'].getSubset(
            region=odb.rootAssembly.instances['PART-2-1'].elementSets['PEDI1_AZ_OUTER_VIEW'])))
        check(scalar == direct, 'S11 differs from signed accumulated material 11 component')
        comparison_result = comparison(case, frame, odb.rootAssembly.instances['PART-2-1'], selection)
        counts = dict((name, len(frame.fieldOutputs[name].values)) for name in NEW_FIELDS)
    finally:
        odb.close()
    check(sha(source) == source_hash, 'Cumulative source modified')
    check(sha(entry['source_final_odb']) == entry['source_odb_sha256'], 'Solver source modified')
    return dict(case=case, status='PASS', source=source, output=target, selection=selection,
                source_unchanged=True, solver_unchanged=True, original_fields_unchanged=True,
                geometry_unchanged=True, element_count=len(selected), field_value_counts=counts,
                s11_min=min(scalar.values()), s11_max=max(scalar.values()), output_sha256=sha(target),
                default_field='S11_OUTER_ACC', comparison=comparison_result,
                semantics='Sum of signed meridional S11 components; not Mises or positive-only stress',
                other_elements='No new-field data, not zero stress/strain; gray display is a viewport setting')


def main():
    with open(os.path.join(SOURCE, 'POSTPROCESS_MANIFEST.json')) as handle:
        manifest = json.load(handle)
    check(manifest['case_count'] == 4 and manifest['failure_count'] == 0, 'Four verified sources required')
    entries = dict((item['case'], item) for item in manifest['results'])
    check(set(entries) == set(CASES), 'Source case mismatch')
    audit_path = os.path.join(ROOT, 'S11_OUTER_AUDIT.json')
    if os.path.isfile(audit_path):
        with open(audit_path) as handle:
            previous = json.load(handle)
        check(previous.get('status') == 'PASS' and not previous.get('failures'),
              'Previous run failed; inspect audit before rerunning')
        check(set(r['case'] for r in previous['results']) == set(CASES), 'Audit case mismatch')
        for result in previous['results']:
            entry = entries[result['case']]
            source, target = paths(result['case'], entry)
            check(sha(target) == result['output_sha256'], 'Existing output changed')
            check(sha(source) == entry['output_odb_sha256'], 'Cumulative source changed')
            check(sha(entry['source_final_odb']) == entry['source_odb_sha256'], 'Solver source changed')
        write_report(previous['results'])
        print('PASS: existing four S11 ODBs verified; nothing overwritten.')
        return
    results, failures = [], []
    for case in CASES:
        try:
            results.append(build(case, entries[case]))
            print('PASS ' + case)
        except Exception as exc:
            failures.append(dict(case=case, error=str(exc)))
            traceback.print_exc()
    with open(audit_path, 'w') as handle:
        json.dump(dict(status='FAIL' if failures else 'PASS', results=results, failures=failures),
                  handle, indent=2, sort_keys=True)
    if failures:
        raise SystemExit(1)
    write_report(results)


if __name__ == '__main__':
    main()

