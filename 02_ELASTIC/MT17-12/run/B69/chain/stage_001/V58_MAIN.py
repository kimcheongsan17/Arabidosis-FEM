# -*- coding: utf-8 -*-
"""V58 master and stage-chain orchestration."""
from __future__ import print_function
import os
import sys
import V58_COMMON as COMMON


def accepted_diagnostic_recovery(work_dir, rejected_job, config):
    """Reuse an accepted COMPLETE pair, never an arbitrary successful trial."""
    import glob
    import json
    import re
    import V58_COMMON as common
    if not config.get('diagnostic_element_history_enabled', False):
        return None
    def read(path):
        with open(path, 'r') as stream:
            return json.load(stream)
    def number(job):
        match = re.search(r'_iter_(\d+)$', job)
        return int(match.group(1)) if match else -1
    rejected_number = number(rejected_job)
    candidates = []
    for accepted_path in glob.glob(os.path.join(work_dir, 'SYNC_ACCEPTED_*.json')):
        proof = read(accepted_path)
        job = str(proof.get('job', ''))
        if (proof.get('sync_accepted_state') is not True or number(job) < 0 or
                number(job) >= rejected_number or
                os.path.basename(accepted_path) != 'SYNC_ACCEPTED_' + job + '.json'):
            continue
        manifest_path = os.path.join(work_dir, 'DIAGNOSTIC_' + job + '.json')
        manifest = read(manifest_path)
        if manifest.get('status') != 'COMPLETE' or manifest.get('main_job') != job:
            continue
        if not common.diagnostic_pair_completed(work_dir, job):
            raise RuntimeError('Accepted recovery pair failed integrity verification: ' + job)
        source_input = os.path.abspath(os.path.join(work_dir, job + '.inp'))
        if os.path.normcase(source_input) != os.path.normcase(os.path.abspath(manifest['main_input'])):
            raise RuntimeError('Accepted recovery source-folder mismatch')
        probe_path = os.path.join(work_dir, 'V82_PROBE_' + job + '.json')
        probe = read(probe_path)
        if probe.get('overshoot_detected', False):
            raise RuntimeError('Accepted recovery proof has rejected overshoot: ' + job)
        common.assert_strict_safe_frame(probe, config, job)
        state_path = os.path.join(work_dir, 'V60_STATE_' + job + '.json')
        if not os.path.isfile(state_path):
            state_path = os.path.join(work_dir, 'V48_STATE_' + job + '.json')
        state = read(state_path)
        if state.get('job') != job or not state.get('original_L0_by_set'):
            raise RuntimeError('Accepted recovery state missing lineage: ' + job)
        candidates.append((number(job), job, state_path, accepted_path, manifest_path))
    if not candidates:
        return None
    _, job, state_path, accepted_path, manifest_path = max(candidates)
    audit = {'policy': 'PREVIOUS_VERIFIED_ACCEPTED_COMPLETE_PAIR',
             'rejected_job': rejected_job, 'selected_job': job,
             'selected_input': os.path.abspath(os.path.join(work_dir, job + '.inp')),
             'selected_odb': os.path.abspath(os.path.join(work_dir, job + '.odb')),
             'selected_state': os.path.abspath(state_path),
             'accepted_proof': os.path.abspath(accepted_path),
             'pair_manifest': os.path.abspath(manifest_path),
             'failed_trial_committed': False}
    with open(os.path.join(work_dir, 'DIAGNOSTIC_RECOVERY_' + rejected_job + '.json'), 'w') as stream:
        json.dump(audit, stream, indent=2, sort_keys=True)
    return audit

if len(sys.argv) < 2:
    raise SystemExit('Missing V58 subcommand')
_v58_command = sys.argv[1].strip().lower()
_v58_args = sys.argv[2:]

if _v58_command == 'master':
    sys.argv = ['master.py'] + _v58_args
    import csv
    import glob
    import hashlib
    import json
    import os
    import re
    import shutil
    import subprocess
    import sys
    import traceback

    VERSION = 'V58_COMPACT_LOCAL_AUTHORITY_GENERIC_2026-08-27_CORE_V88'
    JOB3 = 'Job-3.inp'
    CONFIG = 'V58_CONFIG.json'
    INITIAL_31B = 'V58_FEEDBACK.py'
    INITIAL_EXTRACTOR = 'V58_REMESH.py'
    MASTER_ERROR = 'V82_MASTER_ERROR.txt'
    DRIVER_STATUS = 'V77_31B_STATUS.json'

    V69_FILES = ['V58_MAIN.py', 'V58_FEEDBACK.py', 'V58_REMESH.py', 'V58_COMMON.py']


    def read_text(path):
        with open(path, 'r') as f:
            return f.read()


    def write_text(path, text):
        with open(path, 'w') as f:
            f.write(text)


    def read_json(path):
        with open(path, 'r') as f:
            return json.load(f)


    def write_json(path, data):
        with open(path, 'w') as f:
            json.dump(data, f, indent=2, sort_keys=True)


    def require_file(path, label):
        if not os.path.isfile(path):
            raise RuntimeError('%s not found: %s' % (label, path))
        return os.path.abspath(path)


    def unique_dir(path):
        if not os.path.exists(path):
            return path
        i = 1
        while os.path.exists(path + '_' + str(i)):
            i += 1
        return path + '_' + str(i)


    def q(value):
        return '"' + str(value).replace('"', '') + '"'


    def run(command, cwd, log_path):
        print('RUN:', command)
        print('CWD:', cwd)
        with open(log_path, 'a') as f:
            f.write('RUN: ' + command + '\n')
            f.write('CWD: ' + cwd + '\n')
        rc = subprocess.call(command, shell=True, cwd=cwd)
        print('RETURN CODE:', rc)
        with open(log_path, 'a') as f:
            f.write('RETURN CODE: %s\n\n' % rc)
        return rc


    def sha256_file(path):
        d = hashlib.sha256()
        with open(path, 'rb') as f:
            while True:
                b = f.read(1024 * 1024)
                if not b:
                    break
                d.update(b)
        return d.hexdigest()


    def copy_file(src, dst):
        require_file(src, 'copy source')
        parent = os.path.dirname(dst)
        if parent and not os.path.isdir(parent):
            os.makedirs(parent)
        shutil.copy2(src, dst)
        require_file(dst, 'copy destination')
        return os.path.abspath(dst)

    def _parse_attrs(header):
        out = {}
        for token in header.split(',')[1:]:
            if '=' in token:
                key, value = token.split('=', 1)
                out[key.strip().lower()] = value.strip()
        return out


    def _parse_assembly_elsets(inp_text):
        lines = inp_text.replace('\r\n', '\n').replace('\r', '\n').split('\n')
        result = {}
        i = 0
        while i < len(lines):
            st = lines[i].strip()
            if not st.lower().startswith('*elset'):
                i += 1
                continue
            attrs = _parse_attrs(st)
            name = attrs.get('elset')
            instance = attrs.get('instance')
            j = i + 1
            rows = []
            while j < len(lines) and not lines[j].lstrip().startswith('*'):
                row = lines[j].strip()
                if row and not row.startswith('**'):
                    rows.append(row)
                j += 1
            if name and instance:
                values = []
                generate = 'generate' in st.lower()
                for row in rows:
                    toks = [x.strip() for x in row.split(',') if x.strip()]
                    if generate and len(toks) >= 3:
                        a, b, inc = int(toks[0]), int(toks[1]), int(toks[2])
                        values.extend(list(range(a, b + (1 if inc > 0 else -1), inc)))
                    else:
                        for tok in toks:
                            values.append(int(tok))
                result[name.upper()] = {'name': name, 'instance': instance, 'elements': set(values)}
            i = j
        return result


    def _parse_surfaces(inp_text):
        lines = inp_text.replace('\r\n', '\n').replace('\r', '\n').split('\n')
        out = {}
        i = 0
        while i < len(lines):
            st = lines[i].strip()
            if not st.lower().startswith('*surface'):
                i += 1
                continue
            attrs = _parse_attrs(st)
            name = attrs.get('name')
            rows = []
            j = i + 1
            while j < len(lines) and not lines[j].lstrip().startswith('*'):
                row = lines[j].strip()
                if row and not row.startswith('**'):
                    parts = [x.strip() for x in row.split(',')]
                    if len(parts) >= 2:
                        rows.append((parts[0], parts[1].upper()))
                j += 1
            if name:
                out[name.upper()] = {'name': name, 'rows': rows}
            i = j
        return out


    def _format_elset(name, instance, elements):
        ids = sorted(int(x) for x in elements)
        lines = ['*Elset, elset=%s, instance=%s' % (name, instance)]
        for i in range(0, len(ids), 16):
            lines.append(', '.join(str(x) for x in ids[i:i+16]))
        return '\n'.join(lines) + '\n'


    def prepare_job3_local_az_sets(source_path, output_path, config, audit_path):
        text = read_text(source_path)
        local = config.get('az_local_surface_feedback', {})
        mapping = local.get('surface_to_length_set', {})
        count = int(local.get('expected_surface_count', 15))
        total_name = str(local.get('total_length_set_name', 'AZ_L_sur_TOTAL'))
        elsets = _parse_assembly_elsets(text)
        surfaces = _parse_surfaces(text)
        union = set()
        owner = {}
        rows = []
        instance = None
        for index in range(1, count + 1):
            surf = 'AZ_p_surface_%02d' % index
            requested = mapping.get(surf, 'AZ_L_sur_%02d' % index)
            local_meta = elsets.get(str(requested).upper())
            if local_meta is None or not local_meta['elements']:
                raise RuntimeError('Missing/empty explicit local AZ length Assembly Elset: %s for %s' % (requested, surf))
            if instance is None:
                instance = local_meta['instance']
            elif str(instance).upper() != str(local_meta['instance']).upper():
                raise RuntimeError('Local AZ length sets use different instances: %s vs %s' % (instance, local_meta['instance']))
            surface_meta = surfaces.get(surf.upper())
            if surface_meta is None or len(surface_meta['rows']) != 1:
                raise RuntimeError('Expected exactly one region row for pressure surface ' + surf)
            region, side = surface_meta['rows'][0]
            region_meta = elsets.get(str(region).upper())
            if region_meta is None:
                raise RuntimeError('Pressure surface region Elset is missing: %s for %s' % (region, surf))
            if local_meta['elements'] != region_meta['elements']:
                only_local = sorted(local_meta['elements'] - region_meta['elements'])[:20]
                only_region = sorted(region_meta['elements'] - local_meta['elements'])[:20]
                raise RuntimeError('Local AZ length set does not match same-number pressure region: %s <-> %s; only_local=%r only_region=%r' %
                                   (requested, region, only_local, only_region))
            overlap = sorted([eid for eid in local_meta['elements'] if eid in owner])
            if overlap:
                raise RuntimeError('Local AZ length sets overlap: %s shares elements %r with earlier sets' % (requested, overlap[:20]))
            for eid in local_meta['elements']:
                owner[eid] = requested
            union.update(local_meta['elements'])
            rows.append({'index': index, 'pressure_surface': surf, 'length_set': local_meta['name'],
                         'surface_region_elset': region_meta['name'], 'side': side,
                         'instance': local_meta['instance'], 'element_count': len(local_meta['elements']),
                         'first_element': min(local_meta['elements']), 'last_element': max(local_meta['elements'])})
        if not union:
            raise RuntimeError('AZ local set union is empty')
        existing = elsets.get(total_name.upper())
        if existing is not None:
            if existing['elements'] != union or str(existing['instance']).upper() != str(instance).upper():
                raise RuntimeError('Existing %s does not equal union of the 15 local AZ sets' % total_name)
            prepared = text
            created = False
        else:
            marker = re.search(r'(?im)^\s*\*End Assembly\s*$', text)
            if marker is None:
                raise RuntimeError('Could not find *End Assembly while adding ' + total_name)
            prepared = text[:marker.start()] + _format_elset(total_name, instance, union) + text[marker.start():]
            created = True
        write_text(output_path, prepared)
        write_json(audit_path, {'status': 'PASS', 'format': 'V78_2_LOCAL_AZ_SET_MAPPING_1',
                                'source_input': os.path.abspath(source_path),
                                'prepared_input': os.path.abspath(output_path),
                                'total_length_set': total_name, 'total_element_count': len(union),
                                'total_set_created': created, 'instance': instance, 'rows': rows})
        return os.path.abspath(output_path)


    def ensure_zero_reference_support_loads(input_path, config):
        """Expose intentional zero-load PEDI/TOP surfaces to the controller.

        The authority Job-3 is never modified.  Only the prepared run-local copy is
        normalized, and a missing surface is added only when its configured
        reference pressure is exactly zero.
        """
        text = read_text(input_path)
        targets = [
            ('PEDI_p_surface_01', float(config.get('pedi_reference_pressure_MPa', 0.0))),
            ('PEDI_p_surface_02', float(config.get('pedi_reference_pressure_MPa', 0.0))),
            ('top_surface_p', float(config.get('top_reference_pressure_MPa', 0.0))),
        ]
        additions = []
        for surface, reference_pressure in targets:
            row = re.search(r'(?im)^\s*' + re.escape(surface) + r'\s*,\s*P\s*,', text)
            if row is not None:
                continue
            if abs(reference_pressure) > 1.0e-14:
                raise RuntimeError(
                    'Missing nonzero support pressure row cannot be synthesized: ' + surface)
            additions.extend(['*Dsload', surface + ', P, 0.'])
        if not additions:
            return os.path.abspath(input_path)
        marker = re.search(r'(?im)^\s*\*\*\s*CONTROLS\s*$', text)
        if marker is None:
            marker = re.search(r'(?im)^\s*\*End Step\s*$', text)
        if marker is None:
            raise RuntimeError('Cannot place zero-reference support loads before step end')
        block = ('** V58 controller-discovery rows; physical pressure remains zero.\n' +
                 '\n'.join(additions) + '\n')
        write_text(input_path, text[:marker.start()] + block + text[marker.start():])
        return os.path.abspath(input_path)

    def sta_success(path):
        if not os.path.exists(path):
            return False
        try:
            status = read_text(path).upper()
        except Exception:
            return False
        return ('THE ANALYSIS HAS COMPLETED SUCCESSFULLY' in status and
                'THE ANALYSIS HAS NOT BEEN COMPLETED' not in status and
                COMMON.diagnostic_pair_completed(os.path.dirname(path),
                    os.path.splitext(os.path.basename(path))[0]))


    def job_number(name):
        m = re.search(r'(?i)J3AZP_iter_(\d+)$', str(name))
        return int(m.group(1)) if m else -1


    def find_31b_work_dir(phase_dir):
        candidates = []
        for path in glob.glob(os.path.join(phase_dir, 'v31b_openL_noblend_PEDI2_groupLambda*')):
            if os.path.isdir(path):
                candidates.append(path)
        if not candidates:
            raise RuntimeError('31b did not create its work directory in ' + phase_dir)
        candidates.sort(key=lambda p: os.path.getmtime(p), reverse=True)
        return os.path.abspath(candidates[0])



    def is_31b_converged(work_dir):
        path = os.path.join(work_dir, 'iteration_log.csv')
        if not os.path.exists(path):
            return False
        try:
            with open(path, 'r') as f:
                rows = list(csv.DictReader(f))
            if not rows:
                return False
            value = str(rows[-1].get('all_final_stable', '')).strip().lower()
            return value in ('true', '1', 'yes')
        except Exception:
            return False

    def find_failed_job(work_dir):
        jobs = []
        for inp in glob.glob(os.path.join(work_dir, 'J3AZP_iter_*.inp')):
            job = os.path.splitext(os.path.basename(inp))[0]
            odb = os.path.join(work_dir, job + '.odb')
            if os.path.exists(odb) and not sta_success(os.path.join(work_dir, job + '.sta')):
                jobs.append(job)
        if not jobs:
            return None
        jobs.sort(key=job_number)
        return jobs[-1]


    def find_last_success_job(work_dir):
        jobs = []
        for sta in glob.glob(os.path.join(work_dir, 'J3AZP_iter_*.sta')):
            job = os.path.splitext(os.path.basename(sta))[0]
            if sta_success(sta) and os.path.exists(os.path.join(work_dir, job + '.odb')):
                jobs.append(job)
        if not jobs:
            return None
        jobs.sort(key=job_number)
        return jobs[-1]


    def classify_31b_outcome(work_dir, launcher_return_code):
        """Classify from files first; Abaqus launcher return code is advisory only."""
        status_path = os.path.join(work_dir, DRIVER_STATUS)
        status = read_json(status_path) if os.path.isfile(status_path) else {}
        state = str(status.get('status', '')).strip().upper()

        diagnostic_failure = os.path.join(work_dir, 'DIAGNOSTIC_FAILURE.json')
        if os.path.isfile(diagnostic_failure):
            return {'kind': 'DIAGNOSTIC_FAILURE', 'status': status,
                    'failed_job': None, 'diagnostic_failure': diagnostic_failure}

        if state == 'CONVERGED' or is_31b_converged(work_dir):
            return {'kind': 'CONVERGED', 'status': status, 'failed_job': None}

        if state == 'CONTROLLED_REMESH_TRANSITION':
            transition_job = status.get('transition_job') or status.get('failed_job')
            if transition_job:
                inp = os.path.join(work_dir, transition_job + '.inp')
                odb = os.path.join(work_dir, transition_job + '.odb')
                if os.path.isfile(inp) and os.path.isfile(odb):
                    return {'kind': 'REMESHABLE_ANALYSIS_FAILURE', 'status': status, 'failed_job': transition_job}

        failed_job = status.get('failed_job') if state == 'REMESHABLE_ANALYSIS_FAILURE' else None
        if failed_job:
            inp = os.path.join(work_dir, failed_job + '.inp')
            odb = os.path.join(work_dir, failed_job + '.odb')
            sta = os.path.join(work_dir, failed_job + '.sta')
            if not (os.path.isfile(inp) and os.path.isfile(odb)) or sta_success(sta):
                failed_job = None
        if failed_job is None:
            failed_job = find_failed_job(work_dir)
        if failed_job is not None:
            return {'kind': 'REMESHABLE_ANALYSIS_FAILURE', 'status': status, 'failed_job': failed_job}

        if state == 'MAX_ITER_EXHAUSTED':
            return {'kind': 'MAX_ITER_EXHAUSTED', 'status': status, 'failed_job': None}
        if state == 'POSTPROCESS_FAILURE':
            return {'kind': 'POSTPROCESS_FAILURE', 'status': status, 'failed_job': None}
        if state == 'FATAL_DRIVER_ERROR':
            return {'kind': 'FATAL_DRIVER_ERROR', 'status': status, 'failed_job': None}
        return {
            'kind': 'UNCLASSIFIED_NONCONVERGED',
            'status': status,
            'failed_job': None,
            'launcher_return_code': launcher_return_code,
        }


    def infer_instance(inp_path):
        text = read_text(inp_path)
        for wanted in ['AZ_L_sur_TOTAL', 'PEDI_L_sur_01', 'PEDI_L_sur_02', 'top_L_sur']:
            pattern = re.compile(
                r'(?i)^\s*\*Elset\b[^\n]*\belset\s*=\s*' + re.escape(wanted) +
                r'(?:\s*,|\s*$)[^\n]*\binstance\s*=\s*([^,\s]+)', re.M)
            m = pattern.search(text)
            if m:
                return m.group(1)
        raise RuntimeError('Could not infer target instance from Assembly length Elsets: ' + inp_path)


    def copy_v69_helpers(package_dir, target_dir):
        for name in V69_FILES:
            copy_file(os.path.join(package_dir, name), os.path.join(target_dir, name))


    def parse_result_file(path):
        out = {}
        if not os.path.exists(path):
            return out
        for line in read_text(path).splitlines():
            if '=' in line:
                k, v = line.split('=', 1)
                out[k.strip()] = v.strip()
        return out


    def enforce_windows_path_budget(package_dir):
        # Abaqus 2023 ships Python 2.7, which commonly remains limited to MAX_PATH.
        # Reserve room for nested run/stage/job filenames.
        package_dir = os.path.abspath(package_dir)
        estimated_chain = os.path.join(package_dir, 'run_999', 'B69', 'chain_999',
                                       'continuation_states',
                                       'Job-3new_AFTER_REMESH_S999.inp')
        estimated_serial = os.path.join(
            package_dir, 'run_999', 'B69', 'SERIAL_AZ_999',
            'serial_999_AZ_13_ROUNDROBIN', 'run_feedback_999',
            'J3AZP_RB82_iter_999.odb')
        estimated = estimated_chain if len(estimated_chain) >= len(estimated_serial) else estimated_serial
        if len(estimated) >= 240:
            raise RuntimeError(
                'Package path is too long for Abaqus Python 2.7. Move this package to a short path '
                'such as D:\\V771 or D:\\kcs\\V771. Estimated nested path length=%d: %s' %
                (len(estimated), estimated))


    def main():
        package_dir = os.path.dirname(os.path.abspath(__file__))
        case_folder = os.path.basename(package_dir)
        enforce_windows_path_budget(package_dir)
        user_job3 = require_file(os.path.join(package_dir, JOB3), 'Job-3.inp')
        config_path = require_file(os.path.join(package_dir, CONFIG), 'V58_CONFIG.json')
        config = read_json(config_path)
        abaqus = str(config.get('abaqus_command', 'abaqus'))
        refine_factor = int(config.get('refine_factor', 2))
        auto_thickness = bool(config.get('automatic_thickness_update', True))
        strict_thickness = bool(config.get('strict_thickness_update', False))

        root = unique_dir(os.path.join(package_dir, 'run'))
        os.makedirs(root)
        log_path = os.path.join(root, 'V77_COMMANDS.log')
        write_text(os.path.join(root, 'V77_VERSION.txt'), VERSION + '\n')
        write_json(os.path.join(root, 'V77_CONFIG_USED.json'), config)
        copy_file(user_job3, os.path.join(root, 'IMMUTABLE_USER_Job-3.inp'))
        write_json(os.path.join(root, 'V58_LOCAL_AUTHORITY_PROVENANCE.json'), {
            'package_version': VERSION,
            'case_identity_source': 'PACKAGE_FOLDER_NAME_ONLY',
            'case_folder': case_folder,
            'model_type_inference_enabled': False,
            'authority_input': user_job3,
            'authority_sha256': sha256_file(user_job3),
        })

        # Immutable source reference: original Job-3 material/section/plastic/thickness/L0 lineage.
        # Only the bookkeeping total AZ set may be added; local section assignments are NOT written here.
        prepared_source_job3 = os.path.join(root, 'PREPARED_SOURCE_Job-3.inp')
        mapping_audit = os.path.join(root, 'V78_2_JOB3_LOCAL_AZ_SET_MAPPING_AUDIT.json')
        source_job3 = prepare_job3_local_az_sets(
            user_job3, prepared_source_job3, config, mapping_audit)
        source_job3 = ensure_zero_reference_support_loads(source_job3, config)
        copy_file(source_job3, os.path.join(root, 'IMMUTABLE_SOURCE_Job-3.inp'))

        # V81 change: split the analysis base BEFORE the first 31b solve.
        # Job-3_local.inp is the first analyzed model; source_job3 remains the immutable lineage reference.
        analysis_job3 = os.path.join(root, 'Job-3_local.inp')
        presplit_audit = os.path.join(root, 'V81_PRE31_LOCAL_SECTION_AUDIT.json')
        presplit_cmd = (
            abaqus + ' python ' + q(os.path.join(package_dir, 'V58_REMESH.py')) + ' local_section' +
            ' ' + q(source_job3) + ' ' + q(source_job3) +
            ' ' + q(analysis_job3) + ' ' + q(presplit_audit) + ' ' + q(config_path))
        if run(presplit_cmd, package_dir, log_path) != 0:
            raise RuntimeError('V81 pre-31b local section/material split failed: ' + presplit_audit)
        require_file(analysis_job3, 'V81 first-analysis Job-3_local.inp')
        require_file(presplit_audit, 'V81 pre-31b local split audit')
        copy_file(analysis_job3, os.path.join(root, 'INITIAL_ANALYSIS_Job-3_local.inp'))

        print('=' * 78)
        print('V58 COMPACT LOCAL Job-3 -> CASE-NEUTRAL FULL AUTO')
        print('Package folder:', package_dir)
        print('Case identity (folder name only):', case_folder)
        print('Model-type inference: DISABLED')
        print('User source Job-3:', user_job3)
        print('Immutable lineage Job-3:', source_job3)
        print('First analyzed Job-3_local:', analysis_job3)
        print('Run root:', root)
        print('=' * 78)

        # ------------------------------------------------------------------
        # PHASE A: Run 31b from the PRE-SPLIT local-section Job-3_local model.
        # The package filename remains Job-3.inp inside A31 only because the 31b
        # driver has a fixed base-input name; its contents are Job-3_local.inp.
        # ------------------------------------------------------------------
        phase31 = os.path.join(root, 'A31')
        os.makedirs(phase31)
        copy_file(analysis_job3, os.path.join(phase31, JOB3))
        for runtime_name in V69_FILES:
            copy_file(os.path.join(package_dir, runtime_name), os.path.join(phase31, runtime_name))
        copy_file(config_path, os.path.join(phase31, CONFIG))

        rc31 = run(abaqus + ' python ' + q(INITIAL_31B) + ' initial', phase31, log_path)
        work31 = find_31b_work_dir(phase31)
        write_text(os.path.join(root, 'V77_31B_WORK_DIR.txt'), work31 + '\n')

        classification = classify_31b_outcome(work31, rc31)
        write_json(os.path.join(root, 'V77_31B_CLASSIFICATION.json'), classification)
        print('31b file-based classification:', classification.get('kind'))
        print('31b launcher return code (advisory only):', rc31)

        if classification.get('kind') == 'CONVERGED':
            last_success = find_last_success_job(work31)
            if last_success is None:
                raise RuntimeError('31b reported convergence but no successful ODB was found')
            result = {
                'status': 'SUCCESS_IN_31B_NO_REMESH_REQUIRED',
                'final_job': last_success,
                'final_odb': os.path.join(work31, last_success + '.odb'),
                'phase_31b_work_dir': work31,
                'master_root': root,
                'first_analysis_input': os.path.abspath(analysis_job3),
                'immutable_source_job3': os.path.abspath(source_job3),
                'pre31_local_split_audit': os.path.abspath(presplit_audit),
            }
            write_json(os.path.join(root, 'V77_FINAL_RESULT.json'), result)
            write_text(os.path.join(root, 'V77_FINAL_RESULT.txt'),
                       'V84 COMPLETE IN 31b\nfinal_odb=%s\n' % result['final_odb'])
            print('31b reached its final stable state without a remesh.')
            print('Final ODB:', result['final_odb'])
            return 0

        failed_job = classification.get('failed_job')
        if classification.get('kind') != 'REMESHABLE_ANALYSIS_FAILURE' or failed_job is None:
            raise RuntimeError(
                '31b did not converge and no remeshable failed job was identified. '
                'classification=%s. Inspect %s and V77_31B_STATUS.json. ' %
                (classification.get('kind'), work31))
        recovery = None
        if config.get('diagnostic_element_history_enabled', False):
            pair_path = os.path.join(work31, 'DIAGNOSTIC_' + failed_job + '.json')
            if os.path.isfile(pair_path) and read_json(pair_path).get('status') != 'COMPLETE':
                recovery = accepted_diagnostic_recovery(work31, failed_job, config)
                if recovery:
                    print('PAIRED RECOVERY: rejected %s; remesh accepted %s' % (
                        failed_job, recovery['selected_job']))
                    failed_job = recovery['selected_job']
        failed_input = require_file(os.path.join(work31, failed_job + '.inp'), '31b failed input')
        failed_odb = require_file(os.path.join(work31, failed_job + '.odb'), '31b failed ODB')
        target_instance = infer_instance(failed_input)
        initial_failure = {
            'failed_job': failed_job,
            'failed_input': failed_input,
            'failed_odb': failed_odb,
            'target_instance': target_instance,
            'phase_31b_work_dir': work31,
            'diagnostic_pair_recovery': recovery,
        }
        write_json(os.path.join(root, 'V77_INITIAL_FAILURE.json'), initial_failure)
        print('31b remeshable failure:', failed_job)
        print('Target instance:', target_instance)

        # ------------------------------------------------------------------
        # PHASE B: Absorb the old V48 manual handoff function automatically.
        # It reads the failed 31b ODB, selects the last converged frame, creates
        # V48_HANDOFF.json, PEEQ decision, Job-3-based Plastic and thickness tables.
        # ------------------------------------------------------------------
        copy_v69_helpers(package_dir, work31)
        # Do not overwrite the 31b analysis-base Job-3.inp, which is already local-split.
        # Keep the immutable source reference under an explicit filename for L0/material lineage.
        source_job3_work31 = os.path.join(work31, 'IMMUTABLE_SOURCE_Job-3.inp')
        copy_file(source_job3, source_job3_work31)

        # V81.1 path hotfix: the 31b work folder intentionally does not retain a
        # generic Job-3.inp because its first analyzed base was the pre-split local
        # model.  The remesher, however, needs the immutable source only for the
        # Job-3 reference element size.  Point this phase-local config explicitly
        # to the immutable source copy instead of relying on a missing relative
        # Job-3.inp filename.  No pressure/lambda/remesh control is changed.
        work31_config = json.loads(json.dumps(config))
        work31_config.setdefault('remesh_by_group', {}).setdefault('AZ', {})['reference_input'] = \
            'IMMUTABLE_SOURCE_Job-3.inp'
        write_json(os.path.join(work31, CONFIG), work31_config)
        no_previous = os.path.join(work31, '__NO_PREVIOUS_HANDOFF__.json')
        probe_state = (recovery['selected_state'] if recovery else
                       os.path.join(work31, 'V60_CURRENT_STATE.json'))
        probe_ready = False
        if os.path.isfile(probe_state):
            try:
                probe_ready = bool((read_json(probe_state).get('original_L0_by_set', {}) or {}))
            except Exception:
                probe_ready = False
        if probe_ready:
            probe_output = os.path.join(work31, 'V82_PROBE_%s.json' % failed_job)
            probe_cmd = (abaqus + ' python ' + q(os.path.join(work31, 'V58_REMESH.py')) + ' probe' +
                         ' ' + q(failed_job) + ' ' + q(failed_input) + ' ' + q(probe_state) +
                         ' ' + q(probe_output) + ' ' + q(os.path.join(work31, CONFIG)))
            if run(probe_cmd, work31, log_path) != 0:
                raise RuntimeError('Initial V82 failed/transition frame probe failed')
        elif os.path.isfile(probe_state):
            print('Initial V82 probe skipped because immutable local L0 has not yet been measured.')
        report_cmd = (
            abaqus + ' python ' + q(os.path.join(work31, 'V58_REMESH.py')) + ' report_failed' +
            ' ' + q(failed_job) + ' ' + q(source_job3_work31) +
            ' ' + q(no_previous) + ' ' + q(os.path.join(work31, CONFIG)))
        if run(report_cmd, work31, log_path) != 0:
            raise RuntimeError('Initial V48/V60 failed-state handoff generation failed')

        handoff = require_file(os.path.join(work31, 'V48_HANDOFF.json'), 'initial V48 handoff')
        initial_pbase_audit = os.path.join(work31, 'V77_INITIAL_PBASE_HANDOFF_AUDIT.json')
        initial_pbase_cmd = (
            abaqus + ' python ' + q(os.path.join(work31, 'V58_REMESH.py')) + ' pbase_audit' +
            ' NONE ' + q(failed_input) + ' ' + q(handoff) + ' ' + q(initial_pbase_audit))
        if run(initial_pbase_cmd, work31, log_path) != 0:
            raise RuntimeError('Initial 31b-to-continuation Pbase audit failed: ' + initial_pbase_audit)
        plastic_csv = require_file(
            os.path.join(work31, 'V60_MATERIAL_TRANSFER.csv'),
            'initial no-plastic material-transfer table')
        thickness_csv = require_file(
            os.path.join(work31, 'V60_JOB3_BASED_THICKNESS.csv'),
            'initial Job-3-based thickness table')
        last_length_csv = require_file(
            os.path.join(work31, 'V48_GROUP_LENGTH_LAST_CONVERGED.csv'),
            'last-converged group length table')

        # ------------------------------------------------------------------
        # PHASE C: Replace the manual CAE remesh/export step.
        # Direct SAX1 orphan-mesh reference reset + local subdivision, then apply
        # Plastic and thickness tables and audit all length-set transfers.
        # ------------------------------------------------------------------
        raw_base = os.path.join(work31, 'V71_INITIAL_REMESH_RAW')
        remesh_cmd = (
            abaqus + ' python ' + q(os.path.join(work31, 'V58_REMESH.py')) + ' remesh' +
            ' ' + q(failed_job) + ' ' + q(failed_input) + ' ' + q(raw_base) +
            ' %d RESET_ONLY %s' % (refine_factor, q(target_instance)))
        if run(remesh_cmd, work31, log_path) != 0:
            raise RuntimeError('Initial automatic reference-reset/remesh failed')
        raw_input = require_file(raw_base + '.inp', 'initial raw remesh input')

        split_input = os.path.join(work31, 'Job-3new_INITIAL_LOCAL_SECTIONS.inp')
        split_audit = os.path.join(work31, 'V81_INITIAL_LOCAL_SECTION_AUDIT.json')
        split_cmd = (
            abaqus + ' python ' + q(os.path.join(work31, 'V58_REMESH.py')) + ' local_section' +
            ' ' + q(raw_input) + ' ' + q(source_job3_work31) +
            ' ' + q(split_input) + ' ' + q(split_audit) + ' ' + q(os.path.join(work31, CONFIG)))
        if run(split_cmd, work31, log_path) != 0:
            raise RuntimeError('Initial V81 local section/material validation failed')
        require_file(split_input, 'initial local-section input')

        audit_old_input = os.path.join(work31, 'V81_INITIAL_FAILED_INPUT_SPLIT_FOR_AUDIT.inp')
        audit_old_json = os.path.join(work31, 'V81_INITIAL_FAILED_INPUT_SPLIT_FOR_AUDIT.json')
        audit_old_cmd = (
            abaqus + ' python ' + q(os.path.join(work31, 'V58_REMESH.py')) + ' local_section' +
            ' ' + q(failed_input) + ' ' + q(source_job3_work31) +
            ' ' + q(audit_old_input) + ' ' + q(audit_old_json) + ' ' + q(os.path.join(work31, CONFIG)))
        if run(audit_old_cmd, work31, log_path) != 0:
            raise RuntimeError('Initial failed-input V81 local lineage audit failed')

        plastic_input = os.path.join(work31, 'Job-3new_INITIAL_MATERIALS.inp')
        plastic_cmd = (
            abaqus + ' python ' + q(os.path.join(work31, 'V58_REMESH.py')) + ' apply_plastic' +
            ' ' + q(split_input) + ' ' + q(plastic_csv) + ' ' + q(plastic_input))
        if run(plastic_cmd, work31, log_path) != 0:
            raise RuntimeError('Initial material-preservation check failed')
        require_file(plastic_input, 'initial material-preserved input')

        ready_input = os.path.join(work31, 'Job-3new_AUTO_FROM_31B.inp')
        if auto_thickness:
            strict_arg = ' STRICT' if strict_thickness else ''
            thick_cmd = (
                abaqus + ' python ' + q(os.path.join(work31, 'V58_REMESH.py')) + ' apply_thickness' +
                ' ' + q(plastic_input) + ' ' + q(thickness_csv) + ' ' + q(ready_input) + strict_arg)
            if run(thick_cmd, work31, log_path) != 0:
                raise RuntimeError('Initial Job-3-based thickness application failed')
        else:
            copy_file(plastic_input, ready_input)
        require_file(ready_input, 'automatic initial Job-3new input')

        audit_json = os.path.join(work31, 'V77_STAGE_000_FAILED_FRAME_TO_START_LENGTH_AUDIT.json')
        audit_cmd = (
            abaqus + ' python ' + q(os.path.join(work31, 'V58_REMESH.py')) + ' audit_remesh' +
            ' ' + q(audit_old_input) + ' ' + q(ready_input) +
            ' ' + q(last_length_csv) + ' ' + q(audit_json) +
            ' ' + q(raw_base + '_REMESH_MAP.json'))
        if run(audit_cmd, work31, log_path) != 0:
            raise RuntimeError('Initial automatic remesh transfer audit failed: ' + audit_json)

        # ------------------------------------------------------------------
        # PHASE D: Start the existing V69 strict stage-chain automation using the
        # automatically generated Job-3new and V48 handoff.
        # ------------------------------------------------------------------
        phase69 = os.path.join(root, 'B69')
        os.makedirs(phase69)
        copy_v69_helpers(package_dir, phase69)
        copy_file(os.path.join(package_dir, 'V58_MAIN.py'),
                  os.path.join(phase69, 'V58_MAIN.py'))
        copy_file(source_job3, os.path.join(phase69, JOB3))
        copy_file(ready_input, os.path.join(phase69, 'Job-3new.inp'))
        copy_file(handoff, os.path.join(phase69, 'V48_HANDOFF.json'))
        config69 = dict(config)
        config69['master_work_dir'] = 'chain'
        write_json(os.path.join(phase69, CONFIG), config69)
        write_json(os.path.join(phase69, 'V71_INITIAL_JOB3NEW_LINEAGE.json'), {
            'source_type': 'INITIAL_31B_LAST_CONVERGED_AUTO_REMESH',
            'source_failed_job': failed_job,
            'source_failed_input': failed_input,
            'source_failed_odb': failed_odb,
            'generated_job3new': os.path.abspath(ready_input),
            'generated_job3new_sha256': sha256_file(ready_input),
            'handoff': os.path.abspath(handoff),
            'transfer_audit': os.path.abspath(audit_json),
            'first_analysis_input': os.path.abspath(analysis_job3),
            'immutable_source_job3': os.path.abspath(source_job3),
            'pre31_local_split_audit': os.path.abspath(presplit_audit),
        })

        rc69 = run(abaqus + ' python ' + q('V58_MAIN.py') + ' chain', phase69, log_path)
        candidates = glob.glob(os.path.join(phase69, 'chain*', 'V69_FINAL_RESULT.json'))
        if rc69 != 0 or not candidates:
            raise RuntimeError(
                'V69 continuation did not finish successfully. Inspect B69 and ' +
                os.path.join(phase69, 'V69_MASTER_ERROR.txt'))
        candidates.sort(key=lambda p: os.path.getmtime(p), reverse=True)
        v69_result = read_json(candidates[0])
        if (str(v69_result.get('status', '')).upper() != 'SUCCESS' or
                not v69_result.get('final_odb')):
            result = {
                'status': str(v69_result.get('status', 'FAILED')).upper(),
                'reason': v69_result.get('reason'),
                'v69_result_file': os.path.abspath(candidates[0]),
                'final_odb': None,
                'master_root': root,
                'first_analysis_input': os.path.abspath(analysis_job3),
                'immutable_source_job3': os.path.abspath(source_job3),
                'pre31_local_split_audit': os.path.abspath(presplit_audit),
            }
            write_json(os.path.join(root, 'V77_FINAL_RESULT.json'), result)
            write_text(os.path.join(root, 'V77_FINAL_RESULT.txt'),
                       'V84 DID NOT COMPLETE\nstatus=%s\nreason=%s\n' %
                       (result['status'], result.get('reason')))
            raise RuntimeError(
                'V69 ended without a successful final ODB: status=%s reason=%s' %
                (result['status'], result.get('reason')))
        result = {
            'status': 'SUCCESS_AFTER_INITIAL_31B_AUTO_REMESH_AND_V69',
            'initial_failed_job': failed_job,
            'automatic_initial_job3new': os.path.abspath(ready_input),
            'initial_handoff': os.path.abspath(handoff),
            'initial_transfer_audit': os.path.abspath(audit_json),
            'v69_result_file': os.path.abspath(candidates[0]),
            'final_odb': v69_result.get('final_odb'),
            'master_root': root,
            'first_analysis_input': os.path.abspath(analysis_job3),
            'immutable_source_job3': os.path.abspath(source_job3),
            'pre31_local_split_audit': os.path.abspath(presplit_audit),
            'serial_root': v69_result.get('serial_root'),
            'stage_directory_map': v69_result.get('stage_directory_map'),
        }
        write_json(os.path.join(root, 'V77_FINAL_RESULT.json'), result)
        write_text(os.path.join(root, 'V77_FINAL_RESULT.txt'),
                   'V84 COMPLETE\nfinal_odb=%s\n' % result.get('final_odb'))
        print('Softening-condition chain completed. Inspect accepted controller and final materials for actual transition.')
        print('Final ODB:', result.get('final_odb'))
        if result.get('serial_root'):
            print('Serial result root:', result.get('serial_root'))
        return 0


    if __name__ == '__main__':
        try:
            sys.exit(main() or 0)
        except Exception:
            text = traceback.format_exc()
            print(text)
            try:
                package_dir = os.path.dirname(os.path.abspath(__file__))
                write_text(os.path.join(package_dir, MASTER_ERROR), text)
            except Exception:
                pass
            sys.exit(1)

elif _v58_command == 'chain':
    sys.argv = ['chain.py'] + _v58_args
    import copy
    import csv
    import json
    import hashlib
    import os
    import re
    import shutil
    import subprocess
    import sys
    import traceback

    serial_root_for_chain = COMMON.FOLDER_LAYOUT.serial_root_for_chain
    resolve_stage_directory = COMMON.FOLDER_LAYOUT.resolve_stage_directory
    PHASE_SUPPORT = COMMON.CONTROLLER.PHASE_SUPPORT
    PHASE_SERIAL_PRE = COMMON.CONTROLLER.PHASE_SERIAL_PRE
    PHASE_SERIAL_ALL = COMMON.CONTROLLER.PHASE_SERIAL_ALL
    rejected_serial_retry_handoff = COMMON.CONTROLLER.rejected_serial_retry_handoff

    VERSION = 'V83_2_ELASTIC_PLASTIC_FOLDER_SPLIT_2026-08-04'
    CONFIG_NAME = 'V58_CONFIG.json'
    STAGE_INPUT = 'Job-3new.inp'
    JOB3_BASE = 'Job-3.inp'
    HANDOFF = 'V48_HANDOFF.json'
    STAGE_STATUS = 'V60_STAGE_STATUS.json'
    MASTER_ERROR = 'V69_MASTER_ERROR.txt'
    RESUME_PROVENANCE = 'V85_RESUME_PROVENANCE.json'

    HELPERS = ['V58_MAIN.py', 'V58_FEEDBACK.py', 'V58_REMESH.py', 'V58_COMMON.py']


    def read_text(path):
        with open(path, 'r') as f:
            return f.read()


    def write_text(path, text):
        with open(path, 'w') as f:
            f.write(text)


    def read_json(path):
        with open(path, 'r') as f:
            return json.load(f)


    def write_json(path, data):
        with open(path, 'w') as f:
            json.dump(data, f, indent=2, sort_keys=True)


    def sha256_file(path):
        digest = hashlib.sha256()
        with open(path, 'rb') as f:
            while True:
                block = f.read(1024 * 1024)
                if not block:
                    break
                digest.update(block)
        return digest.hexdigest()


    def same_file_content(path_a, path_b):
        return sha256_file(path_a) == sha256_file(path_b)


    def q(value):
        return '"' + str(value).replace('"', '') + '"'


    def run(command, cwd, log_path=None):
        print('RUN:', command)
        print('CWD:', cwd)
        if log_path:
            with open(log_path, 'a') as f:
                f.write('RUN: ' + command + '\n')
                f.write('CWD: ' + cwd + '\n')
        rc = subprocess.call(command, shell=True, cwd=cwd)
        print('RETURN CODE:', rc)
        if log_path:
            with open(log_path, 'a') as f:
                f.write('RETURN CODE: %s\n\n' % rc)
        return rc


    def unique_dir(path):
        if not os.path.exists(path):
            return path
        index = 1
        while os.path.exists(path + '_' + str(index)):
            index += 1
        return path + '_' + str(index)


    def require_file(path, label):
        if os.path.isfile(path):
            return os.path.abspath(path)
        parent = os.path.dirname(path) or os.getcwd()
        try:
            names = sorted(os.listdir(parent))
        except Exception:
            names = ['<could not list directory>']
        raise RuntimeError(
            '%s is missing or was not created: %s\nDirectory listing for %s:\n%s' % (
                label, path, parent, '\n'.join(names)))


    def durable_copy(source, destination, label):
        require_file(source, label + ' source')
        parent = os.path.dirname(destination)
        if parent and not os.path.isdir(parent):
            os.makedirs(parent)
        shutil.copy2(source, destination)
        return require_file(destination, label + ' copy')


    def infer_instance(inp_path):
        text = read_text(inp_path)
        for wanted in ['AZ_L_sur_TOTAL', 'PEDI_L_sur_01', 'PEDI_L_sur_02', 'top_L_sur']:
            pattern = re.compile(
                r'(?i)^\s*\*Elset\b[^\n]*\belset\s*=\s*' + re.escape(wanted) +
                r'(?:\s*,|\s*$)[^\n]*\binstance\s*=\s*([^,\s]+)', re.M)
            match = pattern.search(text)
            if match:
                return match.group(1)
        raise RuntimeError(
            'Could not infer target instance from exact Assembly Elsets in Job-3new.inp')


    def copy_helpers(package_dir, stage_dir):
        for name in HELPERS:
            source = os.path.join(package_dir, name)
            require_file(source, 'helper ' + name)
            shutil.copy2(source, os.path.join(stage_dir, name))


    def parse_result_file(path):
        values = {}
        if not os.path.exists(path):
            return values
        for line in read_text(path).splitlines():
            if '=' in line:
                key, value = line.split('=', 1)
                values[key.strip()] = value.strip()
        return values


    def sta_completed_successfully(path):
        if not os.path.isfile(path):
            return False
        text = read_text(path).upper()
        return ('THE ANALYSIS HAS COMPLETED SUCCESSFULLY' in text and
                'THE ANALYSIS HAS NOT BEEN COMPLETED' not in text and
                COMMON.diagnostic_pair_completed(os.path.dirname(path),
                    os.path.splitext(os.path.basename(path))[0]))


    def postyield_failed_safe_frame_decision(controller, probe, config):
        """Decide whether a failed softened trial has usable converged progress.

        The failed final frame is never accepted.  This gate only permits the
        generic failed-ODB remesh path to consume V82's last fully converged safe
        frame after the input already has an accepted local/global transition.
        """
        serial_cfg = dict((config or {}).get('v82_serial_controller', {}) or {})
        enabled = bool(serial_cfg.get(
            'postyield_failed_solver_safe_frame_remesh_enabled', False))
        minimum_factor = max(0.0, float(serial_cfg.get(
            'postyield_failed_solver_safe_frame_min_load_factor', 1.0e-6)))
        frames = list((probe or {}).get('frames', []) or [])
        selected_index = int((probe or {}).get('selected_safe_frame_index', -1))
        selected_row = (frames[selected_index]
                        if 0 <= selected_index < len(frames) else {})
        selected_factor = float(selected_row.get(
            'load_factor', selected_row.get('frame_time', 0.0)) or 0.0)
        waiting = set((controller or {}).get(
            'global_postyield_transition_waiting_groups', []) or [])
        exempt = set((controller or {}).get(
            'global_postyield_transition_exempt_groups', []) or [])
        # A target-complete PEEQ=0 AZ is an explicit elastic exemption.  It is
        # settled for global synchronization but must never be falsely softened.
        all_ready = not waiting or waiting.issubset(exempt)
        local_mode = str((config or {}).get(
            'postyield_material_mode', '')).strip().upper() == \
            'LOCAL_LINEAR_ELASTIC_AFTER_PEEQ_ONSET'
        local_applied = list((controller or {}).get(
            'local_postyield_applied_groups', []) or [])
        transition_applied = (bool(local_applied) if local_mode else
            bool((controller or {}).get('global_postyield_transition_requested', False)))
        controller_phase = (controller or {}).get('phase')
        probe_phase = (probe or {}).get('phase')
        postyield_phase = (
            controller_phase == probe_phase and
            (controller_phase in (PHASE_SERIAL_ALL, PHASE_SUPPORT) or
             (local_mode and controller_phase == PHASE_SERIAL_PRE)))
        checks = {
            'enabled': enabled,
            'postyield_serial_or_support_phase': postyield_phase,
            'accepted_material_transition_applied': transition_applied,
            'all_postyield_AZ_settled_or_local_policy': local_mode or all_ready,
            'selected_frame_exists': bool(selected_row),
            'selected_frame_is_not_initial': selected_index > 0,
            'selected_frame_is_safe': bool(selected_row.get('safe', False)),
            'selected_load_factor_is_positive': selected_factor >= minimum_factor,
        }
        allowed = all(checks.values())
        return {
            'format': 'V95_POSTYIELD_FAILED_SAFE_FRAME_REMESH_DECISION_1',
            'status': 'ALLOW_SAFE_FRAME_REMESH' if allowed else 'REJECT_FAILED_TRIAL',
            'allowed': bool(allowed),
            'policy': (
                'FAILED_FINAL_FRAME_REJECTED_LAST_FULLY_CONVERGED_SAFE_FRAME_ONLY'),
            'checks': checks,
            'local_postyield_applied_groups': local_applied,
            'global_postyield_transition_requested': bool((controller or {}).get(
                'global_postyield_transition_requested', False)),
            'selected_safe_frame_index': selected_index,
            'selected_safe_frame_time': (probe or {}).get(
                'selected_safe_frame_time'),
            'selected_safe_load_factor': selected_factor,
            'transition_waiting_groups': sorted(waiting),
            'transition_exempt_groups': sorted(exempt),
            'minimum_safe_load_factor': minimum_factor,
            'final_frame_index': (probe or {}).get('final_frame_index'),
            'overshoot_detected': bool((probe or {}).get(
                'overshoot_detected', False)),
            'failed_final_frame_committed': False,
            'failed_trial_geometry_committed': False,
            'safe_converged_frame_geometry_remesh_allowed': bool(allowed),
        }


    def accepted_serial_retry_base_handoff(stage_start_handoff, pretrial_state,
                                            work_dir, config=None):
        """Promote only the latest successful in-stage microstep into retry metadata.

        Geometry and Pbase remain the immutable stage start.  The accepted command
        lambda, exact monotonic Papplied support, solved lengths, and pretrial
        controller counters come from the last successfully completed job before
        the rejected job.  No failed ODB/geometry/PEEQ/thickness/pressure is read.
        """
        handoff = copy.deepcopy(stage_start_handoff or {})
        audit = {
            'format': 'V85_AUTOMATIC_RETRY_ACCEPTED_MICROSTEP_1',
            'used_latest_accepted_microstep': False,
            'source_job': None,
            'source_iteration': None,
            'stage_start_group_lambda': dict(handoff.get('group_lambda', {}) or {}),
            'failed_trial_state_used': False,
            'failed_trial_geometry_used': False,
            'failed_trial_pressure_used': False,
            'failed_trial_Pbase_used': False,
            'failed_trial_PEEQ_used': False,
            'failed_trial_thickness_used': False,
        }
        if not isinstance(pretrial_state, dict) or not os.path.isdir(work_dir):
            return handoff, audit
        try:
            rejected_iteration = int(pretrial_state.get('iteration', 0))
        except Exception:
            rejected_iteration = 0
        candidates = []
        for name in os.listdir(work_dir):
            match = re.match(r'^V60_STATE_(.+)\.json$', name)
            if not match:
                continue
            state_path = os.path.join(work_dir, name)
            try:
                state = read_json(state_path)
                iteration = int(state.get('iteration', 0))
                job = str(state.get('job') or match.group(1))
            except Exception:
                continue
            if iteration <= 0 or (rejected_iteration > 0 and
                                  iteration >= rejected_iteration):
                continue
            if state.get('v83_failed_trial_committed') is False:
                continue
            sta_path = os.path.join(work_dir, job + '.sta')
            measures_path = os.path.join(
                work_dir, 'V68_measures_iter_%03d.csv' % iteration)
            if (not sta_completed_successfully(sta_path) or
                    not os.path.isfile(measures_path)):
                continue
            if COMMON.strict_equivalent_lambda_acceptance(config):
                accepted_path = os.path.join(work_dir, 'SYNC_ACCEPTED_' + job + '.json')
                probe_path = os.path.join(work_dir, 'V82_PROBE_' + job + '.json')
                if not os.path.isfile(accepted_path) or not os.path.isfile(probe_path):
                    continue
                accepted_proof = read_json(accepted_path)
                accepted_probe = read_json(probe_path)
                if (accepted_proof.get('sync_accepted_state') is not True or
                        accepted_proof.get('job') != job or
                        accepted_probe.get('overshoot_detected', False)):
                    continue
                COMMON.assert_strict_safe_frame(accepted_probe, config, job)
            candidates.append((iteration, job, state_path, measures_path, state))
        if not candidates:
            # The first rejected job has no accepted in-stage predecessor.
            # Keep the stage-start physics, but retry its CURRENT attempt,
            # not the previous stage's trial plan retained in the handoff.
            controller = handoff.setdefault('v82_controller_state', {})
            pretrial_controller = pretrial_state.get('v82_controller_state', {}) or {}
            for key in ('trial_previous_lambda_by_region',
                        'trial_command_lambda_by_region'):
                controller[key] = copy.deepcopy(pretrial_controller.get(key, {}) or {})
            audit['retry_plan_source'] = 'CURRENT_PRETRIAL_NO_ACCEPTED_MICROSTEP'
            return handoff, audit
        iteration, job, state_path, measures_path, accepted_state = max(
            candidates, key=lambda row: row[0])
        accepted_lambdas = dict(accepted_state.get('group_lambda', {}) or {})
        accepted_applied = dict(
            accepted_state.get('applied_pressure_by_surface', {}) or {})
        if not accepted_lambdas or not accepted_applied:
            raise RuntimeError(
                'Latest accepted serial microstep is missing lambda or pressure: ' +
                state_path)
        accepted_lengths = {}
        with open(measures_path, 'r') as f:
            for row in csv.DictReader(f):
                set_name = str(row.get('set_name') or '').strip()
                value = row.get('last_boundary_length')
                if set_name and value not in (None, ''):
                    accepted_lengths[set_name] = float(value)
        required_lengths = set((accepted_state.get(
            'surface_length_set', {}) or {}).values())
        missing_lengths = sorted(required_lengths.difference(
            set(accepted_lengths.keys())))
        required_surfaces = set((accepted_state.get(
            'surface_group', {}) or {}).keys())
        missing_surfaces = sorted(required_surfaces.difference(
            set(accepted_applied.keys())))
        if missing_lengths or missing_surfaces:
            raise RuntimeError(
                'Latest accepted serial microstep snapshot is incomplete: '
                'lengths=%r surfaces=%r' % (missing_lengths, missing_surfaces))
        for surface, value in accepted_applied.items():
            if float(value) < -1.0e-14:
                raise RuntimeError(
                    'Latest accepted serial microstep has negative Papplied: '
                    '%s=%r' % (surface, value))
        pretrial_controller = copy.deepcopy(
            pretrial_state.get('v82_controller_state', {}) or {})
        previous_by_region = dict(pretrial_controller.get(
            'trial_previous_lambda_by_region', {}) or {})
        predecessor_lambda_reconciliations = {}
        for group, value in previous_by_region.items():
            if group not in accepted_lambdas:
                continue
            if abs(float(accepted_lambdas[group]) - float(value)) > 1.0e-12:
                # V60_STATE is written before the successful controller update.
                # Equivalent-lambda promotion performed by that update is therefore
                # authoritative only in the next trial's previous-lambda snapshot.
                # Reconcile bookkeeping lambda from that protected predecessor while
                # retaining pressure/length data from the last successful solve.
                predecessor_lambda_reconciliations[group] = {
                    'successful_state_preupdate_lambda': float(
                        accepted_lambdas[group]),
                    'authoritative_rejected_trial_predecessor_lambda': float(value),
                }
                accepted_lambdas[group] = float(value)
        handoff['group_lambda'] = accepted_lambdas
        handoff['v82_controller_state'] = pretrial_controller
        handoff['accepted_stage_applied_pressure_by_surface'] = accepted_applied
        handoff['accepted_stage_current_length_by_set'] = accepted_lengths
        handoff['accepted_stage_pressure_source_job'] = job
        handoff['accepted_stage_pressure_seed_policy'] = \
            'EXACT_ACCEPTED_APPLIED_PLUS_TARGET_FROM_ACCEPTED_LENGTHS'
        handoff['automatic_retry_accepted_microstep_source_state'] = \
            os.path.abspath(state_path)
        handoff['automatic_retry_accepted_microstep_source_measures'] = \
            os.path.abspath(measures_path)
        audit.update({
            'used_latest_accepted_microstep': True,
            'source_job': job,
            'source_iteration': iteration,
            'source_state': os.path.abspath(state_path),
            'source_state_sha256': sha256_file(state_path),
            'source_measures': os.path.abspath(measures_path),
            'source_measures_sha256': sha256_file(measures_path),
            'accepted_group_lambda': dict(accepted_lambdas),
            'accepted_applied_pressure_by_surface': dict(accepted_applied),
            'accepted_current_length_by_set': dict(accepted_lengths),
            'accepted_controller_success_count_by_region': dict(
                pretrial_controller.get('serial_success_count_by_region', {}) or {}),
            'predecessor_lambda_reconciliations':
                predecessor_lambda_reconciliations,
            'predecessor_lambda_source':
                'REJECTED_PRETRIAL_PROTECTED_PREVIOUS_LAMBDA_BY_REGION',
            'geometry_source': 'UNCHANGED_STAGE_START_INPUT',
            'Pbase_source': 'UNCHANGED_STAGE_START_HANDOFF',
            'pressure_seed_policy': handoff[
                'accepted_stage_pressure_seed_policy'],
        })
        return handoff, audit


    def check_handoff(handoff):
        supported = (
            'V60_JOB3_BASED_HANDOFF_1',
            'V48_MANUAL_REMESH_HANDOFF_GROUP_MEAN_PIECEWISE_4_TARGET_STRAIN_0P01',
            'V48_MANUAL_REMESH_HANDOFF_GROUP_MEAN_PIECEWISE_3',
            'V48_MANUAL_REMESH_HANDOFF_GROUP_MEAN_INCREMENTAL_2',
            'V48_MANUAL_REMESH_HANDOFF_GROUP_MEAN_1',
            'V48_MANUAL_REMESH_HANDOFF_1',
            'V47_MANUAL_REMESH_HANDOFF_GROUP_MEAN_1',
            'V45_MANUAL_REMESH_HANDOFF_1',
        )
        if handoff.get('format') not in supported:
            raise RuntimeError('Unsupported V48_HANDOFF format: ' + repr(handoff.get('format')))
        for key in ['original_L0_by_set', 'group_lambda', 'p_ref_by_surface', 'base_pressure_by_surface']:
            if not handoff.get(key):
                raise RuntimeError('V48_HANDOFF.json is missing required non-empty field: ' + key)
        required_controls = ['AZ_%02d' % i for i in range(1, 16)] + ['PEDI_01', 'PEDI_02', 'TOP']
        lambdas = handoff.get('group_lambda', {})
        for group in required_controls:
            if group not in lambdas:
                raise RuntimeError('V48_HANDOFF independent control lambda is missing: ' + group)


    def helper_path(package_dir, name):
        return require_file(os.path.join(package_dir, name), 'package helper ' + name)


    def parallel_all_az_mode(config):
        controller = dict((config or {}).get('v82_serial_controller', {}) or {})
        return str(controller.get('serial_loading_mode', '')).strip().upper() == \
            'ALL_AZ_INDEPENDENT_FEEDBACK'


    def rejected_stale_serial_support_replan_handoff(stage_start_handoff, reason,
                                                      source_stage=None):
        """Reject a stale serial trial after the accepted phase became SUPPORT.

        The accepted handoff is authoritative.  Geometry, Pbase, PEEQ, thickness,
        and group lambda are preserved exactly.  Only stale trial/retry cursor
        metadata is cleared so the next stage is planned by SUPPORT_FINISH.
        """
        handoff = copy.deepcopy(stage_start_handoff or {})
        state = copy.deepcopy(handoff.get('v82_controller_state', {}) or {})
        if state.get('phase') != PHASE_SUPPORT:
            raise RuntimeError(
                'Support replan requested outside SUPPORT_FINISH: ' +
                str(state.get('phase')))
        cleared = {
            'serial_retry_pending': False,
            'serial_retry_active_group': None,
            'serial_retry_reason': None,
            'serial_retry_source_stage': None,
            'serial_retry_count_current': 0,
            'serial_continue_same_active': False,
            'serial_continue_active_group': None,
            'trial_active_group': None,
            'trial_active_groups': [],
            'trial_command_lambda': None,
            'trial_previous_lambda': None,
            'trial_command_lambda_by_region': {},
            'trial_previous_lambda_by_region': {},
            'resume_trial_on_next_stage': False,
            'last_transition_reason':
                'STALE_SERIAL_TRIAL_REJECTED_REPLAN_SUPPORT_FINISH',
        }
        state.update(cleared)
        handoff['v82_controller_state'] = state
        audit = {
            'format': 'V97_ACCEPTED_SUPPORT_REPLAN_1',
            'reason': str(reason),
            'source_stage': source_stage,
            'accepted_phase': PHASE_SUPPORT,
            'failed_trial_committed': False,
            'geometry_preserved': True,
            'Pbase_preserved': True,
            'PEEQ_preserved': True,
            'thickness_preserved': True,
            'lambda_preserved': True,
            'serial_retry_created': False,
            'next_planner_phase': PHASE_SUPPORT,
            'cleared_controller_fields': sorted(cleared.keys()),
        }
        return handoff, audit


    def main():
        package_dir = os.path.dirname(os.path.abspath(__file__))
        model_dir = package_dir
        config_path = require_file(os.path.join(model_dir, CONFIG_NAME), 'V58_CONFIG.json')
        job3_path = require_file(os.path.join(model_dir, JOB3_BASE), 'immutable Job-3.inp')
        initial_input = require_file(os.path.join(model_dir, STAGE_INPUT), 'starting Job-3new.inp')
        initial_handoff = require_file(os.path.join(model_dir, HANDOFF), 'starting V48_HANDOFF.json')

        config = read_json(config_path)
        handoff0 = read_json(initial_handoff)
        check_handoff(handoff0)
        abaqus = str(config.get('abaqus_command', 'abaqus'))
        target_instance = infer_instance(initial_input)

        root = unique_dir(os.path.join(
            model_dir, config.get('master_work_dir', 'v69_strict_last_converged_stage_chain_full_auto_run')))
        os.makedirs(root)
        durable_state_dir = os.path.join(root, 'continuation_states')
        os.makedirs(durable_state_dir)
        log_path = os.path.join(root, 'V69_MASTER_COMMANDS.log')

        master_work_dir = str(config.get('master_work_dir', 'chain'))
        serial_root = serial_root_for_chain(root, master_work_dir)
        serial_index = 0
        serial_started = False
        stage_map_path = os.path.join(root, 'V82_STAGE_DIRECTORY_MAP.csv')
        with open(stage_map_path, 'w') as f:
            writer = csv.writer(f)
            writer.writerow([
                'global_stage', 'storage_class', 'serial_index', 'phase',
                'predicted_active_group', 'serial_retry_count', 'stage_directory'
            ])

        write_json(os.path.join(root, 'V69_CONFIG_USED.json'), config)
        write_text(os.path.join(root, 'V69_VERSION.txt'), VERSION + '\n')
        durable_copy(job3_path, os.path.join(root, 'IMMUTABLE_Job-3.inp'), 'immutable Job-3')
        durable_copy(initial_input, os.path.join(root, 'START_Job-3new.inp'), 'initial Job-3new')
        durable_copy(initial_handoff, os.path.join(root, 'START_V48_HANDOFF.json'), 'initial handoff')

        history_path = os.path.join(root, 'V69_AUTO_REMESH_HISTORY.csv')
        with open(history_path, 'w') as f:
            writer = csv.writer(f)
            writer.writerow([
                'stage', 'status', 'feedback_work', 'failed_job', 'old_elements',
                'new_elements', 'refined_parents', 'yielded_AZ_element_fraction',
                'plastic_started', 'cumulative_PEEQ', 'next_input'
            ])

        serial_retry_history_path = os.path.join(root, 'V83_SERIAL_RETRY_HISTORY.csv')
        with open(serial_retry_history_path, 'w') as f:
            writer = csv.writer(f)
            writer.writerow([
                'rejected_global_stage', 'serial_index', 'active_group', 'reason',
                'retry_count', 'previous_increment', 'retry_increment',
                'same_start_input', 'same_start_handoff', 'rejected_stage_directory'
            ])

        current_input = initial_input
        current_handoff = initial_handoff
        resume_provenance_path = os.path.join(model_dir, RESUME_PROVENANCE)
        resume_provenance = None
        if os.path.isfile(resume_provenance_path):
            resume_provenance = read_json(resume_provenance_path)
            resume_format = resume_provenance.get('format')
            supported_resume_formats = (
                'V85_EXPLICIT_ACCEPTED_SERIAL_RESUME_1',
                'V85_ACCEPTED_CONTROLLED_REMESH_RESUME_1',
            )
            if resume_format not in supported_resume_formats:
                raise RuntimeError('Unsupported V85 resume provenance format')
            if resume_provenance.get('resume_input_sha256') != sha256_file(initial_input):
                raise RuntimeError('V85 resume input hash does not match provenance')
            if resume_provenance.get('resume_handoff_sha256') != sha256_file(initial_handoff):
                raise RuntimeError('V85 resume handoff hash does not match provenance')
            current_lineage = {
                'source_type': (
                    'ACCEPTED_CONTROLLED_REMESH_RESUME'
                    if resume_format == 'V85_ACCEPTED_CONTROLLED_REMESH_RESUME_1'
                    else 'EXPLICIT_ACCEPTED_SERIAL_RESUME'),
                'source_stage': resume_provenance.get('source_global_stage'),
                'source_failed_job': resume_provenance.get('rejected_job'),
                'source_failed_odb': resume_provenance.get('rejected_odb'),
                'source_step': resume_provenance.get('source_step'),
                'source_frame_index': resume_provenance.get('source_frame_index'),
                'source_frame_time': resume_provenance.get('source_frame_time'),
                'source_input': os.path.abspath(initial_input),
                'source_input_sha256': sha256_file(initial_input),
                'resume_provenance': os.path.abspath(resume_provenance_path),
                'resume_source_stage_directory': resume_provenance.get('source_stage_directory'),
                'resume_same_accepted_start': True,
            }
        else:
            current_lineage = {
                'source_type': 'INITIAL_MODEL_FOLDER_JOB3NEW',
                'source_stage': None,
                'source_failed_job': None,
                'source_failed_odb': None,
                'source_step': None,
                'source_frame_index': None,
                'source_frame_time': None,
                'source_input': os.path.abspath(initial_input),
                'source_input_sha256': sha256_file(initial_input),
            }
        max_stages = int(config.get('max_remesh_stages', 12))
        refine_factor = int(config.get('refine_factor', 2))
        auto_thickness = bool(config.get('automatic_thickness_update', True))
        strict_thickness = bool(config.get('strict_thickness_update', False))

        print('=' * 78)
        print('V69 STRICT LAST-CONVERGED STAGE CHAIN FULL AUTO START')
        print('Model folder:', model_dir)
        print('Immutable Job-3:', job3_path)
        print('Starting Job-3new:', initial_input)
        print('Starting handoff:', initial_handoff)
        print('Target instance:', target_instance)
        print('New run root:', root)
        print("Stage 0 alone may use the model-folder Job-3new.inp. Stage 1+ must use the immediately preceding failed stage's selected last-converged ODB frame remeshed into a new stress-free input. Job-3.inp is never used as a geometry source.")
        print('Material before transition: ' + (
            'linear Elastic plus original Plastic tables.'
            if config.get('initial_constitutive_model') == 'LINEAR_ELASTIC'
            else 'original sixth-order hyperelastic plus original Plastic tables.'))
        print('PEEQ onset enabled; configured softening factors: CW=0.36, cuticle=0.45.')
        print('Stages follow accepted numerical remesh and common material-transition lineage.')
        print('=' * 78)

        for stage_index in range(max_stages + 1):
            stage_handoff_for_layout = read_json(current_handoff)
            stage_dir, serial_descriptor = resolve_stage_directory(
                root, serial_root, stage_index, serial_index,
                stage_handoff_for_layout, config)
            if serial_descriptor is not None:
                if not os.path.isdir(serial_root):
                    os.makedirs(serial_root)
                if not serial_started:
                    serial_started = True
                    write_json(os.path.join(serial_root, 'SERIAL_START_STATE.json'), {
                        'format': 'V82_2_SERIAL_START_STATE_1',
                        'serial_started': True,
                        'source_global_stage': current_lineage.get('source_stage'),
                        'first_serial_global_stage': stage_index,
                        'phase': serial_descriptor.get('phase'),
                        'first_active_group': serial_descriptor.get('active_group'),
                        'serial_index': serial_index,
                        'chain_root': os.path.abspath(root),
                        'serial_root': os.path.abspath(serial_root),
                        'source_input': os.path.abspath(current_input),
                        'source_handoff': os.path.abspath(current_handoff),
                        'geometry_lineage': dict(current_lineage),
                    })
                    write_text(os.path.join(root, 'V82_SERIAL_ROOT.txt'),
                               os.path.abspath(serial_root) + '\n')
                storage_class = 'SERIAL_AZ'
                this_serial_index = serial_index
                serial_index += 1
            else:
                storage_class = 'CHAIN'
                this_serial_index = ''
            os.makedirs(stage_dir)
            with open(stage_map_path, 'a') as f:
                writer = csv.writer(f)
                writer.writerow([
                    stage_index, storage_class, this_serial_index,
                    serial_descriptor.get('phase') if serial_descriptor else
                        stage_handoff_for_layout.get('v82_controller_state', {}).get('phase', ''),
                    serial_descriptor.get('active_group') if serial_descriptor else '',
                    serial_descriptor.get('retry_count', 0) if serial_descriptor else 0,
                    os.path.abspath(stage_dir),
                ])
            if serial_descriptor is not None:
                write_json(os.path.join(stage_dir, 'V82_SERIAL_STAGE_DESCRIPTOR.json'), {
                    'format': 'V82_2_SERIAL_STAGE_DESCRIPTOR_1',
                    'global_stage_index': stage_index,
                    'serial_index': this_serial_index,
                    'phase': serial_descriptor.get('phase'),
                    'predicted_active_group': serial_descriptor.get('active_group'),
                    'mode': serial_descriptor.get('mode'),
                    'retry_pending': serial_descriptor.get('retry_pending', False),
                    'retry_count': serial_descriptor.get('retry_count', 0),
                    'retry_reason': serial_descriptor.get('retry_reason'),
                    'stage_directory': os.path.abspath(stage_dir),
                    'chain_root': os.path.abspath(root),
                    'serial_root': os.path.abspath(serial_root),
                    'source_input': os.path.abspath(current_input),
                    'source_handoff': os.path.abspath(current_handoff),
                    'geometry_lineage': dict(current_lineage),
                })
            copy_helpers(package_dir, stage_dir)

            # Strict geometry lineage: only stage 0 may read the original model-folder
            # Job-3new.inp. Every later stage must come from the immediately preceding
            # failed stage's selected last-converged ODB frame after coordinate reset/remesh.
            if stage_index == 0:
                if os.path.abspath(current_input) != os.path.abspath(initial_input):
                    raise RuntimeError('Stage 0 geometry source is not the original Job-3new.inp')
                if current_lineage.get('source_type') not in (
                        'INITIAL_MODEL_FOLDER_JOB3NEW',
                        'EXPLICIT_ACCEPTED_SERIAL_RESUME',
                        'ACCEPTED_CONTROLLED_REMESH_RESUME'):
                    raise RuntimeError('Stage 0 lineage type is invalid: ' + repr(current_lineage))
            else:
                source_type = current_lineage.get('source_type')
                if source_type == 'PREVIOUS_STAGE_LAST_CONVERGED_REMESH':
                    if int(current_lineage.get('source_stage', -999)) != stage_index - 1:
                        raise RuntimeError(
                            'Stage %d lineage does not point to immediately preceding accepted/remeshed stage: %r' % (
                                stage_index, current_lineage))
                elif source_type in (
                        'SERIAL_RETRY_SAME_START',
                        'ACCEPTED_PHASE_REPLAN_SAME_START'):
                    if int(current_lineage.get('retry_parent_stage', -999)) != stage_index - 1:
                        raise RuntimeError(
                            'Stage %d serial retry lineage does not point to the immediately preceding rejected trial: %r' % (
                                stage_index, current_lineage))
                    expected_hash = current_lineage.get('source_input_sha256')
                    if expected_hash and sha256_file(current_input) != expected_hash:
                        raise RuntimeError('Stage %d serial retry changed the accepted start input' % stage_index)
                else:
                    raise RuntimeError(
                        'Stage %d is forbidden from using an unapproved geometry lineage: %r' % (
                            stage_index, current_lineage))
                if (os.path.abspath(current_input) == os.path.abspath(initial_input) and
                        source_type not in (
                            'SERIAL_RETRY_SAME_START',
                            'ACCEPTED_PHASE_REPLAN_SAME_START')):
                    raise RuntimeError(
                        'Stage %d attempted to fall back to the model-folder Job-3new.inp' % stage_index)

            stage_input_path = os.path.join(stage_dir, STAGE_INPUT)
            durable_copy(current_input, stage_input_path,
                         'stage %d continuation input' % stage_index)
            if not same_file_content(current_input, stage_input_path):
                raise RuntimeError('Stage %d input copy hash mismatch' % stage_index)

            durable_copy(job3_path, os.path.join(stage_dir, JOB3_BASE),
                         'stage %d immutable Job-3' % stage_index)
            stage_handoff = read_json(current_handoff)
            stage_handoff['target_instance'] = target_instance
            stage_handoff['v69_stage_geometry_lineage'] = dict(current_lineage)
            write_json(os.path.join(stage_dir, HANDOFF), stage_handoff)
            shutil.copy2(config_path, os.path.join(stage_dir, CONFIG_NAME))

            stage_lineage = dict(current_lineage)
            stage_lineage.update({
                'stage_index': stage_index,
                'canonical_stage_filename': os.path.abspath(stage_input_path),
                'canonical_stage_sha256': sha256_file(stage_input_path),
                'immutable_job3_geometry_role': 'FORBIDDEN',
                'immutable_job3_allowed_roles': [
                    'original_L0', 'materials', 'plastic_reference', 'thickness_reference'],
            })
            write_json(os.path.join(stage_dir, 'V69_STAGE_INPUT_LINEAGE.json'), stage_lineage)

            print('\n' + '=' * 78)
            print('V69 FULLY AUTOMATIC STAGE', stage_index)
            print('ACTUAL geometry source:', current_input)
            print('Geometry source type  :', current_lineage.get('source_type'))
            if stage_index > 0:
                print('Parent failed job     :', current_lineage.get('source_failed_job'))
                print('Parent selected frame : step={0}, frame={1}, time={2}'.format(
                    current_lineage.get('source_step'),
                    current_lineage.get('source_frame_index'),
                    current_lineage.get('source_frame_time')))
            print('Canonical stage alias :', stage_input_path)
            print('Storage class         :', storage_class)
            if serial_descriptor is not None:
                print('Serial index          :', this_serial_index)
                print('Serial active AZ      :', serial_descriptor.get('active_group'))
                print('Serial mode           :', serial_descriptor.get('mode'))
                print('Serial retry count    :', serial_descriptor.get('retry_count', 0))
            print('NOTE: the name Job-3new.inp inside a stage is only an alias for the source above.')
            print('=' * 78)

            runner = helper_path(stage_dir, 'V58_FEEDBACK.py')
            rc = run(abaqus + ' python ' + q(runner) + ' stage', stage_dir, log_path)
            status_path = os.path.join(stage_dir, STAGE_STATUS)
            if rc not in (0, 2, 3, 4) or not os.path.exists(status_path):
                detail_path = os.path.join(stage_dir, 'V60_RUNNER_ERROR.txt')
                detail = read_text(detail_path) if os.path.exists(detail_path) else '<no runner error file>'
                raise RuntimeError(
                    'Stage runner failed at stage %d, rc=%s\n%s' % (stage_index, rc, detail))
            status = read_json(status_path)
            diagnostic_failure = os.path.join(
                str(status.get('work_dir') or os.path.join(stage_dir, 'rf')),
                'DIAGNOSTIC_FAILURE.json')
            if os.path.isfile(diagnostic_failure):
                raise RuntimeError('Diagnostic analysis failed; no state acceptance or remesh: ' +
                                   diagnostic_failure)
            pair_recovery = None
            if (config.get('diagnostic_element_history_enabled', False) and
                    status.get('status') == 'failed' and status.get('failed_job')):
                failed_work = str(status.get('work_dir') or os.path.join(stage_dir, 'rf'))
                pair_path = os.path.join(failed_work, 'DIAGNOSTIC_' + str(status['failed_job']) + '.json')
                if os.path.isfile(pair_path) and read_json(pair_path).get('status') != 'COMPLETE':
                    pair_recovery = accepted_diagnostic_recovery(
                        failed_work, str(status['failed_job']), config)
                    if pair_recovery:
                        status = dict(status)
                        status.update({'status': 'controlled_remesh',
                                       'failed_job': pair_recovery['selected_job'],
                                       'failed_input': pair_recovery['selected_input'],
                                       'failed_odb': pair_recovery['selected_odb'],
                                       'current_state': pair_recovery['selected_state'],
                                       'pretrial_state': pair_recovery['selected_state'],
                                       'v82_overshoot_detected': False,
                                       'diagnostic_pair_recovery': pair_recovery})
                        write_json(os.path.join(stage_dir, 'DIAGNOSTIC_RECOVERY_STATUS.json'), status)
                        print('PAIRED RECOVERY: remesh prior accepted ' + pair_recovery['selected_job'])
            precomputed_probe_output = None
            postyield_safe_frame_decision = None

            if serial_descriptor is not None:
                actual_state_path = status.get('current_state')
                actual_state = None
                pretrial_state_path = status.get('pretrial_state')
                actual_pretrial_state = None
                actual_controller = {}
                actual_active = None
                actual_phase = None
                if actual_state_path and os.path.isfile(actual_state_path):
                    actual_state = read_json(actual_state_path)
                if pretrial_state_path and os.path.isfile(pretrial_state_path):
                    actual_pretrial_state = read_json(pretrial_state_path)
                elif actual_state is not None:
                    actual_pretrial_state = actual_state
                if actual_pretrial_state is not None:
                    actual_controller = actual_pretrial_state.get(
                        'v82_controller_state', {}) or {}
                    actual_active = (actual_controller.get('trial_active_group') or
                                     actual_controller.get('last_active_group'))
                    actual_phase = actual_controller.get('phase')
                serial_folder_audit = {
                    'format': 'V82_2_SERIAL_FOLDER_ACTIVE_GROUP_AUDIT_1',
                    'status': 'PASS',
                    'global_stage_index': stage_index,
                    'serial_index': this_serial_index,
                    'predicted_phase': serial_descriptor.get('phase'),
                    'actual_phase': actual_phase,
                    'predicted_active_group': serial_descriptor.get('active_group'),
                    'actual_active_group': actual_active,
                    'stage_directory': os.path.abspath(stage_dir),
                    'runner_status': status.get('status'),
                    'parallel_all_az_mode': parallel_all_az_mode(config),
                }
                if actual_active and actual_active != serial_descriptor.get('active_group'):
                    if parallel_all_az_mode(config):
                        # V86 loads every unfinished AZ_02..AZ_15 in the same job.
                        # The legacy single-AZ label is only a folder/remesh cursor,
                        # so cursor changes cannot invalidate a parallel trial.
                        serial_folder_audit['status'] = 'PASS'
                        serial_folder_audit['bookkeeping_cursor_mismatch_allowed'] = True
                        serial_folder_audit['actual_pressure_active_groups_source'] = \
                            'v82_controller_state.trial_active_groups'
                    else:
                        serial_folder_audit['status'] = 'FAIL'
                        write_json(os.path.join(stage_dir, 'V82_SERIAL_FOLDER_AUDIT.json'),
                                   serial_folder_audit)
                        raise RuntimeError(
                            'Serial folder active-group mismatch: predicted=%s actual=%s stage=%s' % (
                                serial_descriptor.get('active_group'), actual_active, stage_dir))
                write_json(os.path.join(stage_dir, 'V82_SERIAL_FOLDER_AUDIT.json'),
                           serial_folder_audit)

            # V83 serial rejection policy: an Abaqus failure or an equivalent-lambda
            # overshoot in SERIAL phases is not a remesh handoff.  Reject the whole
            # trial and retry from the exact same accepted serial start state with a
            # smaller lambda increment.  Failed geometry/Pbase/PEEQ/thickness/lambda
            # are never committed.
            serial_reject_reason = None
            if serial_descriptor is not None:
                if status.get('status') == 'failed':
                    # After an accepted local/global material transition, use
                    # only the pretrial applied-material history for this gate.
                    # Probe the failed ODB before applying the legacy V83
                    # whole-trial rejection.  A nonzero, fully converged safe
                    # frame may be accepted and remeshed; the failed final frame
                    # remains forbidden.
                    failed_input_candidate = status.get('failed_input')
                    failed_job_candidate = str(status.get('failed_job') or '')
                    failed_odb_candidate = status.get('failed_odb')
                    failed_state_candidate = status.get('current_state')
                    if (failed_job_candidate and failed_input_candidate and
                            os.path.isfile(failed_input_candidate) and
                            failed_odb_candidate and
                            os.path.isfile(failed_odb_candidate) and
                            failed_state_candidate and
                            os.path.isfile(failed_state_candidate)):
                        failed_work_candidate = os.path.dirname(
                            os.path.abspath(failed_input_candidate))
                        precomputed_probe_output = os.path.join(
                            failed_work_candidate,
                            'V82_PROBE_%s.json' % failed_job_candidate)
                        probe_script = helper_path(package_dir, 'V58_REMESH.py')
                        probe_cmd = (
                            abaqus + ' python ' + q(probe_script) + ' probe ' +
                            q(failed_job_candidate) + ' ' +
                            q(failed_input_candidate) + ' ' +
                            q(failed_state_candidate) + ' ' +
                            q(precomputed_probe_output) + ' ' +
                            q(os.path.join(failed_work_candidate, CONFIG_NAME)))
                        if run(probe_cmd, failed_work_candidate, log_path) == 0 and \
                                os.path.isfile(precomputed_probe_output):
                            failed_probe = read_json(precomputed_probe_output)
                            postyield_safe_frame_decision = \
                                postyield_failed_safe_frame_decision(
                                    actual_controller, failed_probe, config)
                            postyield_safe_frame_decision.update({
                                'stage_index': stage_index,
                                'serial_index': this_serial_index,
                                'failed_job': failed_job_candidate,
                                'failed_odb': os.path.abspath(
                                    failed_odb_candidate),
                                'probe': os.path.abspath(
                                    precomputed_probe_output),
                            })
                            write_json(os.path.join(
                                stage_dir,
                                'V95_POSTYIELD_FAILED_SAFE_FRAME_DECISION.json'),
                                postyield_safe_frame_decision)
                    if (postyield_safe_frame_decision is not None and
                            postyield_safe_frame_decision.get('allowed', False)):
                        print('V95 POSTYIELD FAILED TRIAL: SAFE FRAME PROMOTED')
                        print('  failed final frame commit: NONE')
                        print('  selected safe frame: {0} at trial factor {1:.8e}'.format(
                            postyield_safe_frame_decision.get(
                                'selected_safe_frame_index'),
                            float(postyield_safe_frame_decision.get(
                                'selected_safe_load_factor', 0.0))))
                        print('  next action: accepted safe-frame remesh')
                    else:
                        serial_reject_reason = 'ABAQUS_ANALYSIS_FAILURE'
                elif status.get('status') == 'serial_trial_rejected':
                    serial_reject_reason = 'EQUIVALENT_LAMBDA_OVERSHOOT'
                elif (status.get('status') == 'controlled_remesh' and
                      bool(status.get('v82_overshoot_detected', False))):
                    serial_reject_reason = 'EQUIVALENT_LAMBDA_OVERSHOOT'
            if serial_reject_reason is not None:
                # The runner's actual controller cursor is authoritative.  In
                # parallel mode the legacy folder descriptor can legitimately lag
                # after an accepted/remeshed cursor advance.
                active_group = actual_active or serial_descriptor.get('active_group')
                retry_base_handoff, accepted_retry_audit = \
                    accepted_serial_retry_base_handoff(
                        stage_handoff, actual_pretrial_state,
                        str(status.get('work_dir') or stage_dir), config)
                retry_base_phase = (retry_base_handoff.get(
                    'v82_controller_state', {}) or {}).get('phase')
                if retry_base_phase == PHASE_SUPPORT:
                    support_handoff, support_audit = \
                        rejected_stale_serial_support_replan_handoff(
                            retry_base_handoff, serial_reject_reason,
                            source_stage=stage_index)
                    durable_support_handoff = os.path.join(
                        durable_state_dir,
                        'V97_SUPPORT_REPLAN_HANDOFF_G%03d.json' % stage_index)
                    write_json(durable_support_handoff, support_handoff)
                    support_audit.update({
                        'rejected_stage_directory': os.path.abspath(stage_dir),
                        'same_start_input': os.path.abspath(current_input),
                        'same_start_input_sha256': sha256_file(current_input),
                        'stage_start_handoff': os.path.abspath(current_handoff),
                        'support_replan_handoff': os.path.abspath(
                            durable_support_handoff),
                        'runner_status': status.get('status'),
                        'rejected_job': status.get('failed_job'),
                        'rejected_odb': status.get('failed_odb'),
                        'accepted_microstep_snapshot': accepted_retry_audit,
                    })
                    write_json(os.path.join(
                        stage_dir, 'V97_STALE_SERIAL_SUPPORT_REPLAN.json'),
                        support_audit)
                    print('V97 STALE SERIAL TRIAL REJECTED: REPLAN SUPPORT_FINISH')
                    print('  accepted phase      : ' + str(retry_base_phase))
                    print('  failed trial commit : NONE')
                    print('  serial retry created: False')
                    print('  same accepted start : True')
                    current_handoff = durable_support_handoff
                    current_lineage = {
                        'source_type': 'ACCEPTED_PHASE_REPLAN_SAME_START',
                        'source_stage': current_lineage.get('source_stage'),
                        'retry_parent_stage': stage_index,
                        'retry_active_group': None,
                        'retry_count': 0,
                        'retry_reason': serial_reject_reason,
                        'source_input': os.path.abspath(current_input),
                        'source_input_sha256': sha256_file(current_input),
                        'source_handoff': os.path.abspath(current_handoff),
                        'source_failed_job': None,
                        'source_failed_odb': None,
                        'source_step': None,
                        'source_frame_index': None,
                        'source_frame_time': None,
                        'failed_trial_committed': False,
                        'accepted_microstep_source_job':
                            accepted_retry_audit.get('source_job'),
                        'accepted_microstep_preserved': bool(
                            accepted_retry_audit.get(
                                'used_latest_accepted_microstep', False)),
                        'accepted_controller_phase': PHASE_SUPPORT,
                    }
                    continue
                retry_handoff, retry_audit = rejected_serial_retry_handoff(
                    retry_base_handoff, active_group, serial_reject_reason,
                    config, source_stage=stage_index,
                    selection_group_lambdas=retry_base_handoff.get('group_lambda'),
                    rejection_probe=(actual_state or {}).get('v82_probe', {}))
                serial_relaxation = dict(retry_audit.get(
                    'serial_retry_local_pbase_relaxation', {}) or {})
                if bool(serial_relaxation.get('terminal_block', False)):
                    blocked_report = dict(serial_relaxation)
                    blocked_report.update({
                        'format': 'V89_SERIAL_FRAME0_OVERSHOOT_BLOCKED_1',
                        'status': 'blocked',
                        'stage_index': stage_index,
                        'serial_index': this_serial_index,
                        'active_group': active_group,
                        'rejected_stage_directory': os.path.abspath(stage_dir),
                        'accepted_start_input': os.path.abspath(current_input),
                        'accepted_start_handoff': os.path.abspath(current_handoff),
                        'failed_geometry_committed': False,
                        'failed_Pbase_committed': False,
                        'failed_PEEQ_committed': False,
                        'failed_thickness_committed': False,
                        'failed_lambda_committed': False,
                        'operator_action': (
                            'Review the reported active AZ and estimated additional '
                            'bounded Pbase reduction; no automatic relaxation beyond '
                            'the configured event limit was applied.'),
                    })
                    blocked_path = os.path.join(
                        stage_dir, 'V89_SERIAL_FRAME0_OVERSHOOT_BLOCKED.json')
                    write_json(blocked_path, blocked_report)
                    print('V89 TERMINAL FRAME-0 EQUIVALENT-LAMBDA BLOCK')
                    print('  active AZ                 : ' + str(active_group))
                    print('  frame-0 equivalent lambda : {0:.8e}'.format(float(
                        blocked_report.get('frame0_equivalent_lambda', 0.0))))
                    print('  configured upper limit    : {0:.8e}'.format(float(
                        blocked_report.get('equivalent_lambda_upper_limit', 0.0))))
                    print('  excess                    : {0:.8e} ({1:.3f}% of upper)'.format(
                        float(blocked_report.get('equivalent_lambda_excess', 0.0)),
                        float(blocked_report.get(
                            'equivalent_lambda_excess_percent_of_upper', 0.0))))
                    print('  affected pressure surfaces: ' + repr(
                        blocked_report.get('affected_surfaces', [])))
                    print('  current accepted Pbase    : ' + repr(
                        blocked_report.get('current_Pbase_by_surface', {})))
                    print('  first-order additional reduction estimate: {0:.3f}%'.format(
                        100.0 * float(blocked_report.get(
                            'estimated_additional_pbase_reduction_fraction', 0.0))))
                    print('  estimated extra {0:.3f}% events: {1}'.format(
                        100.0 * float(blocked_report.get('fraction', 0.0)),
                        int(blocked_report.get(
                            'estimated_additional_relaxation_events', 0))))
                    print('  automatic additional relaxation: NONE')
                    print('  report: ' + blocked_path)
                    write_json(os.path.join(root, 'V69_FINAL_RESULT.json'), {
                        'status': 'blocked',
                        'reason': 'FRAME0_EQUIVALENT_LAMBDA_ABOVE_HARD_LIMIT',
                        'stage': stage_index,
                        'serial_index': this_serial_index,
                        'active_group': active_group,
                        'blocked_report': os.path.abspath(blocked_path),
                        'accepted_start_input': os.path.abspath(current_input),
                        'accepted_start_handoff': os.path.abspath(current_handoff),
                        'accepted_state_preserved': True,
                        'automatic_additional_relaxation_applied': False,
                        'master_root': os.path.abspath(root),
                    })
                    write_text(os.path.join(root, 'V69_FINAL_RESULT.txt'),
                               'V69 BLOCKED\nreason=FRAME0_EQUIVALENT_LAMBDA_ABOVE_HARD_LIMIT\n'
                               'active_group=%s\nreport=%s\n' % (
                                   active_group, os.path.abspath(blocked_path)))
                    raise RuntimeError(
                        'Frame-0 equivalent lambda remains above the hard upper '
                        'limit after the configured bounded Pbase relaxation events; '
                        'inspect ' + blocked_path)
                retry_count = int(retry_audit.get('retry_count', 0))
                durable_retry_handoff = os.path.join(
                    durable_state_dir,
                    'V83_SERIAL_RETRY_HANDOFF_G%03d_R%02d.json' % (stage_index, retry_count))
                write_json(durable_retry_handoff, retry_handoff)
                retry_audit.update({
                    'rejected_stage_directory': os.path.abspath(stage_dir),
                    'same_start_input': os.path.abspath(current_input),
                    'same_start_input_sha256': sha256_file(current_input),
                    'stage_start_handoff': os.path.abspath(current_handoff),
                    'retry_handoff': os.path.abspath(durable_retry_handoff),
                    'runner_status': status.get('status'),
                    'rejected_job': status.get('failed_job'),
                    'rejected_odb': status.get('failed_odb'),
                    'no_report_failed_state': True,
                    'no_remesh': True,
                    'no_Pbase_promotion': True,
                    'bounded_accepted_Pbase_memory_relaxation_applied': bool(
                        (retry_audit.get(
                            'serial_retry_local_pbase_relaxation', {}) or {}).get(
                                'applied', False)),
                    'no_PEEQ_commit': True,
                    'no_thickness_update': True,
                    'no_lambda_commit': True,
                    'accepted_microstep_snapshot': accepted_retry_audit,
                })
                write_json(os.path.join(stage_dir, 'V83_SERIAL_TRIAL_REJECTED.json'),
                           retry_audit)
                with open(serial_retry_history_path, 'a') as f:
                    writer = csv.writer(f)
                    writer.writerow([
                        stage_index, this_serial_index, active_group,
                        serial_reject_reason, retry_count,
                        retry_audit.get('previous_increment'),
                        retry_audit.get('retry_increment'),
                        os.path.abspath(current_input),
                        os.path.abspath(current_handoff),
                        os.path.abspath(stage_dir),
                    ])
                print('V84 SERIAL TRIAL REJECTED: ' + serial_reject_reason)
                print('  active AZ          : ' + str(active_group))
                print('  accepted successes kept: {0} / {1}'.format(
                    int(retry_audit.get('serial_batch_success_count', 0)),
                    int(retry_audit.get('serial_batch_required_successes', 1))))
                print('  same start input   : ' + os.path.abspath(current_input))
                print('  accepted source job: ' + str(
                    accepted_retry_audit.get('source_job')))
                print('  accepted lambda kept: ' + str(
                    accepted_retry_audit.get('used_latest_accepted_microstep')))
                print('  failed Pbase/lambda/PEEQ/thickness commit: NONE')
                print('  bounded accepted Pbase relaxation: ' + str(
                    serial_relaxation.get('applied', False)))
                if serial_relaxation.get('applied', False):
                    print('  relaxed accepted Pbase rows: ' + repr(
                        serial_relaxation.get('rows', {})))
                print('  retry increment    : {0:.8e} -> {1:.8e}'.format(
                    float(retry_audit.get('previous_increment', 0.0)),
                    float(retry_audit.get('retry_increment', 0.0))))
                print('  same accepted start: True')
                current_handoff = durable_retry_handoff
                current_lineage = {
                    'source_type': 'SERIAL_RETRY_SAME_START',
                    'source_stage': current_lineage.get('source_stage'),
                    'retry_parent_stage': stage_index,
                    'retry_active_group': active_group,
                    'retry_count': retry_count,
                    'retry_reason': serial_reject_reason,
                    'source_input': os.path.abspath(current_input),
                    'source_input_sha256': sha256_file(current_input),
                    'source_handoff': os.path.abspath(current_handoff),
                    'source_failed_job': None,
                    'source_failed_odb': None,
                    'source_step': None,
                    'source_frame_index': None,
                    'source_frame_time': None,
                    'failed_trial_committed': False,
                    'accepted_microstep_source_job':
                        accepted_retry_audit.get('source_job'),
                    'accepted_microstep_preserved': bool(
                        accepted_retry_audit.get(
                            'used_latest_accepted_microstep', False)),
                }
                continue

            if status.get('status') == 'success':
                # Collect the final accepted analysis artifacts in one stable
                # location.  This does not alter the accepted state or controller.
                final_root = os.path.join(root, 'FINAL')
                if not os.path.isdir(final_root):
                    os.makedirs(final_root)
                final_odb_src = status.get('final_odb')
                final_inp_src = status.get('final_input')
                final_state_src = status.get('current_state')
                final_work_dir = status.get('work_dir')
                if (not final_state_src and final_work_dir):
                    candidate = os.path.join(
                        final_work_dir, 'V60_CURRENT_STATE.json')
                    if os.path.isfile(candidate):
                        final_state_src = candidate
                final_controller_src = (
                    os.path.join(final_work_dir, 'V82_FINAL_CONTROLLER_STATE.json')
                    if final_work_dir else None)
                final_status_src = (
                    os.path.join(os.path.dirname(final_work_dir),
                                 'V60_STAGE_STATUS.json')
                    if final_work_dir else None)
                final_odb_dst = None
                final_inp_dst = None
                final_state_dst = None
                if final_odb_src and os.path.isfile(final_odb_src):
                    final_odb_dst = os.path.join(final_root, 'FINAL_ANALYSIS.odb')
                    durable_copy(final_odb_src, final_odb_dst, 'final analysis ODB')
                if final_inp_src and os.path.isfile(final_inp_src):
                    final_inp_dst = os.path.join(final_root, 'FINAL_ANALYSIS.inp')
                    durable_copy(final_inp_src, final_inp_dst, 'final analysis input')
                if final_state_src and os.path.isfile(final_state_src):
                    final_state_dst = os.path.join(final_root, 'FINAL_STATE.json')
                    durable_copy(final_state_src, final_state_dst, 'final analysis state')
                final_controller_dst = None
                if final_controller_src and os.path.isfile(final_controller_src):
                    final_controller_dst = os.path.join(
                        final_root, 'FINAL_CONTROLLER_STATE.json')
                    durable_copy(final_controller_src, final_controller_dst,
                                 'final controller state')
                final_status_dst = None
                if final_status_src and os.path.isfile(final_status_src):
                    final_status_dst = os.path.join(final_root, 'FINAL_STATUS.json')
                    durable_copy(final_status_src, final_status_dst,
                                 'final stage status')
                final_handoff_dst = os.path.join(final_root, 'FINAL_HANDOFF.json')
                durable_copy(current_handoff, final_handoff_dst, 'final accepted handoff')
                write_text(os.path.join(final_root, 'README_FINAL.txt'),
                           'Open FINAL_ANALYSIS.odb to inspect the final accepted deformation.\n'
                           'FINAL_STATE/FINAL_CONTROLLER_STATE/FINAL_STATUS are the authoritative completed state.\n'
                           'FINAL_HANDOFF preserves the preceding accepted remesh-lineage handoff.\n'
                           'Softening condition: PEEQ onset policy; CW0.36/CUT0.45 '
                           + str(config.get('postyield_softened_constitutive_model')) +
                           ' only when transition eligibility is met.\n'
                           'Accepted stage directory map records the numerical and material-transition lineage.\n')
                result = {
                    'status': 'SUCCESS',
                    'stage': stage_index,
                    'target_instance': target_instance,
                    'final_odb': status.get('final_odb'),
                    'final_input': status.get('final_input'),
                    'immutable_job3': job3_path,
                    'master_root': root,
                    'fresh_start_only': True,
                    'serial_root': os.path.abspath(serial_root) if serial_started else None,
                    'stage_directory_map': os.path.abspath(stage_map_path),
                    'elastic_preload_root': None,
                    'plastic_round_robin_root': None,
                    'final_collection_root': os.path.abspath(final_root),
                    'final_collected_odb': os.path.abspath(final_odb_dst) if final_odb_dst else None,
                    'final_collected_input': os.path.abspath(final_inp_dst) if final_inp_dst else None,
                    'final_collected_state': os.path.abspath(final_state_dst) if final_state_dst else None,
                    'final_collected_controller': os.path.abspath(final_controller_dst) if final_controller_dst else None,
                    'final_collected_status': os.path.abspath(final_status_dst) if final_status_dst else None,
                    'final_collected_handoff': os.path.abspath(final_handoff_dst),
                }
                write_json(os.path.join(root, 'V69_FINAL_RESULT.json'), result)
                write_text(os.path.join(root, 'V69_FINAL_RESULT.txt'),
                           'V69 COMPLETE\nfinal_stage=%d\nfinal_odb=%s\n' % (
                               stage_index, status.get('final_odb')))
                print('V69 completed a successful target-lambda job using the strict last-converged stage chain.')
                print('Final ODB:', status.get('final_odb'))
                return 0

            if status.get('status') == 'max_iter_not_converged':
                raise RuntimeError('Stage reached MAX_ITER without satisfying the existing target conditions: ' + repr(status))
            if status.get('status') not in ('failed', 'controlled_remesh'):
                raise RuntimeError('Unexpected stage status: ' + repr(status))
            if stage_index >= max_stages:
                raise RuntimeError('Maximum remesh stage count was reached')

            work_dir = require_file(status.get('failed_input'), 'handoff source input')
            work_dir = os.path.dirname(work_dir)
            failed_job = str(status['failed_job'])
            failed_input = require_file(status['failed_input'], 'handoff source input')
            require_file(status.get('failed_odb'), 'handoff source ODB')
            controlled_transition = status.get('status') == 'controlled_remesh'

            # V82: inspect every available ODB frame before handoff so an excessive
            # equivalent-lambda overshoot selects the last safe frame. Controlled
            # transition jobs already have this file; failed jobs are probed here.
            probe_state = (pair_recovery['selected_state'] if pair_recovery else
                           os.path.join(work_dir, 'V60_CURRENT_STATE.json'))
            if os.path.isfile(probe_state):
                probe_script = helper_path(package_dir, 'V58_REMESH.py')
                probe_output = os.path.join(work_dir, 'V82_PROBE_%s.json' % failed_job)
                if not (precomputed_probe_output and
                        os.path.abspath(precomputed_probe_output) ==
                        os.path.abspath(probe_output) and
                        os.path.isfile(probe_output)):
                    probe_cmd = (abaqus + ' python ' + q(probe_script) + ' probe ' + q(failed_job) +
                                 ' ' + q(failed_input) + ' ' + q(probe_state) +
                                 ' ' + q(probe_output) + ' ' + q(os.path.join(work_dir, CONFIG_NAME)))
                    if run(probe_cmd, work_dir, log_path) != 0:
                        raise RuntimeError('V82 failed-job frame probe failed in ' + work_dir)

            # 1) Last-converged/safe frame, accepted embedded-base history, local PEEQ,
            #    Job-3-based Plastic tables and Job-3-based thickness.
            report_script = helper_path(package_dir, 'V58_REMESH.py')
            report_cmd = (
                abaqus + ' python ' + q(report_script) + ' report_failed ' + q(failed_job) +
                ' ' + q(os.path.join(work_dir, JOB3_BASE)) +
                ' ' + q(os.path.join(work_dir, HANDOFF)) +
                ' ' + q(os.path.join(work_dir, CONFIG_NAME)))
            if run(report_cmd, work_dir, log_path) != 0:
                raise RuntimeError('Job-3-based failed-state report failed in ' + work_dir)
            next_handoff = require_file(os.path.join(work_dir, HANDOFF), 'updated failed-state handoff')
            if (postyield_safe_frame_decision is not None and
                    postyield_safe_frame_decision.get('allowed', False)):
                verified_handoff = read_json(next_handoff)
                fractional_audit = dict(verified_handoff.get(
                    'postyield_failed_safe_frame_fractional_lambda_acceptance',
                    {}) or {})
                if not fractional_audit.get('applied', False):
                    raise RuntimeError(
                        'Postyield safe-frame report did not fractionally accept '
                        'command lambda; refusing remesh: ' + repr(
                            fractional_audit))
            old_handoff = require_file(os.path.join(os.path.dirname(work_dir), HANDOFF), 'stage-start handoff')
            pbase_audit_json = os.path.join(work_dir, 'V77_PBASE_HANDOFF_AUDIT.json')
            pbase_audit_script = helper_path(package_dir, 'V58_REMESH.py')
            pbase_audit_cmd = (
                abaqus + ' python ' + q(pbase_audit_script) + ' pbase_audit ' + q(old_handoff) +
                ' ' + q(failed_input) + ' ' + q(next_handoff) + ' ' + q(pbase_audit_json))
            if run(pbase_audit_cmd, work_dir, log_path) != 0:
                raise RuntimeError('Pbase handoff arithmetic audit failed; inspect ' + pbase_audit_json)
            plastic_table_csv = require_file(
                os.path.join(work_dir, 'V60_MATERIAL_TRANSFER.csv'),
                'no-plastic material-transfer table CSV')
            decision_path = require_file(
                os.path.join(work_dir, 'V60_PEEQ_DECISION.json'), 'AZ PEEQ decision')

            # 2) Reset all SAX1 reference coordinates to the last converged shape and
            #    locally refine hotspot/high-stretch parents.
            raw_base = os.path.join(work_dir, 'V69_REMESH_RAW_S%03d' % (stage_index + 1))
            remesh_script = helper_path(package_dir, 'V58_REMESH.py')
            remesh_cmd = (
                abaqus + ' python ' + q(remesh_script) + ' remesh ' + q(failed_job) +
                ' ' + q(failed_input) + ' ' + q(raw_base) +
                ' %d RESET_ONLY %s' % (refine_factor, q(target_instance)))
            if run(remesh_cmd, work_dir, log_path) != 0:
                raise RuntimeError('Automatic SAX1 reference-reset remesh failed in ' + work_dir)
            raw_input = require_file(raw_base + '.inp', 'automatic remesh output')

            # 3) Split/validate the 15 local sections and cloned material lineages,
            #    then apply exact local Plastic tables created from immutable Job-3.
            split_input = os.path.join(
                work_dir, 'Job-3new_AUTO_S%03d_LOCAL_SECTIONS.inp' % (stage_index + 1))
            split_audit = os.path.join(work_dir, 'V80_LOCAL_SECTION_AUDIT_S%03d.json' % (stage_index + 1))
            split_script = helper_path(package_dir, 'V58_REMESH.py')
            split_cmd = (
                abaqus + ' python ' + q(split_script) + ' local_section ' + q(raw_input) +
                ' ' + q(os.path.join(work_dir, JOB3_BASE)) + ' ' + q(split_input) +
                ' ' + q(split_audit) + ' ' + q(os.path.join(work_dir, CONFIG_NAME)))
            if run(split_cmd, work_dir, log_path) != 0:
                raise RuntimeError('V81 local section/material validation/split failed')
            require_file(split_input, 'local-section continuation input')

            audit_old_input = os.path.join(work_dir, 'V80_FAILED_INPUT_SPLIT_FOR_AUDIT_S%03d.inp' % (stage_index + 1))
            audit_old_json = os.path.join(work_dir, 'V80_FAILED_INPUT_SPLIT_FOR_AUDIT_S%03d.json' % (stage_index + 1))
            audit_old_cmd = (
                abaqus + ' python ' + q(split_script) + ' local_section ' + q(failed_input) +
                ' ' + q(os.path.join(work_dir, JOB3_BASE)) + ' ' + q(audit_old_input) +
                ' ' + q(audit_old_json) + ' ' + q(os.path.join(work_dir, CONFIG_NAME)))
            if run(audit_old_cmd, work_dir, log_path) != 0:
                raise RuntimeError('V81 failed-input local lineage audit failed')

            plastic_input = os.path.join(
                work_dir, 'Job-3new_AUTO_S%03d_MATERIALS.inp' % (stage_index + 1))
            apply_plastic_script = helper_path(package_dir, 'V58_REMESH.py')
            apply_plastic_cmd = (
                abaqus + ' python ' + q(apply_plastic_script) + ' apply_plastic' +
                ' ' + q(split_input) + ' ' + q(plastic_table_csv) + ' ' + q(plastic_input))
            if run(apply_plastic_cmd, work_dir, log_path) != 0:
                raise RuntimeError('Material-preservation check failed')
            require_file(plastic_input, 'material-preserved continuation input')

            # 4) Apply Job-3-based layer/section thickness.
            ready_input = os.path.join(
                work_dir, 'Job-3new_AUTO_S%03d.inp' % (stage_index + 1))
            if auto_thickness:
                thickness_csv = require_file(
                    os.path.join(work_dir, 'V60_JOB3_BASED_THICKNESS.csv'),
                    'Job-3-based thickness CSV')
                thickness_script = helper_path(package_dir, 'V58_REMESH.py')
                strict_arg = ' STRICT' if strict_thickness else ''
                thickness_cmd = (
                    abaqus + ' python ' + q(thickness_script) + ' apply_thickness' +
                    ' ' + q(plastic_input) + ' ' + q(thickness_csv) +
                    ' ' + q(ready_input) + strict_arg)
                if run(thickness_cmd, work_dir, log_path) != 0:
                    raise RuntimeError('Job-3-based thickness application failed')
            else:
                durable_copy(plastic_input, ready_input, 'no-thickness continuation input')
            require_file(ready_input, 'fully prepared continuation input')

            # 5) Verify names and exact boundary lengths survived the direct remesh.
            audit_json = os.path.join(work_dir, 'V77_FAILED_FRAME_TO_NEXT_STAGE_START_LENGTH_AUDIT.json')
            audit_script = helper_path(package_dir, 'V58_REMESH.py')
            audit_cmd = (
                abaqus + ' python ' + q(audit_script) + ' audit_remesh' +
                ' ' + q(audit_old_input) + ' ' + q(ready_input) +
                ' ' + q(os.path.join(work_dir, 'V48_GROUP_LENGTH_LAST_CONVERGED.csv')) +
                ' ' + q(audit_json) + ' ' + q(raw_base + '_REMESH_MAP.json'))
            if run(audit_cmd, work_dir, log_path) != 0:
                raise RuntimeError('Remesh transfer audit failed; inspect ' + audit_json)
            # The Abaqus Python launcher can return zero even when the child script
            # exits nonzero.  Treat the durable audit JSON as authoritative.
            require_file(audit_json, 'remesh transfer audit JSON')
            audit_result = read_json(audit_json)
            if str(audit_result.get('status', '')).upper() != 'PASS':
                raise RuntimeError(
                    'Remesh transfer audit status is not PASS; inspect ' +
                    audit_json + ': ' + repr(audit_result.get('errors', [])))

            remesh_result = parse_result_file(raw_base + '_REMESH_RESULT.txt')
            decision = read_json(decision_path)
            with open(history_path, 'a') as f:
                writer = csv.writer(f)
                writer.writerow([
                    stage_index, 'REMESHED', work_dir, failed_job,
                    remesh_result.get('old_element_count', ''),
                    remesh_result.get('new_element_count', ''),
                    remesh_result.get('refined_parent_count', ''),
                    decision.get('yielded_element_fraction', ''),
                    decision.get('plastic_started_after', ''),
                    decision.get('cumulative_peeq_after', ''),
                    ready_input,
                ])

            # 6) Copy the next input/handoff to a durable master-root location before
            #    creating the next stage. No stage depends on nested run_feedback paths.
            durable_input = os.path.join(
                durable_state_dir, 'Job-3new_AFTER_REMESH_S%03d.inp' % (stage_index + 1))
            durable_handoff = os.path.join(
                durable_state_dir, 'V48_HANDOFF_AFTER_REMESH_S%03d.json' % (stage_index + 1))
            durable_copy(ready_input, durable_input, 'next-stage continuation input')
            durable_copy(next_handoff, durable_handoff, 'next-stage handoff')
            remesh_lineage = {
                'source_type': 'PREVIOUS_STAGE_LAST_CONVERGED_REMESH',
                'source_stage': stage_index,
                'source_failed_job': failed_job,
                'source_failed_odb': os.path.abspath(status.get('failed_odb')),
                'source_step': remesh_result.get('source_step'),
                'source_frame_index': remesh_result.get('source_frame_index'),
                'source_frame_time': remesh_result.get('source_frame_time'),
                'source_failed_input': os.path.abspath(failed_input),
                'source_remesh_raw_input': os.path.abspath(raw_input),
                'source_ready_input': os.path.abspath(ready_input),
                'source_input': os.path.abspath(durable_input),
                'source_input_sha256': sha256_file(durable_input),
                'transfer_audit': os.path.abspath(audit_json),
                'postyield_failed_solver_safe_frame_remesh': bool(
                    postyield_safe_frame_decision and
                    postyield_safe_frame_decision.get('allowed', False)),
                'postyield_safe_frame_decision': (
                    os.path.abspath(os.path.join(
                        stage_dir,
                        'V95_POSTYIELD_FAILED_SAFE_FRAME_DECISION.json'))
                    if postyield_safe_frame_decision else None),
                'failed_final_frame_committed': False,
            }
            write_json(os.path.join(
                durable_state_dir, 'STATE_S%03d.json' % (stage_index + 1)), {
                    'source_work_dir': os.path.abspath(work_dir),
                    'source_failed_job': failed_job,
                    'source_ready_input': os.path.abspath(ready_input),
                    'durable_input': os.path.abspath(durable_input),
                    'durable_handoff': os.path.abspath(durable_handoff),
                    'next_stage_index': stage_index + 1,
                    'geometry_lineage': remesh_lineage,
                })

            current_input = durable_input
            current_handoff = durable_handoff
            current_lineage = remesh_lineage

        raise RuntimeError('V69 ended without success')


    if __name__ == '__main__':
        try:
            sys.exit(main() or 0)
        except Exception:
            text = traceback.format_exc()
            print(text)
            try:
                package_dir = os.path.dirname(os.path.abspath(__file__))
                write_text(os.path.join(package_dir, MASTER_ERROR), text)
            except Exception:
                pass
            sys.exit(1)

else:
    raise SystemExit('Unknown V58 subcommand: ' + _v58_command)
