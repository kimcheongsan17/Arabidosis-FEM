from __future__ import print_function

import argparse
import csv
import hashlib
import json
import math
import os
import shutil
import sys
import re
import traceback
import V58_WHOLE_HISTORY as WHOLE

from abaqusConstants import CENTROID, SCALAR
from odbAccess import openOdb


CASES = ('WT17-12', 'MT17-12', 'WT17-3', 'MT17-3')


FIELD_SPECS = (
    ('ACPEEQ', 'Cumulative diagnostic element-maximum PEEQ; zero when diagnostics are disabled'),
    ('LNCUM', 'Cumulative true strain from final boundary length ln(Lfinal/L0)'),
    ('ENGCUM', 'Cumulative engineering strain from final boundary length Lfinal/L0-1'),
    ('SVM_CUR', 'Final current von Mises stress; not summed across stress-free remeshes'),
    ('LECURMAX', 'Final current maximum absolute logarithmic-strain component'),
    ('PBASE', 'Retained remesh base-pressure memory in MPa; not material stress'),
    ('PAPP', 'Pressure applied in the final accepted stage in MPa'),
    ('P_TOT', 'Total physical pressure history PBASE+PAPP in MPa; not material stress'),
)

SUMMARY_COLUMNS = (
    'case', 'region', 'element_count',
    'prior_cumulative_peeq', 'final_stage_peeq_median_element_max',
    'accumulated_peeq_median', 'accumulated_peeq_max',
    'immutable_L0', 'final_boundary_length',
    'cumulative_engineering_strain', 'cumulative_true_strain',
    'final_current_LE_abs_median_element_max',
    'final_current_S_mises_median_element_max_MPa',
    'final_current_S_mises_max_MPa',
    'retained_base_pressure_MPa', 'final_stage_applied_pressure_MPa',
    'total_physical_pressure_MPa',
    'peeq_source_mode',
)


def read_json(path):
    with open(path, 'r') as handle:
        return json.load(handle)


def write_json(path, value):
    with open(path, 'w') as handle:
        json.dump(value, handle, indent=2, sort_keys=True)
        handle.write('\n')


def sha256(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as handle:
        while True:
            chunk = handle.read(1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def median(values):
    values = sorted(float(value) for value in values)
    if not values:
        return 0.0
    middle = len(values) // 2
    if len(values) % 2:
        return values[middle]
    return 0.5 * (values[middle - 1] + values[middle])


def find_case_roots(start):
    start = os.path.abspath(start)

    def has_run(path):
        try:
            names = os.listdir(path)
        except OSError:
            return False
        return any(re.match(r'^run(?:_\d+)?$', name, re.I) and
                   os.path.isdir(os.path.join(path, name)) for name in names)

    def children_with_run(path):
        found = []
        try:
            names = sorted(os.listdir(path))
        except OSError:
            return found
        for name in CASES:
            if name not in names:
                continue
            child = os.path.join(path, name)
            if os.path.isdir(child) and has_run(child):
                found.append(child)
        return found

    if has_run(start):
        return [start]
    # Stay inside the requested package; never fall back to sibling old runs.
    return children_with_run(start)


def locate_final_result(case_root):
    runs = [os.path.join(case_root, n) for n in os.listdir(case_root)
            if re.match(r'^run(?:_\d+)?$', n, re.I) and os.path.isdir(os.path.join(case_root, n))]
    if not runs:
        raise RuntimeError('No run/run_N folder exists')
    def run_index(path):
        parts = os.path.basename(path).split('_')
        return int(parts[-1]) if len(parts) > 1 else 0
    latest_run = max(runs, key=run_index)
    # The same terminal controller record used by RUN_ALL authorizes postprocessing.
    # Never choose a successful intermediate branch by its file modification time.
    master_path = os.path.join(latest_run, 'V77_FINAL_RESULT.json')
    master = read_json(master_path)
    if master.get('status') not in ('SUCCESS_AFTER_INITIAL_31B_AUTO_REMESH_AND_V69',
                                  'SUCCESS_IN_31B_NO_REMESH_REQUIRED'):
        raise RuntimeError('Latest run has no successful terminal controller result: ' + master_path)
    odb_path = WHOLE.relative_run_file(master['final_odb'], latest_run)
    status_path, status = master_path, master
    if master['status'] == 'SUCCESS_AFTER_INITIAL_31B_AUTO_REMESH_AND_V69':
        status_path = os.path.join(latest_run, 'B69', 'chain', 'FINAL', 'FINAL_STATUS.json')
        status = read_json(status_path)
        final_odb = WHOLE.relative_run_file(status['final_odb'], latest_run)
        if status.get('status') != 'success' or os.path.normcase(final_odb) != os.path.normcase(odb_path):
            raise RuntimeError('Terminal controller and canonical continuation final disagree')
        input_path = WHOLE.relative_run_file(status['final_input'], latest_run)
        job = status.get('final_job')
    else:
        input_path = os.path.splitext(odb_path)[0] + '.inp'
        job = master.get('final_job') or os.path.splitext(os.path.basename(odb_path))[0]
    if (os.path.splitext(odb_path)[1].lower() != '.odb' or
            job != os.path.splitext(os.path.basename(odb_path))[0] or
            os.path.normcase(input_path) != os.path.normcase(os.path.splitext(odb_path)[0] + '.inp')):
        raise RuntimeError('Final job, INP and ODB identity mismatch')
    for path in (odb_path, input_path):
        if (not os.path.normcase(os.path.abspath(path)).startswith(
                os.path.normcase(os.path.abspath(latest_run)) + os.sep) or not os.path.isfile(path)):
            raise RuntimeError('Missing final INP/ODB inside latest run: ' + path)
    with open(os.path.splitext(odb_path)[0] + '.sta') as handle:
        if 'THE ANALYSIS HAS COMPLETED SUCCESSFULLY' not in handle.read().upper():
            raise RuntimeError('Final solver did not complete successfully')
    return status_path, odb_path, status


def find_measures(work_dir, job_name):
    if re.match(r'^J3AZP_iter_\d+$', job_name):
        initial = os.path.join(work_dir, 'measures_' + job_name[len('J3AZP_'):] + '.csv')
        if os.path.isfile(initial):
            return initial
    tail = job_name
    marker = 'J3AZP_CASE_RB68_'
    if marker in tail:
        tail = tail.split(marker, 1)[1]
    exact = os.path.join(work_dir, 'V68_measures_%s.csv' % tail)
    if os.path.isfile(exact):
        return exact
    raise RuntimeError('Matching final-job measures CSV missing: ' + exact)


def read_final_lengths(path):
    result = {}
    with open(path, 'r') as handle:
        for row in csv.DictReader(handle):
            name = row.get('set_name')
            if name:
                result[name.lower()] = float(row['last_boundary_length'])
    return result


def repository_item_case_insensitive(repository, requested):
    for name in repository.keys():
        if name.lower() == requested.lower():
            return repository[name]
    raise KeyError(requested)


def per_element_max(field, element_set, attr=None):
    result = {}
    if field is None:
        return result
    for value in field.getSubset(region=element_set).values:
        if attr:
            number = float(getattr(value, attr))
        else:
            data = value.data
            if isinstance(data, (float, int)):
                number = abs(float(data))
            else:
                number = max(abs(float(component)) for component in data)
        previous = result.get(value.elementLabel)
        if previous is None or number > previous:
            result[value.elementLabel] = number
    return result


def final_diagnostic_peeq(case_root, source_odb):
    """Read one verified final pair; never add regional summaries to its history."""
    import imp
    config = read_json(os.path.join(case_root, 'V58_CONFIG.json'))
    if not config.get('diagnostic_peeq_enabled', False):
        if (config.get('diagnostic_element_history_enabled', False) or
                config.get('postyield_material_mode') != 'LINEAR_ELASTIC_NO_PLASTIC'):
            raise RuntimeError('Unsupported non-diagnostic cumulative PEEQ policy')
        return dict(mode='DISABLED_PURE_ELASTIC', element_maxima={}, baseline_maxima={},
                    segment_maxima={}, provenance={},
                    description='PEEQ disabled for pure linear elasticity; zero is not a diagnostic measurement')
    if not config.get('diagnostic_element_history_enabled', False):
        raise RuntimeError('Final diagnostic PEEQ requires element-history policy')
    common = imp.load_source('cumulative_pair_common', os.path.join(case_root, 'V58_COMMON.py'))
    folder = os.path.dirname(source_odb)
    job = os.path.splitext(os.path.basename(source_odb))[0]
    if not common.diagnostic_pair_completed(folder, job):
        raise RuntimeError('Final cumulative PEEQ requires a verified COMPLETE pair: ' + job)
    native_path = source_odb.encode(sys.getfilesystemencoding() or 'utf-8') if not isinstance(source_odb, str) else source_odb
    source = openOdb(path=native_path, readOnly=True)
    try:
        step = list(source.steps.values())[-1]
        paired = common.diagnostic_peeq_source(source_odb, os.path.splitext(source_odb)[0] + '.inp',
                                               source, step.name, step.frames[-1], config)
    finally:
        source.close()
    manifest = read_json(paired['provenance']['manifest'])
    baseline = read_json(manifest['pretrial_state'])['v82_controller_state']['diagnostic_element_history']['elements']
    prior, segment = {}, {}
    for label, point, material, value in paired['rows']:
        previous = float(baseline[str(label)]['points'][str(point)])
        increment = float(value) - previous
        if increment < -1.0e-12:
            raise RuntimeError('Diagnostic cumulative PEEQ regressed below its immutable baseline')
        prior[label] = max(prior.get(label, 0.0), previous)
        segment[label] = max(segment.get(label, 0.0), max(0.0, increment))
    maxima = paired['element_maxima']
    if set(prior) != set(maxima) or set(segment) != set(maxima):
        raise RuntimeError('Final diagnostic PEEQ history coverage mismatch')
    return dict(mode='VERIFIED_DIAGNOSTIC_ELEMENT_HISTORY', element_maxima=maxima,
                baseline_maxima=prior, segment_maxima=segment, provenance=paired['provenance'],
                description='Diagnostic-only cumulative PEEQ from pointwise baseline plus final segment, then element maximum; not main-solver plastic strain')


def scalar_field(frame, name, description, instance, values_by_label):
    labels = sorted(values_by_label)
    data = tuple((float(values_by_label[label]),) for label in labels)
    field = frame.FieldOutput(name=name, description=description, type=SCALAR)
    field.addData(position=CENTROID, instance=instance, labels=labels, data=data)


def validate_output_odb(path):
    odb = openOdb(path=path, readOnly=True)
    try:
        step = list(odb.steps.values())[-1]
        frame = step.frames[-1]
        missing = [name for name, _ in FIELD_SPECS if name not in frame.fieldOutputs]
        if missing:
            raise RuntimeError('ODB validation failed; missing fields: %s' % ', '.join(missing))
        return sorted(frame.fieldOutputs.keys())
    finally:
        odb.close()


def process_case(case_root, output_root):
    case_name = os.path.basename(os.path.normpath(case_root))
    status_path, source_odb, status = locate_final_result(case_root)
    work_dir = os.path.dirname(source_odb)
    handoff_path = os.path.join(work_dir, 'V48_HANDOFF.json')
    state_path = os.path.join(work_dir, 'SYNC_ACCEPTED_STATE.json')
    if not os.path.isfile(state_path):
        state_path = os.path.join(work_dir, 'V60_CURRENT_STATE.json')
    initial_final = status.get('status') == 'SUCCESS_IN_31B_NO_REMESH_REQUIRED'
    if (not os.path.isfile(handoff_path) and not initial_final) or not os.path.isfile(state_path):
        raise RuntimeError('Required retained-state JSON is missing beside final ODB: %s' % work_dir)

    handoff = read_json(handoff_path) if os.path.isfile(handoff_path) else {}
    if not handoff:
        handoff_path = None  # A31 has no reference reset or retained prior PEEQ.
    state = read_json(state_path)
    job_name = os.path.splitext(os.path.basename(source_odb))[0]
    if state.get('job') != job_name:
        raise RuntimeError('Final ODB and accepted-state job differ')
    measures_path = find_measures(work_dir, job_name)
    final_lengths = read_final_lengths(measures_path)
    immutable_l0 = handoff.get('immutable_L0_by_set') or state.get('immutable_L0_by_set') or {}

    case_output = os.path.join(output_root, case_name)
    if not os.path.isdir(case_output):
        os.makedirs(case_output)
    output_odb = os.path.join(case_output, '%s_FINAL_CUMULATIVE.odb' % case_name)
    if os.path.normcase(os.path.abspath(output_odb)) == os.path.normcase(os.path.abspath(source_odb)):
        raise RuntimeError('Output must not overwrite the source ODB')
    source_hash_before = sha256(source_odb)
    peeq_source = final_diagnostic_peeq(case_root, source_odb)
    if os.path.exists(output_odb):
        os.remove(output_odb)
    shutil.copy2(source_odb, output_odb)

    odb = openOdb(path=output_odb, readOnly=False)
    rows = []
    try:
        instance_name = handoff.get('target_instance', state.get('target_instance', 'PART-2-1'))
        instance = repository_item_case_insensitive(odb.rootAssembly.instances, instance_name)
        step = list(odb.steps.values())[-1]
        frame = step.frames[-1]
        stress_field = frame.fieldOutputs['S'] if 'S' in frame.fieldOutputs else None
        strain_field = frame.fieldOutputs['LE'] if 'LE' in frame.fieldOutputs else None

        values = dict((name, {}) for name, _ in FIELD_SPECS)
        values['SVM_CUR'] = per_element_max(stress_field, instance, 'mises')
        values['LECURMAX'] = per_element_max(strain_field, instance)
        for index in range(1, 16):
            region = 'AZ_%02d' % index
            elset_name = 'V81_AZ_SET_%02d' % index
            element_set = repository_item_case_insensitive(instance.elementSets, elset_name)
            labels = sorted(set(element.label for element in element_set.elements))

            if (peeq_source['mode'] == 'VERIFIED_DIAGNOSTIC_ELEMENT_HISTORY' and
                    any(label not in peeq_source['element_maxima'] for label in labels)):
                raise RuntimeError('Final diagnostic PEEQ missing AZ element in ' + region)
            peeq_now = peeq_source['segment_maxima']
            stress_now = per_element_max(stress_field, element_set, 'mises')
            strain_now = per_element_max(strain_field, element_set)
            prior_peeq = median([peeq_source['baseline_maxima'].get(label, 0.0) for label in labels])

            length_name = 'AZ_L_sur_%02d' % index
            l0 = float(immutable_l0.get(length_name, immutable_l0.get(length_name.upper(), 0.0)))
            final_length = float(final_lengths.get(length_name.lower(), 0.0))
            if l0 <= 0.0 or final_length <= 0.0:
                raise RuntimeError('Invalid L0/final length for %s: %s, %s' % (region, l0, final_length))
            engineering_strain = final_length / l0 - 1.0
            true_strain = math.log(final_length / l0)

            surface = 'AZ_p_surface_%02d' % index
            pbase = float(state.get('base_pressure_by_surface', {}).get(surface, 0.0))
            papp = float(state.get('applied_pressure_by_surface', {}).get(surface, 0.0))
            ptotal = float(state.get('physical_total_by_surface', {}).get(surface, pbase + papp))

            for label in labels:
                values['ACPEEQ'][label] = float(peeq_source['element_maxima'].get(label, 0.0))
                values['LNCUM'][label] = true_strain
                values['ENGCUM'][label] = engineering_strain
                values['SVM_CUR'][label] = float(stress_now.get(label, 0.0))
                values['LECURMAX'][label] = float(strain_now.get(label, 0.0))
                values['PBASE'][label] = pbase
                values['PAPP'][label] = papp
                values['P_TOT'][label] = ptotal

            accumulated_values = [values['ACPEEQ'][label] for label in labels]
            stress_values = [values['SVM_CUR'][label] for label in labels]
            strain_values = [values['LECURMAX'][label] for label in labels]
            current_peeq_values = [float(peeq_now.get(label, 0.0)) for label in labels]
            rows.append({
                'case': case_name,
                'region': region,
                'element_count': len(labels),
                'prior_cumulative_peeq': prior_peeq,
                'final_stage_peeq_median_element_max': median(current_peeq_values),
                'accumulated_peeq_median': median(accumulated_values),
                'accumulated_peeq_max': max(accumulated_values) if accumulated_values else 0.0,
                'immutable_L0': l0,
                'final_boundary_length': final_length,
                'cumulative_engineering_strain': engineering_strain,
                'cumulative_true_strain': true_strain,
                'final_current_LE_abs_median_element_max': median(strain_values),
                'final_current_S_mises_median_element_max_MPa': median(stress_values),
                'final_current_S_mises_max_MPa': max(stress_values) if stress_values else 0.0,
                'retained_base_pressure_MPa': pbase,
                'final_stage_applied_pressure_MPa': papp,
                'total_physical_pressure_MPa': ptotal,
                'peeq_source_mode': peeq_source['mode'],
            })

        for name, description in FIELD_SPECS:
            if name == 'ACPEEQ':
                description = peeq_source['description']
            scalar_field(frame, name, description, instance, values[name])
        odb.save()
    finally:
        odb.close()

    whole_audit = WHOLE.apply(output_odb, source_odb, case_output)

    csv_path = os.path.join(case_output, '%s_SECTION_CUMULATIVE_SUMMARY.csv' % case_name)
    with open(csv_path, 'wb') as handle:
        writer = csv.DictWriter(handle, fieldnames=SUMMARY_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    verified_fields = validate_output_odb(output_odb)
    if sha256(source_odb) != source_hash_before:
        raise RuntimeError('Source ODB changed during postprocessing')

    result = {
        'case': case_name,
        'source_final_odb': source_odb,
        'source_final_status': status_path,
        'source_handoff': handoff_path,
        'source_state': state_path,
        'source_measures': measures_path,
        'source_odb_sha256': source_hash_before,
        'source_odb_unchanged': True,
        'output_odb': output_odb,
        'output_odb_sha256': sha256(output_odb),
        'summary_csv': csv_path,
        'fields_added': dict(FIELD_SPECS, ACPEEQ=peeq_source['description']),
        'whole_structure_history': whole_audit,
        'verified_field_output_keys': verified_fields,
        'stress_semantics': 'Original S and SVM_CUR remain final-segment stress. S_ACC_APPROX sums one accepted endpoint per stress-reset segment; SVM_ACC_APPROX is Mises of that tensor sum, not a sum of Mises.',
        'approximate_strain_semantics': 'LE_ACC_APPROX sums saved LE components per reset segment in matching SAX1 material directions and saved section points; it is not exact finite-strain composition.',
        'pressure_semantics': 'PBASE/PAPP/P_TOT are retained pressure-loading memory, not material stress.',
        'peeq_semantics': peeq_source['description'],
        'peeq_source_mode': peeq_source['mode'],
        'peeq_source_provenance': peeq_source['provenance'],
        'peeq_summary_semantics': 'Prior is the median of element baseline maxima; final-stage values are pointwise cumulative-minus-baseline before element maximum. Neither regional summary is added to ACPEEQ.',
        'strain_semantics': 'LNCUM/ENGCUM use immutable L0 and final measured boundary length for each AZ region.',
        'rows': rows,
    }
    json_path = os.path.join(case_output, '%s_SECTION_CUMULATIVE_SUMMARY.json' % case_name)
    write_json(json_path, result)
    return result


def write_combined_csv(path, results):
    rows = []
    for result in results:
        rows.extend(result['rows'])
    if not rows:
        return
    with open(path, 'wb') as handle:
        writer = csv.DictWriter(handle, fieldnames=SUMMARY_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description='Add whole-structure remesh history and retained AZ fields to final V58 ODB copies.')
    here = os.path.dirname(os.path.abspath(__file__))
    parser.add_argument('--root', default=os.path.dirname(here))
    parser.add_argument('--output', default=None)
    parser.add_argument('--case', default=None, help='Optional case folder name, e.g. MT17-3')
    args = parser.parse_args()

    root = os.path.abspath(args.root)
    output_root = os.path.abspath(args.output or os.path.join(here, 'OUTPUT'))
    if not os.path.isdir(output_root):
        os.makedirs(output_root)
    success_marker = os.path.join(output_root, 'POSTPROCESS_SUCCESS.txt')
    if os.path.exists(success_marker):
        os.remove(success_marker)
    case_roots = find_case_roots(root)
    if args.case:
        case_roots = [path for path in case_roots
                      if os.path.basename(os.path.normpath(path)).lower() == args.case.lower()]
    elif set(os.path.basename(path) for path in case_roots) != set(CASES):
        raise RuntimeError('Both case run folders are required in this package: ' + root)
    if not case_roots:
        raise RuntimeError('No case folder containing run/run_N was found relative to %s' % root)

    results = []
    failures = []
    for case_root in case_roots:
        name = os.path.basename(os.path.normpath(case_root))
        print('[START] %s' % name)
        try:
            result = process_case(case_root, output_root)
            results.append(result)
            print('[DONE ] %s -> %s' % (name, result['output_odb']))
        except Exception as exc:
            failures.append({'case': name, 'error': str(exc)})
            print('[FAIL ] %s: %s' % (name, exc))
            traceback.print_exc()

    manifest = {
        'format': 'V58_FINAL_CUMULATIVE_RESET_TENSOR_SUM_4_STRAIN_DISPLAY',
        'root_scanned': root,
        'output_root': output_root,
        'case_count': len(results),
        'failure_count': len(failures),
        'results': results,
        'failures': failures,
        'fields': dict(FIELD_SPECS),
    }
    write_json(os.path.join(output_root, 'POSTPROCESS_MANIFEST.json'), manifest)
    write_combined_csv(os.path.join(output_root, 'ALL_CASES_SECTION_CUMULATIVE_SUMMARY.csv'), results)
    if failures:
        raise SystemExit(1)
    with open(success_marker, 'w') as handle:
        handle.write('All discovered cases completed and ODB field validation passed.\n')


if __name__ == '__main__':
    main()
