# -*- coding: utf-8 -*-
"""V58 shared policy, INP/ODB I/O and remesh implementation.

This is ordinary readable source. Each legacy responsibility is isolated in a
factory closure so its original globals cannot collide with another component.
"""
from __future__ import print_function

def gui_compatible_input(text):
    """Use the SAME CAE-readable deck for the solver, not a display-only copy."""
    import re
    result = []
    dynamic = field = 0
    for line in text.splitlines(True):
        header = line.strip().upper()
        if header.startswith('*DYNAMIC,'):
            if not re.search(r'APPLICATION\s*=\s*QUASI-STATIC', header):
                raise RuntimeError('GUI normalization supports QUASI-STATIC only')
            # QUASI-STATIC already defaults to IMPACT=NO. CAE 2023 rejects the
            # redundant explicit option and otherwise drops the whole step.
            if 'IMPACT' in header and not re.search(r'IMPACT\s*=\s*NO(?:,|$)', header):
                raise RuntimeError('Refuse changing a nondefault impact setting')
            line = re.sub(r',\s*IMPACT\s*=\s*NO\b', '', line, flags=re.I)
            dynamic += 1
        if header.startswith('*OUTPUT,') and re.search(r'\bFIELD\b', header):
            if not re.search(r'VARIABLE\s*=\s*PRESELECT', header):
                # Explicit regional requests (OXH U/RF) are separate from the
                # one global PRESELECT request. Preserve their header and data.
                if not re.match(r'^\*OUTPUT\s*,\s*FIELD\s*$', header):
                    raise RuntimeError('Unexpected explicit field output options')
                result.append(line)
                continue
            if not (re.search(r'NUMBER\s+INTERVAL\s*=\s*20(?:,|$)',header)
                    and re.search(r'TIME\s+MARKS\s*=\s*NO(?:,|$)',header)
                    or re.search(r'FREQUENCY\s*=\s*1(?:,|$)',header)):
                raise RuntimeError('Unexpected field output frequency')
            line = '*Output, field, variable=PRESELECT, frequency=1\n'
            field += 1
        result.append(line)
    if dynamic != 1 or field != 1:
        raise RuntimeError('Expected one Dynamic step and one PRESELECT field output request')
    return ''.join(result)

def record_gui_solver_input(folder, job):
    import os, json, hashlib
    path = os.path.abspath(os.path.join(folder, job + '.inp'))
    with open(path, 'rb') as stream:
        raw = stream.read()
    with open(os.path.join(folder, 'V58_CONFIG.json'), 'r') as stream:
        material_config = json.load(stream)
    expected_softened = None
    if local_postyield_enabled(material_config):
        state_path = os.path.join(folder, 'V48_STATE_' + job + '.json')
        if not os.path.isfile(state_path):
            state_path = os.path.join(folder, 'V60_STATE_' + job + '.json')
        with open(state_path, 'r') as stream:
            pretrial = json.load(stream).get('v82_controller_state', {})
        if local_postyield_pending_groups(pretrial, material_config):
            raise RuntimeError('Pending regional material transfer before submission: ' + path)
        expected_softened = pretrial.get('local_postyield_applied_groups', [])
    material_role = 'MAIN_ELASTIC' if material_config.get('diagnostic_peeq_enabled', False) else 'SOURCE_EP'
    ep_audit = assert_linear_ep_input(
        raw, material_config, expected_softened, label=path, role=material_role)
    if gui_compatible_input(raw).replace('\r\n','\n') != raw.replace('\r\n','\n'):
        raise RuntimeError('Solver deck is not GUI compatible: ' + path)
    row = {'status':'PASS', 'job':job, 'input':path,
           'input_sha256_before_solve':hashlib.sha256(raw).hexdigest(),
           'expected_odb':os.path.splitext(path)[0]+'.odb',
           'policy':'SAME_GUI_READABLE_INPUT_IS_SUBMITTED_TO_SOLVER',
           'impact':'QUASI-STATIC_DEFAULT_NO', 'field_output':'EVERY_INCREMENT',
           'zero_pressure_discovery_rows_preserved':True}
    if ep_audit is not None:
        row['linear_ep_material_audit'] = ep_audit
    with open(os.path.join(folder,'GUI_INPUT_'+job+'.json'),'w') as stream:
        json.dump(row,stream,indent=2,sort_keys=True)
    print('GUI INPUT SUBMISSION: '+path+' SHA256='+row['input_sha256_before_solve'])
    return row

class _Namespace(object):
    pass

def local_postyield_enabled(config):
    return (config or {}).get('postyield_material_mode') == 'LOCAL_LINEAR_ELASTIC_AFTER_PEEQ_ONSET'

def local_postyield_pending_groups(state, config):
    """Accepted set readiness minus material changes actually installed in an INP."""
    if not local_postyield_enabled(config):
        return []
    groups = set((config.get('v82_serial_controller', {}) or {}).get('plastic_groups', []))
    ready = set(g for g, started in (state.get('plastic_started_by_region', {}) or {}).items()
                if started and g in groups)
    applied = set(state.get('local_postyield_applied_groups', []) or [])
    if not applied.issubset(ready):
        raise RuntimeError('Applied regional softening has no accepted PEEQ history')
    return sorted(ready - applied)

def assert_linear_ep_input(text, config, expected_softened_groups=None, label='input',
                           role='SOURCE_EP'):
    """Audit immutable EP, actual elastic, or diagnostic EP material roles."""
    import math
    import re
    if str((config or {}).get('postyield_material_mode', '')).upper() == 'LINEAR_ELASTIC_NO_PLASTIC':
        if expected_softened_groups:
            raise RuntimeError('Pure elastic input has softened-region history: ' + label)
        return assert_linear_elastic_input(text, config, label)
    if role not in ('SOURCE_EP', 'MAIN_ELASTIC', 'DIAGNOSTIC_EP'):
        raise RuntimeError('Unknown material input role: ' + str(role))
    if str((config or {}).get('initial_constitutive_model', '')).upper() != 'LINEAR_ELASTIC':
        return None
    control = (config or {}).get('v82_serial_controller', {}) or {}
    groups = set('AZ_%02d' % i for i in range(1, 16))
    ratios = config.get('postyield_modulus_ratio_by_source_material', {}) or {}
    if (not local_postyield_enabled(config) or
            config.get('postyield_softened_constitutive_model') != 'LINEAR_ELASTIC' or
            control.get('peeq_control_role') != 'ONSET_DETECTION_ONLY' or
            control.get('global_postyield_sync_enabled') or
            set(control.get('plastic_groups', [])) != groups or
            abs(float(config.get('peeq_tolerance', 0)) - 1.0e-2) > 1.0e-15 or
            abs(float(config.get('yielded_az_element_fraction_threshold', 0)) - 0.5) > 1.0e-12 or
            abs(float(config.get('postyield_linear_elastic_poisson_ratio', 0)) - 0.49) > 1.0e-12 or
            abs(float(ratios.get('cell_wall', 0)) - 0.36) > 1.0e-12 or
            abs(float(ratios.get('cuticle', 0)) - 0.45) > 1.0e-12):
        raise RuntimeError('Linear EP configuration mismatch: ' + label)
    blocks = LOCAL_SECTION.keyword_blocks(text.splitlines())
    if any(block[3]['__keyword__'] == '*HYPERELASTIC' for block in blocks):
        raise RuntimeError('Linear EP contains Hyperelastic: ' + label)
    if role == 'MAIN_ELASTIC' and any(
            block[3]['__keyword__'] == '*PLASTIC' for block in blocks):
        raise RuntimeError('Actual main input contains Plastic: ' + label)
    materials = LOCAL_SECTION.parse_material_database(text)[0]
    if not materials or len(materials) != sum(
            block[3]['__keyword__'] == '*MATERIAL' for block in blocks):
        raise RuntimeError('Missing or duplicate linear EP materials: ' + label)
    expected = {'MATERIAL3': 60.0, 'CELLWALL': 15.48,
                'CELLWALLNOPLA': 15.48, 'CUTICLE': 61.50, 'CUTICLENOPLIA': 61.50}
    soft = {'CELLWALL': 5.5728, 'CUTICLE': 27.675}
    assigned_materials = set()
    for block in blocks:
        if block[3]['__keyword__'] != '*SHELL SECTION':
            continue
        if block[3].get('material'):
            assigned_materials.add(str(block[3]['material']).strip().upper())
        if 'composite' in block[3]:
            for row in block[4]:
                fields = [value.strip() for value in row.split(',')]
                if len(fields) >= 3 and fields[0] and not fields[0].startswith('**'):
                    assigned_materials.add(fields[2].upper())
    audit, region_states, region_sources, element_pairs = {}, {}, {}, {}
    for name, material in sorted(materials.items()):
        element_match = re.match(r'^V119_AZ(\d{2})_E(\d+)_L(\d+)_(CELLWALL|CUTICLE)$', name.upper())
        if element_match and (role != 'DIAGNOSTIC_EP' or not config.get('diagnostic_element_history_enabled', False)):
            raise RuntimeError('Diagnostic element material escaped into structural input: ' + name)
        match = re.match(r'^V81_AZ(\d{2})_(.*)$', name.upper())
        group = 'AZ_' + match.group(1) if match else None
        source = re.sub(r'[^A-Z0-9]', '', match.group(2) if match else name.upper())
        if element_match:
            group = 'AZ_' + element_match.group(1)
            source = element_match.group(4)
        laws = LOCAL_SECTION.keyword_blocks(material['lines'])
        elastic = [block for block in laws if block[3]['__keyword__'] == '*ELASTIC']
        plastic = [block for block in laws if block[3]['__keyword__'] == '*PLASTIC']
        if source not in expected or len(elastic) != 1 or len(plastic) > 1:
            raise RuntimeError('Unexpected linear EP material definition: ' + name)
        attrs, rows = elastic[0][3], elastic[0][4]
        rows = [row for row in rows if row.strip() and not row.lstrip().startswith('**')]
        if (set(attrs).difference(('__keyword__', 'type')) or
                str(attrs.get('type', 'ISOTROPIC')).upper() != 'ISOTROPIC' or len(rows) != 1):
            raise RuntimeError('Expected one isotropic Elastic row: ' + name)
        values = [float(v.strip().replace('D', 'E').replace('d', 'e'))
                  for v in rows[0].split(',') if v.strip()]
        if len(values) != 2 or any(math.isnan(v) or math.isinf(v) for v in values):
            raise RuntimeError('Invalid linear EP Elastic row: ' + name)
        is_soft = bool(group in groups and source in soft and
                       abs(values[0] - soft[source]) <= 1.0e-9)
        target = soft[source] if is_soft else expected[source]
        if role == 'MAIN_ELASTIC':
            wants_plastic = False
        elif (role == 'DIAGNOSTIC_EP' and not element_match and source in soft and
              name.upper() not in assigned_materials):
            # Unassigned original materials may retain the immutable table;
            # only the exact AZ clones carry the diagnostic state.
            wants_plastic = bool(plastic)
        else:
            wants_plastic = source in soft and not is_soft
        if (abs(values[0] - target) > 1.0e-9 or abs(values[1] - 0.49) > 1.0e-12 or
                bool(plastic) != wants_plastic):
            raise RuntimeError('Linear EP E/nu/Plastic mismatch: ' + name + ' in ' + label)
        if group:
            if group not in groups or source not in soft:
                raise RuntimeError('Unexpected AZ linear EP clone: ' + name)
            if element_match:
                if is_soft or name.upper() not in assigned_materials:
                    raise RuntimeError('Unexpected softened/unassigned diagnostic element clone')
                key = (group, element_match.group(2))
                element_pairs.setdefault(key, []).append((element_match.group(3), source))
            else:
                region_states.setdefault(group, []).append(is_soft)
                region_sources.setdefault(group, set()).add(source)
        audit[name] = {'E_MPa': values[0], 'nu': values[1],
                       'plastic': bool(plastic), 'softened': is_soft}
    if role in ('MAIN_ELASTIC', 'DIAGNOSTIC_EP') and set(region_states) != groups:
        raise RuntimeError('Material role requires all 15 AZ layer pairs: ' + label)
    for group, states in region_states.items():
        if (len(states) != 2 or states[0] != states[1] or
                region_sources[group] != set(soft)):
            raise RuntimeError('AZ layers changed inconsistently: ' + group)
    softened = set(group for group, states in region_states.items() if states[0])
    for key, pairs in element_pairs.items():
        if sorted(pairs) != [('1', 'CELLWALL'), ('2', 'CUTICLE')] or key[0] in softened:
            raise RuntimeError('Diagnostic element layer pair changed: ' + repr(key))
    if expected_softened_groups is not None and softened != set(expected_softened_groups):
        raise RuntimeError('Linear EP material state differs from handoff: ' + label)
    return {'status': 'PASS', 'role': role, 'materials': audit, 'softened_groups': sorted(softened),
            'AZ01_softened': 'AZ_01' in softened}

def strict_equivalent_lambda_acceptance(config):
    """Strict runs never exempt passive AZs or relax accepted pressure memory."""
    config = config or {}
    enabled = bool(config.get('strict_equivalent_lambda_acceptance', False))
    if enabled:
        sync = config.get('synchronized_az_loading', {}) or {}
        control = config.get('v82_serial_controller', {}) or {}
        if (sync.get('accepted_pressure_plateau_passive_exception', False) or
                control.get('overshoot_rejection_trial_advanced_groups_only', False) or
                control.get('serial_overshoot_local_pbase_relaxation_enabled', False) or
                control.get('support_overshoot_local_pbase_relaxation_enabled', False) or
                not control.get('promote_equivalent_lambda_into_command_lambda', False)):
            raise RuntimeError('Strict acceptance conflicts with an exemption or Pbase relaxation')
    return enabled


def assert_strict_safe_frame(probe, config, label='selected frame'):
    """Require an explicitly safe, finite all-AZ frame before accepting geometry."""
    import math
    if not strict_equivalent_lambda_acceptance(config):
        return None
    control = config.get('v82_serial_controller', {}) or {}
    upper = float(control.get('equivalent_lambda_acceptance_upper_limit', 1.0))
    upper += max(0.0, float(control.get('equivalent_lambda_acceptance_epsilon', 0.0)))
    frames = list((probe or {}).get('frames', []) or [])
    index = int((probe or {}).get('selected_safe_frame_index', -1))
    if index < 0 or index >= len(frames) or frames[index].get('safe') is not True:
        raise RuntimeError('STRICT_NO_ACCEPTABLE_FRAME: ' + label)
    values = frames[index].get('equivalent_lambda_by_AZ', {}) or {}
    for number in range(1, 16):
        group = 'AZ_%02d' % number
        value = float(values.get(group, float('nan')))
        if math.isnan(value) or math.isinf(value) or value < 0.0 or value > upper + 1.0e-12:
            raise RuntimeError('STRICT_UNSAFE_FRAME: %s %s=%r upper=%r' %
                               (label, group, value, upper))
    return {'frame_index': index, 'effective_upper': upper}


def assert_strict_frame_files(job, config):
    """Match the safe probe frame to the exact report/remesh selection."""
    import json
    import os
    if not strict_equivalent_lambda_acceptance(config):
        return None
    folder = os.path.dirname(os.path.abspath(job))
    name = os.path.basename(job)
    with open(os.path.join(folder, 'V82_PROBE_' + name + '.json'), 'r') as stream:
        probe = json.load(stream)
    audit = assert_strict_safe_frame(probe, config, name)
    with open(os.path.join(folder, 'V82_FRAME_SELECTION.json'), 'r') as stream:
        selection = json.load(stream)
    if (str(probe.get('job', '')).upper() != name.upper() or
            str(selection.get('job', '')).upper() != name.upper() or
            int(selection.get('frame_index', -1)) != audit['frame_index'] or
            selection.get('step_name') != probe.get('step_name')):
        raise RuntimeError('STRICT_FRAME_SELECTION_MISMATCH: ' + name)
    return audit

def no_plastic_material_model(config):
    return str((config or {}).get('postyield_material_mode', '')).strip().upper() in (
        'ORIGINAL_HYPERELASTIC_NO_PLASTIC', 'LINEAR_ELASTIC_NO_PLASTIC')


def assert_linear_elastic_input(text, config, label='input'):
    """Keep the pure comparison Elastic-only, without diagnostic or softening state."""
    import math, re
    if str((config or {}).get('postyield_material_mode', '')).upper() != 'LINEAR_ELASTIC_NO_PLASTIC':
        return None
    control = (config or {}).get('v82_serial_controller', {}) or {}
    if (str(control.get('peeq_control_role', '')).upper() != 'DISABLED' or
            control.get('global_postyield_sync_enabled') or
            config.get('diagnostic_peeq_enabled') or config.get('diagnostic_element_history_enabled') or
            str(config.get('postyield_softened_constitutive_model', '')).upper() != 'LINEAR_ELASTIC'):
        raise RuntimeError('Pure elastic comparison requires diagnostic PEEQ and softening disabled: ' + label)
    blocks = LOCAL_SECTION.keyword_blocks(text.splitlines())
    if any(block[3]['__keyword__'] in ('*HYPERELASTIC', '*PLASTIC') for block in blocks):
        raise RuntimeError('Pure elastic input contains Hyperelastic or Plastic: ' + label)
    materials = LOCAL_SECTION.parse_material_database(text)[0]
    if not materials or len(materials) != sum(block[3]['__keyword__'] == '*MATERIAL' for block in blocks):
        raise RuntimeError('Missing or duplicate pure elastic materials: ' + label)
    expected = {'MATERIAL3': 60.0, 'CELLWALL': 15.48,
                'CELLWALLNOPLA': 15.48, 'CUTICLE': 61.50, 'CUTICLENOPLIA': 61.50}
    audit = {}
    for name, material in sorted(materials.items()):
        source = re.sub(r'[^A-Z0-9]', '', re.sub(r'^V81_AZ\d{2}_', '', name.upper()))
        elastic = [block for block in LOCAL_SECTION.keyword_blocks(material['lines'])
                   if block[3]['__keyword__'] == '*ELASTIC']
        if source not in expected or len(elastic) != 1:
            raise RuntimeError('Unexpected pure elastic material: ' + name)
        attrs, rows = elastic[0][3], elastic[0][4]
        rows = [row for row in rows if row.strip() and not row.lstrip().startswith('**')]
        if (set(attrs).difference(('__keyword__', 'type')) or
                str(attrs.get('type', 'ISOTROPIC')).upper() != 'ISOTROPIC' or len(rows) != 1):
            raise RuntimeError('Expected one isotropic Elastic row: ' + name)
        values = [float(v.strip().replace('D', 'E').replace('d', 'e'))
                  for v in rows[0].split(',') if v.strip()]
        if (len(values) != 2 or any(math.isnan(v) or math.isinf(v) for v in values) or
                abs(values[0] - expected[source]) > 1.0e-9 or abs(values[1] - 0.49) > 1.0e-12):
            raise RuntimeError('Pure elastic E/nu mismatch: ' + name)
        audit[name] = {'E_MPa': values[0], 'nu': values[1]}
    return {'status': 'PASS', 'materials': audit, 'PEEQ': 'DISABLED', 'softening': False}

def passive_pressure_acceptance(state, group, endpoint, base, config):
    """Exempt only a verified accepted, same-reference pressure plateau.

    A held command is insufficient: feedback can increase actual pressure.
    Remeshing changes the reference; neither frame zero nor Pbase alone proves
    that a solver endpoint was previously accepted.
    """
    import math
    sync = config.get('synchronized_az_loading', {}) or {}
    row = {'allowed': False, 'reason': 'POLICY_DISABLED'}
    if not sync.get('accepted_pressure_plateau_passive_exception', False):
        return row
    snapshot = (state.get('v82_controller_state', {}) or {}).get(
        'sync_accepted_pressure_reference', {}) or {}
    surface = 'AZ_p_surface_%02d' % int(group.split('_')[1])
    row['reason'] = 'NO_VERIFIED_ACCEPTED_REFERENCE'
    if (not snapshot.get('source_job') or
            not state.get('sync_reference_input_sha256') or
            snapshot.get('reference_input_sha256') != state['sync_reference_input_sha256']):
        return row
    try:
        previous = float(snapshot['applied_pressure_by_surface'][surface])
        previous_base = float(snapshot['base_pressure_by_surface'][surface])
        prior_eq = float(snapshot['equivalent_lambda_by_region'][group])
        anchor = float(snapshot['safe_anchor_equivalent_by_region'][group])
        endpoint, base = float(endpoint), float(base)
        values = [previous, previous_base, prior_eq, anchor, endpoint, base]
        if any(math.isnan(v) or math.isinf(v) or v < 0.0 for v in values):
            return row
        cfg = config.get('v82_serial_controller', {}) or {}
        epsilon = float(cfg.get('overshoot_rejection_applied_pressure_epsilon_MPa', 1.0e-12))
        upper = float(cfg['equivalent_lambda_acceptance_upper_limit']) + float(
            cfg.get('equivalent_lambda_acceptance_epsilon', 0.0))
        if not 0.0 <= epsilon <= 1.0e-8 or anchor > upper + 1.0e-12:
            return row
    except (KeyError, TypeError, ValueError, OverflowError):
        return row
    row.update({'source_job': snapshot['source_job'],
                'previous_equivalent_lambda': prior_eq,
                'safe_anchor_equivalent_lambda': anchor,
                'previous_applied_pressure_MPa': previous,
                'trial_applied_pressure_MPa': endpoint,
                'delta_applied_pressure_MPa': endpoint - previous,
                'pressure_epsilon_MPa': epsilon})
    row['allowed'] = bool(abs(base - previous_base) <= epsilon and
                          abs(endpoint - previous) <= epsilon)
    row['reason'] = ('ACCEPTED_SAME_REFERENCE_PRESSURE_PLATEAU' if row['allowed']
                     else 'PRESSURE_OR_REFERENCE_CHANGED')
    return row

def outer_x_hold_strip(text):
    """Remove only this experiment's tagged solver-only additions."""
    import re
    pattern = r'(?m)^\*\* OXH BEGIN [A-Z_]+\r?\n.*?^\*\* OXH END [A-Z_]+\r?\n'
    result = re.sub(pattern, '', text, flags=re.S)
    if '** OXH BEGIN' in result or '** OXH END' in result:
        raise RuntimeError('Incomplete outer-X support marker block')
    return result


def outer_x_hold_input(text, applied, config, equivalent_lambda_by_region=None):
    """Fix X and preserve endpoint Y separation, without an OXH Y ground.

    Called only by B69 after a real accepted/safe-frame remesh, never by A31.
    Papplied is the actual additional pressure in this independent solver job,
    not Pref, bookkeeping Pbase, or a proposed lambda. A positive but unchanged
    Papplied is NOT an unloaded region. Both endpoints of each unloaded AZ
    receive U1=0 and U2(top)-U2(bottom)=0 relative to this accepted remesh.
    Shared endpoints form a translating block, not duplicate slave equations.
    Original constraints remain unchanged; no absolute OXH Y support survives.
    """
    import math
    import re
    raw = dict(config.get('outer_az_x_hold', {}) or {})
    clean = outer_x_hold_strip(text)
    audit = {'format': 'OXH_INPUT_AUDIT_4', 'enabled': bool(raw.get('enabled')),
             'policy': 'B69_ZERO_PRESSURE_FIXED_X_RELATIVE_Y_NO_Y_GROUND',
             'ownership_rule': 'BOTH_ENDPOINTS_OF_EACH_ZERO_PRESSURE_AZ',
             'selected_groups': [], 'overshoot_release_groups': [],
             'overshoot_release_policy': 'DISABLED_TRIAL_REJECT_AND_STEP_REDUCTION',
             'nodes': [], 'x_protected_nodes': [], 'y_protected_nodes': [],
             'relative_y_pairs': [], 'equations': [],
             'absolute_y_ground_added': False,
             'original_model_preserved': True}
    if not raw.get('enabled'):
        return clean, audit
    if raw.get('activation') != 'ZERO_ADDITIONAL_PRESSURE_AFTER_REMESH':
        raise ValueError('Unsupported outer-X activation policy')
    if raw.get('enforcement') != 'FIXED_X_PLUS_RELATIVE_Y_EQUATIONS':
        raise ValueError('Unsupported outer-X/Y enforcement policy')
    instance = str(config.get('target_instance', 'Part-2-1'))
    if instance.upper() == 'AUTO':
        instance = REMESH.infer_target_instance(clean.splitlines())
    part, instance = REMESH.find_target_part_and_instance(clean.splitlines(), instance.upper())
    # Global U1/U2 must correspond to the verified identity target instance.
    lines = clean.splitlines()
    for i, line in enumerate(lines):
        if line.upper().startswith('*INSTANCE,'):
            attrs = REMESH.parse_attrs(line)
            if str(attrs.get('name', '')).upper() == instance.upper():
                j = i + 1
                while j < len(lines) and not REMESH.is_keyword_line(lines[j]):
                    if lines[j].strip() and not lines[j].lstrip().startswith('**'):
                        vals = [float(v) for v in lines[j].split(',') if v.strip()]
                        if len(vals) != 3 or any(abs(v) > 1e-12 for v in vals):
                            raise RuntimeError('Outer-X requires an identity target instance')
                    j += 1
    _, nodes, elements, etypes, _, elsets, nsets = REMESH.collect_target_model(clean, part, instance)
    eps = float(raw.get('zero_pressure_tolerance_mpa', 1e-12))
    if eps < 0 or eps > 1e-8:
        raise ValueError('Outer-X zero pressure tolerance must be <=1e-8 MPa')
    owners = {}
    selected = []
    pairs = []
    pressures = dict((str(k).upper(), float(v)) for k, v in applied.items())
    for k in range(1, 16):
        group = 'AZ_%02d' % k
        surface = 'AZ_P_SURFACE_%02d' % k
        if surface not in pressures:
            raise RuntimeError('Missing actual pressure for ' + surface)
        if math.isnan(pressures[surface]) or math.isinf(pressures[surface]):
            raise RuntimeError('Nonfinite actual pressure: ' + surface)
        if pressures[surface] < -eps:
            raise RuntimeError('Negative pressure is forbidden')
        labels = elsets.get('AZ_L_SUR_%02d' % k)
        if not labels:
            raise RuntimeError('Missing outer AZ length Elset: ' + group)
        degree = {}
        for eid in labels:
            conn = elements[eid]
            if len(conn) != 2 or etypes[eid] != 'SAX1':
                raise RuntimeError('Outer-X supports require two-node SAX1 AZ segments')
            for n in conn:
                degree[n] = degree.get(n, 0) + 1
        ends = sorted(n for n in degree if degree[n] == 1)
        if len(ends) != 2 or any(d > 2 for d in degree.values()):
            raise RuntimeError('AZ segment is not a single open chain: ' + group)
        # Verify connectivity, not just two dangling ends.
        seen = set([ends[0]])
        while True:
            old = len(seen)
            for eid in labels:
                if any(n in seen for n in elements[eid]):
                    seen.update(elements[eid])
            if old == len(seen):
                break
        if seen != set(degree):
            raise RuntimeError('Disconnected outer AZ chain: ' + group)
        for n in ends:
            owners.setdefault(n, []).append(group)
        if pressures[surface] <= eps:
            selected.append(group)
            bottom, top = sorted(ends, key=lambda n: (nodes[n][1], n))
            pairs.append({'group': group, 'top': top, 'bottom': bottom,
                          'stage_height': nodes[top][1] - nodes[bottom][1]})
    audit['selected_groups'] = selected
    audit['candidate_node_count'] = len(owners)
    audit['candidate_owners'] = dict((str(n), g) for n, g in owners.items())
    selected_set = set(selected)
    y_protected = sorted(n for n in owners
                         if set(owners[n]) & selected_set)
    x_protected = set(y_protected)
    audit['x_protected_nodes'] = sorted(x_protected)
    audit['y_protected_nodes'] = list(y_protected)
    audit['relative_y_pairs'] = pairs
    if not y_protected:
        return clean, audit
    if 'OXH_' in clean:
        raise RuntimeError('Outer-X namespace collides with authority model')
    def target_nodes(reference):
        key = reference.strip().upper()
        prefix = instance.upper() + '.'
        if key.startswith(prefix):
            key = key[len(prefix):]
            if key.isdigit():
                return set([int(key)])
        # Bare numbers refer to assembly nodes, not part nodes.
        return set(nsets.get(key, []))

    # Abaqus/Standard eliminates the first equation DOF. Never eliminate an
    # existing slave, a prescribed Y DOF, or an existing equation's master.
    dependent_y, referenced_y, prescribed_x = set(), set(), set()
    for header, attrs, block_rows in AUDIT_REMESH.keyword_blocks(clean):
        data = [line.strip() for line in [header] + block_rows
                if line.strip() and not line.lstrip().startswith('**')]
        if not data:
            continue
        keyword = data[0].split(',')[0].strip().upper()
        if keyword == '*EQUATION':
            tokens = [v.strip() for line in data[2:] for v in line.split(',') if v.strip()]
            if len(tokens) != 3 * int(data[1]):
                raise RuntimeError('Cannot verify original Equation DOFs')
            for i in range(0, len(tokens), 3):
                if int(tokens[i + 1]) == 2 and float(tokens[i + 2]) != 0:
                    refs = target_nodes(tokens[i])
                    referenced_y.update(refs)
                    if i == 0:
                        dependent_y.update(refs)
        elif keyword == '*BOUNDARY':
            if 'OP=NEW' in data[0].replace(' ', '').upper():
                raise RuntimeError('OP=NEW would remove added OXH X boundary')
            for row in data[1:]:
                tokens = [v.strip() for v in row.split(',')]
                affected = target_nodes(tokens[0]) & x_protected
                if not affected:
                    continue
                if not tokens[1].isdigit():
                    raise RuntimeError('Unsupported original boundary on OXH endpoint')
                first = int(tokens[1])
                last = int(tokens[2]) if len(tokens) > 2 and tokens[2] else first
                if first <= 2 <= last:
                    raise RuntimeError('Original Y boundary anchors an OXH translating block')
                if first <= 1 <= last:
                    value = float(tokens[3]) if len(tokens) > 3 and tokens[3] else 0.0
                    if abs(value) > 1e-12:
                        raise RuntimeError('Original X boundary conflicts with OXH U1=0')
                    prescribed_x.update(affected)
    if dependent_y & x_protected:
        raise RuntimeError('OXH endpoint is already an original Y equation slave')

    adjacency = dict((n, set()) for n in y_protected)
    for pair in pairs:
        adjacency[pair['top']].add(pair['bottom'])
        adjacency[pair['bottom']].add(pair['top'])
    geometry = ['*Nset, nset=OXH_ENDPOINTS, instance=' + instance,
                ', '.join(str(n) for n in y_protected)]
    def node_set(n):
        return 'OXH_NODE_%06d' % n
    # CAE imports equations/BCs reliably through named node sets, not direct
    # instance.node tokens. These singleton sets refer to the identical DOFs.
    for n in y_protected:
        geometry.extend(['*Nset, nset=' + node_set(n) + ', instance=' + instance, str(n)])
    pending = set(y_protected)
    while pending:
        component, frontier = set(), set([min(pending)])
        while frontier:
            component.update(frontier)
            frontier = set(n for current in frontier for n in adjacency[current]) - component
        pending.difference_update(component)
        retained = component & referenced_y
        if len(retained) > 1:
            raise RuntimeError('OXH block would eliminate multiple original Y equation references')
        master = next(iter(retained)) if retained else max(component, key=lambda n: (nodes[n][1], n))
        for n in sorted(component - set([master])):
            geometry.extend(['*Equation', '2',
                             '%s, 2, 1., %s, 2, -1.' % (node_set(n), node_set(master))])
            audit['equations'].append({'dependent': n, 'master': master, 'dof': 2})
    for n in y_protected:
        x, y = nodes[n]
        audit['nodes'].append({'node': n, 'instance': instance,
                               'stage_x': x, 'stage_y': y, 'owners': owners[n],
                               'x_enforced': True, 'relative_y_enforced': True})
    new_x = sorted(x_protected - prescribed_x)
    model = ['*Boundary'] if new_x else []
    for n in new_x:
        model.append('%s, 1, 1, 0.' % node_set(n))
    audit['enforcement'] = 'FIXED_X_PLUS_RELATIVE_Y_EQUATIONS'
    output = ['*Output, field', '*Node Output, nset=OXH_ENDPOINTS', 'U, RF']
    result = clean
    for kind, anchor, body in [('GEOMETRY', r'(?im)^\*END ASSEMBLY\b', geometry),
                                ('MODEL', r'(?im)^\*STEP\b', model),
                                ('OUTPUT', r'(?im)^\*END STEP\b', output)]:
        matches = list(re.finditer(anchor, result))
        if len(matches) != 1:
            raise RuntimeError('Outer-X expected one ' + kind + ' insertion location')
        pos = matches[0].start()
        block = '** OXH BEGIN %s\n%s\n** OXH END %s\n' % (kind, '\n'.join(body), kind)
        result = result[:pos] + block + result[pos:]
    if outer_x_hold_strip(result) != clean:
        raise RuntimeError('Outer-X altered existing model/BC/equation/load text')
    return result, audit


def outer_x_hold_odb_audit(odb_path, audit, config):
    """Verify X fixation and Y differences; absolute Y is free to translate."""
    import math
    from odbAccess import openOdb
    rows = audit.get('nodes', [])
    pairs = audit.get('relative_y_pairs', [])
    result = {'format': 'OXH_ODB_AUDIT_3', 'status': 'NOT_ACTIVE', 'nodes': len(rows)}
    if not rows:
        return result
    wanted = set(int(r['node']) for r in rows)
    instance_name = str(rows[0]['instance']).upper()
    max_abs_x, max_relative_y = 0.0, 0.0
    minimum_y, maximum_y = 0.0, 0.0
    checked = 0
    reaction_max = 0.0
    odb = openOdb(odb_path, readOnly=True)
    try:
        for step in odb.steps.values():
            for frame in step.frames:
                if 'U' not in frame.fieldOutputs:
                    continue
                displacements = {}
                for value in frame.fieldOutputs['U'].values:
                    value_instance = value.instance.name.upper() if value.instance else 'ASSEMBLY'
                    if value_instance == instance_name and value.nodeLabel in wanted:
                        x, y = float(value.data[0]), float(value.data[1])
                        if any(math.isnan(v) or math.isinf(v) for v in (x, y)):
                            raise RuntimeError('Nonfinite protected endpoint displacement')
                        max_abs_x = max(max_abs_x, abs(x))
                        minimum_y, maximum_y = min(minimum_y, y), max(maximum_y, y)
                        displacements[value.nodeLabel] = y
                if set(displacements) != wanted:
                    raise RuntimeError('Protected outer-X/Y nodal U output is incomplete')
                for pair in pairs:
                    max_relative_y = max(max_relative_y, abs(
                        displacements[pair['top']] - displacements[pair['bottom']]))
                checked += 1
                if 'RF' in frame.fieldOutputs:
                    for value in frame.fieldOutputs['RF'].values:
                        value_instance = value.instance.name.upper() if value.instance else 'ASSEMBLY'
                        if value_instance == instance_name and value.nodeLabel in wanted:
                            reaction_max = max(reaction_max, abs(float(value.data[0])))
    finally:
        odb.close()
    tolerance = float(config['outer_az_x_hold'].get('verification_tolerance', 1e-4))
    y_tolerance = float(config['outer_az_x_hold'].get('y_verification_tolerance', 1e-4))
    result.update({'status': 'PASS' if checked and pairs and max_abs_x <= tolerance and max_relative_y <= y_tolerance else 'FAIL',
                   'frames_checked': checked, 'maximum_abs_U1_from_accepted_stage': max_abs_x,
                   'maximum_abs_pair_delta_U2': max_relative_y,
                   'minimum_U2_from_accepted_stage': minimum_y,
                   'maximum_U2_from_accepted_stage': maximum_y,
                   'x_nodes': len(wanted), 'relative_y_pairs': len(pairs),
                   'max_abs_endpoint_RF1': reaction_max,
                   'absolute_y_ground_added': False,
                   'x_tolerance': tolerance, 'y_tolerance': y_tolerance})
    return result

_V58_V77_CONFIG_CACHE = None
_V58_V77_CONFIG_PATH_CACHE = None
_V58_REPORT_TARGET_INSTANCE = 'AUTO'


def apply_line_search_controls(text, config):
    """Numerical Newton correction scaling only; loads/BC/materials unchanged."""
    import re
    maximum = int((config or {}).get('abaqus_line_search_max_iterations', 0))
    if maximum == 0:
        return text
    if maximum < 1 or maximum > 10:
        raise ValueError('abaqus_line_search_max_iterations must be 1..10 or 0')
    tag = re.compile(r'(?m)^\*\* V58 LINE SEARCH BEGIN\n.*?^\*\* V58 LINE SEARCH END\n?', re.S)
    cleaned = tag.sub('', text.replace('\r\n', '\n'))
    if re.search(r'(?im)^\s*\*controls\s*,[^\n]*parameters\s*=\s*line\s+search', cleaned):
        raise RuntimeError('Unowned line-search control found: refusing conflicting override')
    block = ('** V58 LINE SEARCH BEGIN\n*Controls, parameters=LINE SEARCH\n%d\n'
             '** V58 LINE SEARCH END\n') % maximum
    result, count = re.subn(r'(?im)^(\*end\s+step\s*)$', lambda m: block + m.group(0), cleaned)
    if count == 0:
        raise RuntimeError('Cannot apply line search: no End Step')
    return result


def synchronized_az_policy(config):
    """Load synchronization only; material/PEEQ group membership is unchanged."""
    raw = dict((config or {}).get('synchronized_az_loading', {}) or {})
    if not bool(raw.get('enabled', False)):
        return {'enabled': False, 'groups': []}
    groups = list(raw.get('groups', ['AZ_%02d' % i for i in range(1, 16)]))
    if (not groups or len(groups) != len(set(groups)) or
            any(g not in ['AZ_%02d' % i for i in range(1, 16)] for g in groups)):
        raise ValueError('Invalid synchronized_az_loading.groups')
    step = float(raw.get('lambda_increment', 0.05))
    if not (step > 0.0 and step <= 1.0):
        raise ValueError('Synchronized lambda_increment must be in (0, 1]')
    spread = float(raw.get('max_lambda_spread', 0.05))
    if spread < 0.0 or spread > 1.0:
        raise ValueError('Synchronized max_lambda_spread must be in [0, 1]')
    return {'enabled': True, 'groups': groups, 'lambda_increment': step,
            'accepted_pressure_plateau_passive_exception': bool(raw.get(
                'accepted_pressure_plateau_passive_exception', False)),
            'max_lambda_spread': spread,
            'leader_hold_enabled': bool(raw.get('leader_hold_enabled', True)),
            'target_lambda': float((config or {}).get('target_lambda', 1.0))}


def individual_completed_groups(state, config):
    if not (config or {}).get('individual_az_completion_remesh', False):
        return []
    flags = (state or {}).get('equivalent_target_complete_by_region', {}) or {}
    return ['AZ_%02d' % n for n in range(1, 16)
            if flags.get('AZ_%02d' % n, False)]


def latch_individual_completion(state, group_lambdas, probe, config,
                                accepted_frame_only=False):
    """Latch only a certified accepted endpoint, never a rejected serial trial."""
    if not config.get('individual_az_completion_remesh', False):
        return []
    import copy
    import math
    probe = probe or {}
    frames = list(probe.get('frames', []) or [])
    index = int(probe.get('selected_safe_frame_index', -1))
    if index < 0 or index >= len(frames) or frames[index].get('safe') is not True:
        return []
    if not accepted_frame_only and (probe.get('overshoot_detected', False) or
            index != int(probe.get('final_frame_index', -1))):
        return []
    # The explicit partial mode is used only after report/remesh frame validation.
    assert_strict_safe_frame(probe, config, 'individual completion')
    control = config.get('v82_serial_controller', {}) or {}
    lower = float(control.get('equivalent_lambda_completion_lower_limit', 0.9))
    upper = float(control.get('equivalent_lambda_acceptance_upper_limit', 1.1))
    upper += max(0.0, float(control.get('equivalent_lambda_acceptance_epsilon', 0.0)))
    values = frames[index].get('equivalent_lambda_by_AZ', {}) or {}
    groups = ['AZ_%02d' % number for number in range(1, 16)]
    for group in groups:
        value = float(values.get(group, float('nan')))
        if math.isnan(value) or math.isinf(value) or value < 0.0 or value > upper + 1.0e-12:
            return []
    completed = dict(state.get('equivalent_target_complete_by_region', {}) or {})
    arrivals = copy.deepcopy(state.get('individual_completion_arrival_by_region', {}) or {})
    new_groups = []
    for group in groups:
        value = float(values[group])
        if not completed.get(group, False) and lower - 1.0e-12 <= value <= upper + 1.0e-12:
            completed[group] = True
            new_groups.append(group)
            arrivals[group] = {
                'equivalent_lambda': value,
                'command_lambda': float(group_lambdas[group]),
                'source_job': probe.get('job'),
                'source_input': probe.get('input'),
                'source_odb': probe.get('odb'),
                'frame_index': index,
                'frame_time': frames[index].get('frame_time'),
                'completion_lower_limit': lower,
                'effective_upper_limit': upper,
                'accepted_frame_only': bool(accepted_frame_only),
            }
    state['equivalent_target_complete_by_region'] = completed
    state['individual_completion_arrival_by_region'] = arrivals
    state['individual_completion_new_groups'] = list(new_groups)
    return new_groups


def sync_lambdas(current, proposed, config, stable=None, hold_groups=None,
                 completed_groups=None):
    """Keep commands in one bounded band while physically leading AZs are held."""
    policy = synchronized_az_policy(config)
    out = dict(proposed)
    if not policy['enabled']:
        return out
    import math
    groups = policy['groups']
    values = [float(current[g]) for g in groups]
    if any(math.isnan(v) or math.isinf(v) or v < 0.0 for v in values):
        raise ValueError('Non-finite/negative synchronized accepted lambda')
    completed = set(completed_groups or [])
    if not completed.issubset(set(groups)):
        raise ValueError('Invalid completed AZ group')
    unfinished = [g for g in groups if g not in completed]
    accepted_floor = min([float(current[g]) for g in unfinished] or
                         [policy['target_lambda']])
    accepted_cap = min(policy['target_lambda'],
                       accepted_floor + policy['max_lambda_spread'])
    held = set(hold_groups or []).union(completed)
    if any(g not in groups for g in held):
        raise ValueError('Invalid synchronized leader-hold group')
    if stable is not None and not all(bool(stable.get(g, False)) for g in unfinished):
        for group in groups:
            out[group] = float(current[group])
    else:
        requested = [float(proposed.get(g, current[g])) for g in groups]
        if any(math.isnan(v) or math.isinf(v) for v in requested):
            raise ValueError('Non-finite synchronized proposed lambda')
        for group in groups:
            current_value = float(current[group])
            if group in held:
                out[group] = current_value
            else:
                out[group] = max(current_value, min(
                    policy['target_lambda'], accepted_cap,
                    float(proposed.get(group, current_value))))
    return out


def _build_group_policy():
    import os
    import json
    import math
    import re

    CONFIG_NAME = 'V58_CONFIG.json'
    # cache initialized by V58_COMMON
    # cache initialized by V58_COMMON


    def _ci_get(mapping, name, default=None):
        target = str(name).upper()
        for key, value in mapping.items():
            if str(key).upper() == target:
                return value
        return default


    def load_policy_config(path=None, force=False):
        global _V58_V77_CONFIG_CACHE, _V58_V77_CONFIG_PATH_CACHE
        if path is None:
            path = os.path.join(os.getcwd(), CONFIG_NAME)
        path = os.path.abspath(path)
        if (not force and _V58_V77_CONFIG_CACHE is not None and
                _V58_V77_CONFIG_PATH_CACHE == path):
            return _V58_V77_CONFIG_CACHE
        if not os.path.isfile(path):
            raise RuntimeError('Pressure/remesh policy JSON not found: ' + path)
        with open(path, 'r') as f:
            data = json.load(f)
        _V58_V77_CONFIG_CACHE = data
        _V58_V77_CONFIG_PATH_CACHE = path
        return data



    def local_az_length_set_for_surface(surface, config=None):
        """Return the exact user-defined Assembly Elset for AZ_p_surface_XX.

        V78.2 never infers a feedback length from the pressure-surface region.
        It uses the explicit number-preserving mapping in V58_CONFIG.json, with
        AZ_L_sur_%02d as the configured default format.
        """
        if config is None:
            config = load_policy_config()
        local = config.get('az_local_surface_feedback', {})
        explicit = local.get('surface_to_length_set', {})
        mapped = _ci_get(explicit, surface)
        if mapped is not None:
            return str(mapped)
        pattern = str(local.get('pressure_surface_regex', r'^AZ_p_surface_(\d+)$'))
        match = re.match(pattern, str(surface), re.I)
        if match is None:
            raise RuntimeError('Not an AZ numbered pressure surface: ' + str(surface))
        index = int(match.group(1))
        fmt = str(local.get('length_set_format', 'AZ_L_sur_%02d'))
        try:
            return fmt % index
        except Exception:
            return fmt.format(index=index)


    def local_az_length_sets(config=None):
        if config is None:
            config = load_policy_config()
        local = config.get('az_local_surface_feedback', {})
        count = int(local.get('expected_surface_count', 15))
        return [local_az_length_set_for_surface('AZ_p_surface_%02d' % i, config)
                for i in range(1, count + 1)]


    def az_total_length_set_name(config=None):
        if config is None:
            config = load_policy_config()
        return str(config.get('az_local_surface_feedback', {}).get(
            'total_length_set_name', 'AZ_L_sur_TOTAL'))


    def canonical_policy_group(group):
        name = str(group)
        if re.match(r'(?i)^AZ_\d+$', name):
            return 'AZ'
        return name


    def pressure_feedback_spec(group, config=None):
        if config is None:
            config = load_policy_config()
        table = config.get('pressure_feedback_by_group', {})
        spec = _ci_get(table, canonical_policy_group(group))
        if spec is None:
            raise RuntimeError('pressure_feedback_by_group is missing group: ' + str(group))
        return spec


    def pressure_feedback_factor(group, L0, L, config=None):
        L0 = abs(float(L0))
        L = abs(float(L))
        if L0 <= 1.0e-30:
            raise RuntimeError('L0 must be positive for group ' + str(group))
        spec = pressure_feedback_spec(group, config)
        mode = str(spec.get('mode', '')).upper()
        if mode == 'NONE':
            return 1.0
        if mode == 'LEGACY_LENGTH_POWER':
            exponent = float(spec.get('exponent', 3.0))
            return (L0 / max(L, 1.0e-30)) ** exponent
        if mode == 'AFFINE_ABSOLUTE_LENGTH_POWER':
            numerator = float(spec.get('numerator'))
            offset = float(spec.get('offset'))
            exponent = float(spec.get('exponent'))
            denominator = offset + L
            if denominator <= 0.0:
                raise RuntimeError('Nonpositive absolute-length pressure feedback denominator for group ' + str(group))
            return (numerator / denominator) ** exponent
        if mode == 'AFFINE_LENGTH_RATIO_POWER':
            numerator = float(spec.get('numerator'))
            offset = float(spec.get('offset'))
            coefficient = float(spec.get('ratio_coefficient'))
            exponent = float(spec.get('exponent'))
            denominator = offset + coefficient * (L / L0)
            if denominator <= 0.0:
                raise RuntimeError('Nonpositive pressure feedback denominator for group ' + str(group))
            return (numerator / denominator) ** exponent
        raise RuntimeError('Unknown pressure feedback mode for %s: %s' % (group, mode))


    def pressure_feedback_inverse_proxy(group, L0, L, config=None):
        return 1.0 / max(abs(pressure_feedback_factor(group, L0, L, config)), 1.0e-30)


    def remesh_spec(group, config=None):
        if config is None:
            config = load_policy_config()
        table = config.get('remesh_by_group', {})
        spec = _ci_get(table, canonical_policy_group(group))
        if spec is None:
            raise RuntimeError('remesh_by_group is missing group: ' + str(group))
        return spec


    def order_open_line_chain(elements, element_ids):
        ids = set([int(x) for x in element_ids])
        if not ids:
            raise RuntimeError('Empty line-chain element set')
        node_to_elements = {}
        for eid in ids:
            conn = tuple(elements[eid])
            if len(conn) != 2:
                raise RuntimeError('Non-2-node element in line chain: %s %r' % (eid, conn))
            for node in conn:
                node_to_elements.setdefault(int(node), []).append(eid)
        endpoints = sorted([node for node, eids in node_to_elements.items() if len(eids) == 1])
        if len(endpoints) != 2:
            raise RuntimeError('Expected one open chain with two endpoints; got endpoints=' + repr(endpoints))
        for node, eids in node_to_elements.items():
            if len(eids) > 2:
                raise RuntimeError('Branched line chain at node %s: %r' % (node, eids))
        ordered_elements = []
        ordered_nodes = [endpoints[0]]
        current = endpoints[0]
        previous = None
        while True:
            candidates = [eid for eid in node_to_elements.get(current, []) if eid != previous]
            if not candidates:
                break
            if len(candidates) != 1:
                raise RuntimeError('Ambiguous line-chain traversal at node %s: %r' % (current, candidates))
            eid = candidates[0]
            ordered_elements.append(eid)
            a, b = tuple(elements[eid])
            nxt = b if a == current else a
            ordered_nodes.append(nxt)
            previous = eid
            current = nxt
        if set(ordered_elements) != ids:
            raise RuntimeError('Disconnected line-chain element set; visited=%d expected=%d' % (
                len(ordered_elements), len(ids)))
        return ordered_elements, ordered_nodes


    def polyline_arc_lengths(points):
        cumulative = [0.0]
        for i in range(1, len(points)):
            x0, y0 = points[i - 1]
            x1, y1 = points[i]
            ds = math.sqrt((x1 - x0) ** 2 + (y1 - y0) ** 2)
            if ds <= 1.0e-14:
                raise RuntimeError('Zero/near-zero segment in source AZ polyline')
            cumulative.append(cumulative[-1] + ds)
        return cumulative


    def interpolate_polyline(points, cumulative, distance):
        total = cumulative[-1]
        if distance <= 0.0:
            return tuple(points[0])
        if distance >= total:
            return tuple(points[-1])
        for i in range(1, len(cumulative)):
            if cumulative[i] >= distance:
                lo = cumulative[i - 1]
                hi = cumulative[i]
                alpha = (distance - lo) / max(hi - lo, 1.0e-30)
                x0, y0 = points[i - 1]
                x1, y1 = points[i]
                return (x0 + alpha * (x1 - x0), y0 + alpha * (y1 - y0))
        return tuple(points[-1])


    def uniform_positions_on_polyline(points, element_count):
        count = int(element_count)
        if count < 1:
            raise RuntimeError('Uniform remesh element_count must be >=1')
        cumulative = polyline_arc_lengths(points)
        total = cumulative[-1]
        return [interpolate_polyline(points, cumulative, total * float(i) / float(count))
                for i in range(count + 1)]


    def target_uniform_element_count(current_length, reference_size, old_count,
                                     allow_coarsening):
        current_length = float(current_length)
        reference_size = float(reference_size)
        old_count = int(old_count)
        if current_length <= 0.0 or reference_size <= 0.0 or old_count < 1:
            raise RuntimeError('Invalid uniform remesh count inputs')
        required = int(math.ceil(current_length / reference_size - 1.0e-12))
        required = max(required, 1)
        if not allow_coarsening:
            required = max(required, old_count)
        return required


    def element_length_statistics(nodes, child_connectivity, element_ids):
        values = []
        for eid in element_ids:
            a, b = child_connectivity[int(eid)]
            x0, y0 = nodes[int(a)]
            x1, y1 = nodes[int(b)]
            values.append(math.sqrt((x1 - x0) ** 2 + (y1 - y0) ** 2))
        if not values:
            raise RuntimeError('No element lengths for uniform remesh audit')
        mn = min(values)
        mx = max(values)
        return {
            'count': len(values),
            'minimum': mn,
            'maximum': mx,
            'mean': sum(values) / float(len(values)),
            'maximum_over_minimum': mx / max(mn, 1.0e-30),
        }

    _result = _Namespace()
    for _name, _value in locals().items():
        if not _name.startswith('_result'):
            setattr(_result, _name, _value)
    return _result

GROUP_POLICY = _build_group_policy()

def _element_history_number(value, label, positive=False):
    import math
    value = float(value)
    if math.isnan(value) or math.isinf(value) or (value <= 0.0 if positive else value < 0.0):
        raise RuntimeError('Invalid element history ' + label)
    return value


def _element_history_material(name):
    import re
    name = str(name).upper()
    match = re.match(r'^V119_AZ\d{2}_E\d+_L\d+_(CELLWALL|CUTICLE)$', name)
    if match:
        return match.group(1)
    name = re.sub(r'^V81_AZ\d{2}_', '', name)
    return re.sub(r'[^A-Z0-9]', '', name)


def _element_history_length(nodes, connectivity):
    import math
    if len(connectivity) != 2:
        raise RuntimeError('Element history requires two-node SAX1 elements')
    a, b = [nodes[int(node)] for node in connectivity]
    return _element_history_number(math.sqrt(sum((float(x) - float(y)) ** 2
        for x, y in zip(a[:2], b[:2]))), 'element length', True)


def element_history_seed(carrier, state):
    """Validate/initialize the immutable baseline for one reference mesh."""
    import copy
    instance, part = LOCAL_SECTION.infer_target_instance_and_part(carrier)
    model = REMESH.collect_target_model(carrier, part, instance)
    nodes, elements = model[1], model[2]
    sets = LOCAL_SECTION.parse_assembly_local_sets(carrier, instance)
    sections, plastic_tables, unused_part = REPORT_CORE.parse_part_section_material_map(carrier, instance)
    owner = dict((str(label), 'AZ_%02d' % index)
                 for index, row in sets.items() for label in row['labels'])
    if len(owner) != sum(len(row['labels']) for row in sets.values()):
        raise RuntimeError('Element history requires disjoint AZ sets')
    prior = (state.get('v82_controller_state', {}) or {}).get('diagnostic_element_history')
    if prior and (prior.get('format') != 'DIAGNOSTIC_ELEMENT_HISTORY_1' or
                  prior.get('mesh_role') != 'BASELINE' or set(prior.get('elements', {})) != set(owner)):
        raise RuntimeError('Element history baseline format/mesh membership mismatch')
    ledger = copy.deepcopy(prior) if prior else {
        'format': 'DIAGNOSTIC_ELEMENT_HISTORY_1', 'mesh_role': 'BASELINE',
        'generation': 0, 'elements': {}}
    hardening = ledger.setdefault('hardening_by_region', {})
    applied = set((state.get('v82_controller_state', {}) or {}).get('local_postyield_applied_groups', []))
    for key, group in owner.items():
        label = int(key)
        length = _element_history_length(nodes, elements[label])
        materials = dict((str(point), _element_history_material(layer['material']))
            for layer in sections.get(label, [])
            for point in range(int(layer['sp_start']), int(layer['sp_end']) + 1))
        if not materials or not set(materials.values()).issubset(set(['CELLWALL', 'CUTICLE'])):
            raise RuntimeError('Element history AZ layer lineage is missing: ' + key)
        for layer in sections[label]:
            material = _element_history_material(layer['material'])
            table = plastic_tables.get(layer['material'])
            if table:
                first = float(table[0][0])
                offsets = [[float(stress) - first, float(peeq)] for stress, peeq in table]
                if (offsets[0] != [0.0, 0.0] or any(
                        offsets[index][1] <= offsets[index - 1][1]
                        for index in range(1, len(offsets)))):
                    raise RuntimeError('Invalid diagnostic carrier hardening coordinates')
                for stress_offset, peeq in offsets:
                    _element_history_number(stress_offset, 'carrier stress increment')
                    _element_history_number(peeq, 'carrier PEEQ coordinate')
                hardening.setdefault(group, {})[material] = offsets
            if group not in applied and material not in hardening.get(group, {}):
                raise RuntimeError('Missing immutable carrier hardening table for ' + group + ':' + material)
        if prior:
            row = ledger['elements'][key]
            reference = _element_history_number(row['reference_length'], 'reference length', True)
            if (row['group'] != group or row['materials'] != materials or
                    set(row['points']) != set(materials) or
                    abs(reference - length) > max(1.0e-10, length * 1.0e-8)):
                raise RuntimeError('Element history baseline geometry/layer mismatch: ' + key)
            _element_history_number(row['stretch'], 'stretch', True)
            for value in row['points'].values():
                _element_history_number(value, 'PEEQ baseline')
        else:
            ledger['elements'][key] = {'group': group, 'reference_length': length,
                'stretch': 1.0, 'materials': materials,
                'points': dict((point, 0.0) for point in materials)}
    return ledger


def _element_history_without_output(text):
    out, skipping = [], False
    for line in text.splitlines(True):
        if line.strip() == '** BEGIN_DIAGNOSTIC_PEEQ_OUTPUT':
            if skipping:
                raise RuntimeError('Nested diagnostic output marker')
            skipping = True
        elif line.strip() == '** END_DIAGNOSTIC_PEEQ_OUTPUT':
            if not skipping:
                raise RuntimeError('Unmatched diagnostic output marker')
            skipping = False
        elif not skipping:
            out.append(line)
    if skipping:
        raise RuntimeError('Unterminated diagnostic output marker')
    return ''.join(out)


def _element_history_restore_input(text):
    """Undo marked diagnostic-only section/material additions for exact main QA."""
    import base64
    out, block = [], None
    for line in text.splitlines(True):
        marker = line.strip()
        if marker.startswith('** BEGIN_ELEMENT_HISTORY_SECTION '):
            if block is not None:
                raise RuntimeError('Nested element-history block')
            encoded = marker.split(None, 2)[2]
            restored = base64.b64decode(encoded)
            if not isinstance(restored, str):
                restored = restored.decode('utf-8')
            out.append(restored)
            block = 'SECTION'
        elif marker == '** BEGIN_ELEMENT_HISTORY_MATERIALS':
            if block is not None:
                raise RuntimeError('Nested element-history block')
            block = 'MATERIALS'
        elif marker in ('** END_ELEMENT_HISTORY_SECTION', '** END_ELEMENT_HISTORY_MATERIALS'):
            if marker != '** END_ELEMENT_HISTORY_' + str(block):
                raise RuntimeError('Mismatched element-history block')
            block = None
        elif block is None:
            out.append(line)
    if block is not None:
        raise RuntimeError('Unterminated element-history block')
    return ''.join(out)


def element_history_diagnostic_input(carrier, state, config):
    """Only diagnostic AZ assignments change; the structural deck stays exact."""
    import base64
    import re
    main = strip_diagnostic_plastic(carrier)
    ledger = element_history_seed(carrier, state)
    applied = set((state.get('v82_controller_state', {}) or {}).get('local_postyield_applied_groups', []))
    instance, part = LOCAL_SECTION.infer_target_instance_and_part(main)
    part_data = LOCAL_SECTION.parse_target_part(main, part)
    materials = LOCAL_SECTION.parse_material_database(main)[0]
    lines = main.splitlines(True)
    newline = '\r\n' if '\r\n' in main else '\n'
    replacements, additions, covered = {}, [], set()
    for section in sorted(part_data['sections'].values(), key=lambda row: row['start']):
        labels = part_data['elsets'][section['exact_elset'].upper()]['labels']
        selected = [label for label in labels if str(label) in ledger['elements'] and
                    ledger['elements'][str(label)]['group'] not in applied]
        if not selected:
            continue
        if len(selected) != len(labels):
            raise RuntimeError('Diagnostic AZ section mixes history owners')
        start, end = section['start'], section['end']
        original = ''.join(lines[start:end])
        header = lines[start].rstrip('\r\n')
        if 'composite' not in LOCAL_SECTION.parse_attrs(header):
            raise RuntimeError('Diagnostic history requires original two-layer composite')
        encoded = base64.b64encode(original if isinstance(original, bytes) else original.encode('utf-8'))
        if not isinstance(encoded, str):
            encoded = encoded.decode('ascii')
        replacement = ['** BEGIN_ELEMENT_HISTORY_SECTION ' + encoded]
        for label in sorted(selected):
            row = ledger['elements'][str(label)]
            group = row['group']
            remaining = max(1.0e-5, 0.175 - max(0.0, float(row['stretch']) - 1.0))
            eset = 'V119_E%d' % label
            replacement.extend(['*Elset, elset=' + eset, str(label),
                re.sub(r'(?i)(\belset\s*=\s*)[^,\s]+', r'\g<1>' + eset, header)])
            layer = 0
            for source_line in lines[start + 1:end]:
                stripped = source_line.strip()
                if not stripped or stripped.startswith('**'):
                    continue
                fields = [field.strip() for field in stripped.split(',')]
                if len(fields) < 3:
                    raise RuntimeError('Invalid diagnostic composite layer')
                layer += 1
                source_name = fields[2].upper()
                source = _element_history_material(source_name)
                clone = 'V119_%s_E%d_L%d_%s' % (group.replace('_', ''), label, layer, source)
                record = materials[source_name]
                laws = LOCAL_SECTION.keyword_blocks(record['lines'])
                elastic = [law for law in laws if law[3]['__keyword__'] == '*ELASTIC'][0]
                modulus = float([x for x in elastic[4] if x.strip() and not x.lstrip().startswith('**')][0].split(',')[0])
                table = ledger['hardening_by_region'][group][source]
                additions.append('*Material, name=' + clone)
                for law in laws:
                    if law[3]['__keyword__'] in ('*DENSITY', '*ELASTIC'):
                        additions.append(law[2].rstrip('\r\n'))
                        additions.extend(value.rstrip('\r\n') for value in law[4]
                                         if value.strip() and not value.lstrip().startswith('**'))
                additions.append('*Plastic, extrapolation=LINEAR')
                additions.extend('%.16e, %.16e' % (modulus * remaining + stress_offset, peeq)
                                 for stress_offset, peeq in table)
                fields[2] = clone
                replacement.append(', '.join(fields))
            if layer != 2:
                raise RuntimeError('Diagnostic element must preserve both composite layers')
            covered.add(str(label))
        replacement.append('** END_ELEMENT_HISTORY_SECTION')
        replacements[start] = (end, newline.join(replacement) + newline)
    expected = set(key for key, row in ledger['elements'].items() if row['group'] not in applied)
    if covered != expected:
        raise RuntimeError('Diagnostic per-element section coverage mismatch')
    out, index, inserted = [], 0, False
    while index < len(lines):
        if index in replacements:
            end, replacement = replacements[index]
            out.append(replacement)
            index = end
            continue
        if LOCAL_SECTION.is_keyword(lines[index]) and LOCAL_SECTION.parse_attrs(lines[index])['__keyword__'] == '*STEP':
            if additions and not inserted:
                out.append(newline.join(['** BEGIN_ELEMENT_HISTORY_MATERIALS'] + additions +
                                       ['** END_ELEMENT_HISTORY_MATERIALS']) + newline)
            inserted = True
        out.append(lines[index])
        index += 1
    if not inserted:
        raise RuntimeError('Diagnostic history input has no step')
    result = ''.join(out)
    if strip_diagnostic_plastic(result) != main:
        raise RuntimeError('Diagnostic element assignment changed structural physics')
    return result


def validate_element_history_diagnostic(main, diagnostic, pretrial_state, config):
    expected = element_history_diagnostic_input(main, pretrial_state, config)
    if _element_history_without_output(diagnostic) != expected:
        raise RuntimeError('Diagnostic element law/section/physics differs from immutable baseline')
    return True


def element_history_diagnostic_values(rows, pretrial_state):
    """One baseline + this reference-segment solve; never previous trial + trial."""
    ledger = (pretrial_state.get('v82_controller_state', {}) or {}).get('diagnostic_element_history')
    if not ledger or ledger.get('mesh_role') != 'BASELINE':
        raise RuntimeError('Missing immutable diagnostic element baseline')
    current, names = {}, {}
    for label, point, material, value in rows:
        key, point = str(int(label)), str(int(point))
        entry = ledger['elements'].get(key)
        if entry is None:
            raise RuntimeError('Diagnostic element absent from history: ' + key)
        if material == 'ACCEPTED_SOFTENED_NO_PEEQ':
            for sp, baseline in entry['points'].items():
                current[(key, sp)] = 0.0
                names[(key, sp)] = entry['materials'][sp]
            continue
        if point not in entry['points'] or _element_history_material(material) != entry['materials'][point]:
            raise RuntimeError('Diagnostic history section-point material mismatch')
        pair = (key, point)
        current[pair] = max(current.get(pair, 0.0), _element_history_number(value, 'segment PEEQ'))
        names[pair] = material
    expected = set((key, point) for key, entry in ledger['elements'].items() for point in entry['points'])
    if set(current) != expected:
        raise RuntimeError('Diagnostic cumulative history point coverage mismatch')
    cumulative, maxima, by_material = [], {}, {}
    for key, point in sorted(expected, key=lambda pair: (int(pair[0]), int(pair[1]))):
        value = float(ledger['elements'][key]['points'][point]) + current[(key, point)]
        material = names[(key, point)]
        cumulative.append((int(key), int(point), material, value))
        maxima[int(key)] = max(maxima.get(int(key), 0.0), value)
        by_material.setdefault(material, []).append(value)
    return cumulative, maxima, by_material


def element_history_accept(main_text, main_odb, main_frame, main_instance,
                           pretrial_state, cumulative_rows, provenance, main_geometry=None):
    import copy
    baseline = element_history_seed(main_text, pretrial_state)
    ledger = copy.deepcopy(baseline)
    if main_geometry is None:
        target = next(instance for name, instance in main_odb.rootAssembly.instances.items()
                      if str(name).upper() == str(main_instance).upper())
        elements = dict((int(element.label), tuple(element.connectivity)) for element in target.elements)
        deformed = REMESH.get_deformed_coordinates(main_odb, main_frame, main_instance)
    else:
        elements, deformed = main_geometry
    for key, entry in ledger['elements'].items():
        length = _element_history_length(deformed, elements[int(key)])
        entry['stretch'] = float(entry['stretch']) * length / float(entry['reference_length'])
        entry['reference_length'] = length
    for label, point, material, value in cumulative_rows:
        ledger['elements'][str(label)]['points'][str(point)] = _element_history_number(value, 'accepted PEEQ')
    ledger['mesh_role'] = 'ACCEPTED_FRAME'
    ledger['accepted_source'] = dict(provenance)
    return ledger


def element_history_remap(ledger, parent_elements, deformed_coords, child_connectivity,
                          new_nodes, uniform_spans, parent_to_children):
    """Use actual ordered arc intervals, not the uniform span's set representative."""
    import copy
    if ledger.get('mesh_role') != 'ACCEPTED_FRAME':
        raise RuntimeError('Remesh history requires one accepted paired frame')
    source = ledger['elements']
    for key, row in source.items():
        measured = _element_history_length(deformed_coords, parent_elements[int(key)])
        if abs(float(row['reference_length']) - measured) > max(1.0e-10, measured * 1.0e-8):
            raise RuntimeError('Accepted history and remesh source geometry differ: ' + key)
    mapping, uniform_parents = {}, set()
    for span in uniform_spans:
        parents, children = span['source_parent_elements'], span['children']
        if not span.get('source_polyline_vertices_preserved', False):
            raise RuntimeError('Element history requires preserved source vertices')
        bounds, position = [], 0.0
        for parent in parents:
            length = _element_history_length(deformed_coords, parent_elements[int(parent)])
            bounds.append((position, position + length, int(parent)))
            position += length
        child_position = 0.0
        for child in children:
            length = _element_history_length(new_nodes, child_connectivity[int(child)])
            end = child_position + length
            overlaps = [(parent, min(end, right) - max(child_position, left))
                        for left, right, parent in bounds
                        if min(end, right) - max(child_position, left) > max(1.0e-12, length * 1.0e-9)]
            if len(overlaps) != 1 or abs(overlaps[0][1] - length) > max(1.0e-10, length * 1.0e-8):
                raise RuntimeError('Remesh child spans distinct physical history parents')
            mapping[int(child)] = overlaps[0][0]
            child_position = end
        if abs(child_position - position) > max(1.0e-10, position * 1.0e-8):
            raise RuntimeError('Remesh history arc coverage changed')
        uniform_parents.update(int(parent) for parent in parents)
    for parent, children in parent_to_children.items():
        parent = int(parent)
        if parent not in uniform_parents:
            for child in children:
                mapping[int(child)] = parent
    result = copy.deepcopy(ledger)
    result['elements'] = {}
    used = set()
    for child, parent in mapping.items():
        if str(parent) not in source:
            continue
        row = copy.deepcopy(source[str(parent)])
        row['reference_length'] = _element_history_length(new_nodes, child_connectivity[child])
        row['physical_parent_element'] = parent
        result['elements'][str(child)] = row
        used.add(str(parent))
    if used != set(source):
        raise RuntimeError('Remesh dropped an AZ element history')
    result['generation'] = int(ledger.get('generation', 0)) + 1
    result['mesh_role'] = 'BASELINE'
    return result


def strip_diagnostic_plastic(text):
    """Remove Plastic and marked diagnostic-output blocks, leaving physics unchanged."""
    lines = _element_history_restore_input(text).splitlines(True)
    out, skipping, diagnostic_output = [], False, False
    for line in lines:
        if line.strip() == '** BEGIN_DIAGNOSTIC_PEEQ_OUTPUT':
            diagnostic_output = True
            continue
        if line.strip() == '** END_DIAGNOSTIC_PEEQ_OUTPUT':
            diagnostic_output = False
            continue
        if diagnostic_output:
            continue
        if LOCAL_SECTION.is_keyword(line):
            skipping = LOCAL_SECTION.parse_attrs(line)['__keyword__'] == '*PLASTIC'
        # Comments can delimit the next solver-only block (e.g. OXH MODEL).
        # Remove Plastic keywords/data, not those independent block markers.
        if not skipping or line.lstrip().startswith('**'):
            out.append(line)
    if diagnostic_output:
        raise RuntimeError('Unterminated diagnostic output block')
    return ''.join(out)


def diagnostic_file_sha256(path):
    import hashlib
    digest = hashlib.sha256()
    with open(path, 'rb') as stream:
        for chunk in iter(lambda: stream.read(1048576), b''):
            digest.update(chunk)
    return digest.hexdigest()


def diagnostic_write_json(path, value):
    import json
    with open(path, 'w') as stream:
        json.dump(value, stream, indent=2, sort_keys=True)


def prepare_diagnostic_pair(folder, job):
    """Preserve the current EP carrier and submit a Plastic-free main deck."""
    import os, json
    folder = os.path.abspath(folder)
    with open(os.path.join(folder, 'V58_CONFIG.json'), 'r') as stream:
        config = json.load(stream)
    if not config.get('diagnostic_peeq_enabled', False):
        return None
    manifest_path = os.path.join(folder, 'DIAGNOSTIC_' + job + '.json')
    diagnostic_folder = os.path.join(folder, 'PEEQ_DIAGNOSTIC', job)
    if os.path.exists(manifest_path) or os.path.exists(diagnostic_folder):
        raise RuntimeError('Refuse stale diagnostic job reuse: ' + job)
    main_input = os.path.join(folder, job + '.inp')
    state_path = os.path.join(folder, 'V48_STATE_' + job + '.json')
    if not os.path.isfile(state_path):
        state_path = os.path.join(folder, 'V60_STATE_' + job + '.json')
    with open(state_path, 'r') as stream:
        pretrial_state = json.load(stream)
    controller = pretrial_state.get('v82_controller_state', {})
    if local_postyield_pending_groups(controller, config):
        raise RuntimeError('Unapplied regional switch before paired solve')
    applied = controller.get('local_postyield_applied_groups', []) or []
    with open(main_input, 'rb') as stream:
        carrier = stream.read()
    main_text = strip_diagnostic_plastic(carrier)
    outer_x_hold_strip(main_text)  # Validate support markers before any solve.
    assert_linear_ep_input(main_text, config, applied, 'main structural input', role='MAIN_ELASTIC')
    if config.get('diagnostic_element_history_enabled', False):
        if not controller.get('diagnostic_element_history'):
            raise RuntimeError('Missing inherited diagnostic element baseline; refuse history reset')
        controller['diagnostic_element_history'] = element_history_seed(carrier, pretrial_state)
        pretrial_state['v82_controller_state'] = controller
        for prefix in ('V48_STATE_', 'V60_STATE_'):
            snapshot_path = os.path.join(folder, prefix + job + '.json')
            if os.path.isfile(snapshot_path):
                with open(snapshot_path, 'r') as stream:
                    snapshot = json.load(stream)
                snapshot.setdefault('v82_controller_state', {})['diagnostic_element_history'] = controller['diagnostic_element_history']
                diagnostic_write_json(snapshot_path, snapshot)
        carrier = element_history_diagnostic_input(main_text, pretrial_state, config)
    assert_linear_ep_input(carrier, config, applied, 'diagnostic carrier', role='DIAGNOSTIC_EP')
    if gui_compatible_input(main_text).replace('\r\n', '\n') != main_text.replace('\r\n', '\n'):
        raise RuntimeError('Paired main input is not GUI compatible')
    diagnostic_job = 'DIAG_' + job + '_EP'
    output_lines = ['** BEGIN_DIAGNOSTIC_PEEQ_OUTPUT', '*Output, field, frequency=1']
    for index in range(1, 16):
        output_lines.extend(['*Element Output, elset=AZ_L_sur_%02d, allsectionpts' % index, 'PEEQ'])
    output_lines.append('** END_DIAGNOSTIC_PEEQ_OUTPUT')
    diagnostic_lines, end_steps = [], 0
    newline = '\r\n' if '\r\n' in carrier else '\n'
    for line in carrier.splitlines(True):
        if line.strip().upper() == '*END STEP':
            end_steps += 1
            diagnostic_lines.append(newline.join(output_lines) + newline)
        diagnostic_lines.append(line)
    if end_steps != 1:
        raise RuntimeError('Diagnostic pairing requires exactly one load step')
    diagnostic_text = ''.join(diagnostic_lines)
    if strip_diagnostic_plastic(diagnostic_text) != main_text:
        raise RuntimeError('Diagnostic output changed the structural input')
    if config.get('diagnostic_element_history_enabled', False):
        validate_element_history_diagnostic(main_text, diagnostic_text, pretrial_state, config)
    os.makedirs(diagnostic_folder)
    # The feedback driver refreshes its live job-state JSON after solving.
    # Keep the exact submitted state immutable for later probe/report audits.
    state_snapshot = os.path.join(diagnostic_folder, 'MAIN_PRETRIAL_STATE.json')
    with open(state_path, 'rb') as stream:
        state_bytes = stream.read()
    with open(state_snapshot, 'wb') as stream:
        stream.write(state_bytes)
    diagnostic_input = os.path.join(diagnostic_folder, diagnostic_job + '.inp')
    with open(diagnostic_input, 'wb') as stream:
        stream.write(diagnostic_text)
    with open(main_input, 'wb') as stream:
        stream.write(main_text)
    manifest = {
        'format': 'ELASTIC_MAIN_DIAGNOSTIC_PEEQ_PAIR_1',
        'status': 'PREPARED', 'main_job': job,
        'main_input': main_input, 'main_input_sha256': diagnostic_file_sha256(main_input),
        'main_odb': os.path.join(folder, job + '.odb'),
        'diagnostic_job': diagnostic_job, 'diagnostic_folder': diagnostic_folder,
        'diagnostic_input': diagnostic_input,
        'diagnostic_input_sha256': diagnostic_file_sha256(diagnostic_input),
        'diagnostic_odb': os.path.join(diagnostic_folder, diagnostic_job + '.odb'),
        'pretrial_state': state_snapshot,
        'pretrial_state_source': os.path.abspath(state_path),
        'pretrial_state_sha256': diagnostic_file_sha256(state_snapshot),
        'applied_groups': sorted(applied),
        'only_input_difference': ('VERIFIED_ELEMENT_HISTORY_SECTIONS_MATERIALS_AND_PEEQ_OUTPUT'
            if config.get('diagnostic_element_history_enabled', False) else
            'PLASTIC_BLOCKS_AND_DIAGNOSTIC_PEEQ_OUTPUT_ONLY'),
        'diagnostic_peeq_all_section_points': True,
        'geometry_pressure_bc_step_identical': True,
        'diagnostic_response_committed_to_main': False,
        'main_constitutive_role': 'LINEAR_ELASTIC_ONLY',
        'diagnostic_constitutive_role': 'PEEQ_CLASSIFICATION_ONLY',
    }
    diagnostic_write_json(manifest_path, manifest)
    return manifest


class DiagnosticFrameUnavailable(RuntimeError):
    """No same-load converged pair exists; an earlier accepted pair may be used."""


def diagnostic_sta_evidence(path):
    """Retain terminal status and successful increment IDs, never failed attempts."""
    import math, re
    with open(path, 'r') as stream:
        text = stream.read().upper()
    success = 'THE ANALYSIS HAS COMPLETED SUCCESSFULLY' in text
    failed = 'THE ANALYSIS HAS NOT BEEN COMPLETED' in text
    if success == failed:
        raise RuntimeError('Missing or contradictory diagnostic-pair terminal status: ' + path)
    increments = {}
    for line in text.splitlines():
        fields = line.split()
        if len(fields) < 9 or not all(re.match(r'^\d+$', value) for value in fields[:6]):
            continue
        token = fields[7].replace('D', 'E')
        value = float(token)
        if math.isnan(value) or math.isinf(value) or value <= 0.0:
            continue
        mantissa, unused, exponent = token.partition('E')
        digits = len(mantissa.split('.')[1]) if '.' in mantissa else 0
        rounding = 0.500001 * (10.0 ** (int(exponent or '0') - digits))
        increments['%d:%d' % (int(fields[0]), int(fields[1]))] = [value, rounding]
    return {'completed': success, 'failed': failed, 'converged_increments': increments}


def diagnostic_pair_completed(folder, job):
    """A diagnostic-enabled feedback endpoint requires two immutable complete jobs."""
    import os, json
    with open(os.path.join(folder, 'V58_CONFIG.json'), 'r') as stream:
        enabled = json.load(stream).get('diagnostic_peeq_enabled', False)
    if not enabled:
        return True
    path = os.path.join(folder, 'DIAGNOSTIC_' + job + '.json')
    if not os.path.isfile(path):
        return False
    with open(path, 'r') as stream:
        pair = json.load(stream)
    if pair.get('status') != 'COMPLETE' or pair.get('main_job') != job:
        return False
    for key in ('main_input', 'main_odb', 'main_sta', 'diagnostic_input',
                'diagnostic_odb', 'diagnostic_sta', 'pretrial_state'):
        source = pair.get(key)
        if (not source or not os.path.isfile(source) or os.path.getsize(source) <= 0 or
                diagnostic_file_sha256(source) != pair.get(key + '_sha256')):
            raise RuntimeError('Completed diagnostic pair hash/file mismatch: ' + key)
    return all(diagnostic_sta_evidence(pair[role + '_sta'])['completed']
               for role in ('main', 'diagnostic'))


def run_diagnostic_after_main(folder, job, raw_run_callback):
    """Run sequentially, fail closed, and never use a diagnostic deformation."""
    import os, json
    folder = os.path.abspath(folder)
    with open(os.path.join(folder, 'V58_CONFIG.json'), 'r') as stream:
        config = json.load(stream)
    if not config.get('diagnostic_peeq_enabled', False):
        return None
    manifest_path = os.path.join(folder, 'DIAGNOSTIC_' + job + '.json')
    try:
        with open(manifest_path, 'r') as stream:
            manifest = json.load(stream)
        if manifest['status'] != 'PREPARED':
            raise RuntimeError('Diagnostic pair was already used: ' + job)
        if not os.path.isfile(manifest['main_odb']) or os.path.getsize(manifest['main_odb']) <= 0:
            # No main frame exists to accept; let the original main failure path
            # report its solver error, without fabricating diagnostic readiness.
            manifest['status'] = 'NO_MAIN_ODB'
            diagnostic_write_json(manifest_path, manifest)
            return manifest
        for role in ('main', 'diagnostic'):
            if diagnostic_file_sha256(manifest[role + '_input']) != manifest[role + '_input_sha256']:
                raise RuntimeError('Paired input changed before diagnostic: ' + role)
        if diagnostic_file_sha256(manifest['pretrial_state']) != manifest['pretrial_state_sha256']:
            raise RuntimeError('Pretrial state changed before diagnostic solve')
        if diagnostic_file_sha256(manifest['pretrial_state_source']) != manifest['pretrial_state_sha256']:
            raise RuntimeError('Live pretrial state changed before diagnostic solve')
        with open(manifest['diagnostic_input'], 'rb') as stream:
            diagnostic_text = stream.read()
        with open(manifest['main_input'], 'rb') as stream:
            main_text = stream.read()
        if strip_diagnostic_plastic(diagnostic_text) != main_text:
            raise RuntimeError('Main/diagnostic non-plastic input mismatch')
        manifest['main_odb_sha256'] = diagnostic_file_sha256(manifest['main_odb'])
        manifest['main_sta'] = os.path.splitext(manifest['main_input'])[0] + '.sta'
        manifest['main_status_evidence'] = diagnostic_sta_evidence(manifest['main_sta'])
        manifest['main_sta_sha256'] = diagnostic_file_sha256(manifest['main_sta'])
        command = '{0} job={1} input="{2}" interactive cpus={3} gpus={4} mp_mode={5}'.format(
            config.get('abaqus_command', 'abaqus'), manifest['diagnostic_job'],
            os.path.basename(manifest['diagnostic_input']), int(config.get('abaqus_cpus', 2)),
            int(config.get('abaqus_gpus', 0)), config.get('abaqus_mp_mode', 'threads'))
        manifest['status'] = 'RUNNING'
        diagnostic_write_json(manifest_path, manifest)
        rc = raw_run_callback(command, manifest['diagnostic_folder'], manifest['diagnostic_job'])
        manifest['diagnostic_sta'] = os.path.splitext(manifest['diagnostic_input'])[0] + '.sta'
        manifest['diagnostic_status_evidence'] = diagnostic_sta_evidence(manifest['diagnostic_sta'])
        manifest['diagnostic_sta_sha256'] = diagnostic_file_sha256(manifest['diagnostic_sta'])
        if diagnostic_file_sha256(manifest['main_odb']) != manifest['main_odb_sha256']:
            raise RuntimeError('Main ODB changed during diagnostic solve')
        if diagnostic_file_sha256(manifest['main_sta']) != manifest['main_sta_sha256']:
            raise RuntimeError('Main status changed during diagnostic solve')
        if diagnostic_file_sha256(manifest['pretrial_state']) != manifest['pretrial_state_sha256']:
            raise RuntimeError('Pretrial state changed during diagnostic solve')
        if diagnostic_file_sha256(manifest['pretrial_state_source']) != manifest['pretrial_state_sha256']:
            raise RuntimeError('Live pretrial state changed during diagnostic solve')
        manifest['diagnostic_return_code'] = rc
        usable = (os.path.isfile(manifest['diagnostic_odb']) and
                  os.path.getsize(manifest['diagnostic_odb']) > 0)
        if usable:
            manifest['diagnostic_odb_sha256'] = diagnostic_file_sha256(manifest['diagnostic_odb'])
        completed = all(manifest[role + '_status_evidence']['completed']
                        for role in ('main', 'diagnostic'))
        progressed = all(manifest[role + '_status_evidence']['converged_increments']
                         for role in ('main', 'diagnostic'))
        if completed and not (usable and progressed):
            raise RuntimeError('Completed pair lacks nonempty ODB or converged increments')
        manifest['status'] = ('COMPLETE' if completed else
                              'PARTIAL' if usable and progressed else 'UNAVAILABLE')
        manifest['recovery_rule'] = 'EXACT_CONVERGED_SAME_LOAD_PAIR_OR_PRIOR_ACCEPTED_COMPLETE_PAIR'
        diagnostic_write_json(manifest_path, manifest)
        return manifest
    except Exception as error:
        if 'manifest' in locals():
            manifest['status'] = 'FAIL'
            manifest['error'] = str(error)
            diagnostic_write_json(manifest_path, manifest)
        failure = {'status': 'DIAGNOSTIC_FAILURE', 'main_job': job,
                   'manifest': manifest_path, 'message': str(error),
                   'accepted_main_state_changed': False}
        diagnostic_write_json(os.path.join(folder, 'DIAGNOSTIC_FAILURE.json'), failure)
        raise


def _build_controller():
    import copy
    import math

    PHASE_COUPLED = 'COUPLED_PREPLASTIC'
    PHASE_SUPPORT = 'SUPPORT_FINISH'
    PHASE_SERIAL_PRE = 'SERIAL_PREYIELD_PRIORITY'
    PHASE_SERIAL_ALL = 'SERIAL_ALL_PLASTIC_ROUND_ROBIN'
    PHASE_COMPLETE = 'COMPLETE'

    GLOBAL_POSTYIELD_LINEAR_MODE = \
        'GLOBAL_LINEAR_ELASTIC_AFTER_ALL_AZ_PEEQ_ONSET'

    PLASTIC_AZ_GROUPS = ['AZ_%02d' % i for i in range(1, 16)]
    PEDI_LINEAGE_AZ_GROUPS = []
    SUPPORT_GROUPS = PEDI_LINEAGE_AZ_GROUPS + ['PEDI_01', 'PEDI_02', 'TOP']
    ALL_AZ_GROUPS = ['AZ_%02d' % i for i in range(1, 16)]
    ALL_GROUPS = ALL_AZ_GROUPS + ['PEDI_01', 'PEDI_02', 'TOP']


    def _ordered_unique(items):
        out = []
        seen = set()
        for item in items:
            if item in seen:
                continue
            seen.add(item)
            out.append(item)
        return out


    def _bool_map(source, keys, default=False):
        out = {}
        source = source or {}
        for key in keys:
            out[key] = bool(source.get(key, default))
        return out


    def controller_config(config):
        cfg = dict((config or {}).get('v82_serial_controller', {}) or {})
        if synchronized_az_policy(config)['enabled']:
            # Synchronize load commands without changing physical material or
            # first-yield detection membership. Retries reduce the whole batch.
            cfg['global_postyield_hold_ready_az_command'] = False
            cfg['global_postyield_hold_support_during_sync'] = False
            cfg['parallel_failure_isolation_retry_threshold'] = 0
            cfg['parallel_peeq_stall_localization_enabled'] = False
        plastic_groups = list(cfg.get('plastic_groups', PLASTIC_AZ_GROUPS))
        peeq_control_role = str(cfg.get(
            'peeq_control_role', 'REMESH_PROGRESS_GATE')).strip().upper()
        if peeq_control_role not in (
                'REMESH_PROGRESS_GATE', 'ONSET_DETECTION_ONLY', 'DISABLED'):
            raise RuntimeError(
                'Unsupported peeq_control_role: ' + repr(peeq_control_role))
        peeq_onset_detection_only = (
            peeq_control_role in ('ONSET_DETECTION_ONLY', 'DISABLED'))
        if peeq_control_role == 'DISABLED' and not no_plastic_material_model(config):
            raise RuntimeError('PEEQ DISABLED requires a no-plastic material mode')
        if no_plastic_material_model(config) and (
                peeq_control_role != 'DISABLED' or cfg.get('global_postyield_sync_enabled')):
            raise RuntimeError('No-plastic reference must disable PEEQ and material transition')
        explicit_min_peeq = max(0.0, float(cfg.get(
            'serial_remesh_min_incremental_peeq_all_trial_groups', 0.0)))
        min_peeq_ratio = max(0.0, float(cfg.get(
            'serial_remesh_min_peeq_to_restart_elastic_ratio', 0.0)))
        min_peeq_ratio_by_region_raw = dict(cfg.get(
            'serial_remesh_min_peeq_to_restart_elastic_ratio_by_region', {}) or {})
        restart_elastic_strain = max(0.0, float((config or {}).get(
            'restart_yield_elastic_strain', 0.01)))
        restart_by_region_raw = dict((config or {}).get(
            'restart_yield_elastic_strain_by_region', {}) or {})
        explicit_by_region_raw = dict(cfg.get(
            'serial_remesh_min_incremental_peeq_by_region', {}) or {})
        if peeq_onset_detection_only:
            # PEEQ remains available to detect and audit entry into the local
            # post-yield tangent branch, but it must not delay an otherwise safe,
            # converged accepted-state remesh.
            explicit_min_peeq = 0.0
            min_peeq_ratio = 0.0
            min_peeq_ratio_by_region_raw = {}
            explicit_by_region_raw = {}
        restart_by_region = {}
        min_peeq_ratio_by_region = {}
        min_peeq_by_region = {}
        for group in plastic_groups:
            regional_restart = max(0.0, float(restart_by_region_raw.get(
                group, restart_by_region_raw.get(group.upper(),
                                                 restart_elastic_strain))))
            regional_explicit = max(0.0, float(explicit_by_region_raw.get(
                group, explicit_by_region_raw.get(group.upper(), 0.0))))
            regional_ratio = max(0.0, float(min_peeq_ratio_by_region_raw.get(
                group, min_peeq_ratio_by_region_raw.get(group.upper(),
                                                         min_peeq_ratio))))
            restart_by_region[group] = regional_restart
            min_peeq_ratio_by_region[group] = regional_ratio
            if regional_explicit > 0.0:
                min_peeq_by_region[group] = regional_explicit
            elif explicit_min_peeq > 0.0:
                min_peeq_by_region[group] = explicit_min_peeq
            else:
                min_peeq_by_region[group] = regional_ratio * regional_restart
        try:
            serial_successes_before_remesh = max(
                1, int(cfg.get('serial_successes_before_remesh', 1)))
        except Exception:
            serial_successes_before_remesh = 1
        try:
            serial_success_step_recovery_interval = max(
                1, int(cfg.get('serial_success_step_recovery_interval', 10)))
        except Exception:
            serial_success_step_recovery_interval = 10
        serial_success_step_recovery_factor = max(
            1.0, float(cfg.get('serial_success_step_recovery_factor', 1.0)))
        serial_success_step_recovery_cap = min(
            0.1, max(
                float(cfg.get('serial_min_lambda_increment', 0.00125)),
                float(cfg.get('serial_success_step_recovery_cap', 0.005))))
        serial_loading_mode = str(cfg.get(
            'serial_loading_mode', 'SINGLE_AZ_ROUND_ROBIN')).strip().upper()
        if serial_loading_mode not in (
                'SINGLE_AZ_ROUND_ROBIN', 'ALL_AZ_INDEPENDENT_FEEDBACK'):
            raise RuntimeError(
                'Unsupported serial_loading_mode: ' + repr(serial_loading_mode))
        try:
            parallel_failure_isolation_retry_threshold = max(
                0, int(cfg.get('parallel_failure_isolation_retry_threshold', 0)))
        except Exception:
            parallel_failure_isolation_retry_threshold = 0
        try:
            parallel_peeq_stall_localization_success_threshold = max(
                serial_successes_before_remesh,
                int(cfg.get(
                    'parallel_peeq_stall_localization_success_threshold',
                    2 * serial_successes_before_remesh)))
        except Exception:
            parallel_peeq_stall_localization_success_threshold = \
                2 * serial_successes_before_remesh
        balanced_postplastic = bool(cfg.get(
            'balanced_postplastic_loading_enabled', False))
        postyield_material_mode = str((config or {}).get(
            'postyield_material_mode', '')).strip().upper()
        global_postyield_sync = bool(cfg.get(
            'global_postyield_sync_enabled',
            postyield_material_mode == GLOBAL_POSTYIELD_LINEAR_MODE))
        if global_postyield_sync and \
                postyield_material_mode != GLOBAL_POSTYIELD_LINEAR_MODE:
            raise RuntimeError(
                'global_postyield_sync_enabled requires postyield_material_mode=' +
                GLOBAL_POSTYIELD_LINEAR_MODE)
        balanced_groups = list(cfg.get(
            'balanced_postplastic_groups', ALL_GROUPS))
        invalid_balanced_groups = [
            group for group in balanced_groups if group not in ALL_GROUPS]
        if invalid_balanced_groups:
            raise RuntimeError(
                'Invalid balanced_postplastic_groups: ' +
                repr(invalid_balanced_groups))
        missing_balanced_groups = [
            group for group in ALL_GROUPS if group not in balanced_groups]
        if balanced_postplastic and missing_balanced_groups:
            raise RuntimeError(
                'V88 balanced postplastic loading must include every controlled '
                'group; missing=' + repr(missing_balanced_groups))
        return {
            'enabled': bool(cfg.get('enabled', True)),
            'peeq_control_role': peeq_control_role,
            'peeq_onset_detection_only': peeq_onset_detection_only,
            'preplastic_increment': float(cfg.get('preplastic_lambda_increment', config.get('lambda_increment', 0.1))),
            'support_increment': float(cfg.get('support_lambda_increment', config.get('lambda_increment', 0.1))),
            'serial_increment': float((config or {}).get('plastic_round_robin_microstep', cfg.get('serial_lambda_increment', 0.02))),
            'serial_retry_increment': float(cfg.get('serial_retry_lambda_increment', 0.01)),
            'serial_retry_reduction_factor': float(cfg.get('serial_retry_reduction_factor', 0.5)),
            'serial_min_increment': float(cfg.get('serial_min_lambda_increment', 0.00125)),
            'serial_max_retries': int(cfg.get('serial_max_retries_per_microstep', 8)),
            'serial_identical_min_retry_limit': max(
                1, int(cfg.get('serial_identical_min_retry_limit', 2))),
            'serial_successes_before_remesh': serial_successes_before_remesh,
            'serial_success_step_recovery_enabled': bool(cfg.get(
                'serial_success_step_recovery_enabled', False)),
            'serial_success_step_recovery_interval':
                serial_success_step_recovery_interval,
            'serial_success_step_recovery_factor':
                serial_success_step_recovery_factor,
            'serial_success_step_recovery_cap':
                serial_success_step_recovery_cap,
            'serial_remesh_requires_current_plastic_progress': (
                False if peeq_onset_detection_only else bool(cfg.get(
                    'serial_remesh_requires_current_plastic_progress_all_trial_groups',
                    False))),
            'serial_remesh_plastic_progress_requires_positive_applied_pressure': bool(
                cfg.get(
                    'serial_remesh_plastic_progress_requires_positive_applied_pressure',
                    True)),
            'serial_remesh_positive_applied_pressure_epsilon_MPa': max(
                0.0, float(cfg.get(
                    'serial_remesh_positive_applied_pressure_epsilon_MPa',
                    1.0e-12))),
            'peeq_detection_tolerance': max(
                0.0, float((config or {}).get('peeq_tolerance', 1.0e-6))),
            'serial_preyield_zero_peeq_continue_without_remesh_enabled': bool(
                cfg.get(
                    'serial_preyield_zero_peeq_continue_without_remesh_enabled',
                    False)),
            'serial_zero_applied_pressure_peeq_deadlock_release_enabled': bool(
                cfg.get(
                    'serial_zero_applied_pressure_peeq_deadlock_release_enabled',
                    False)),
            'serial_remesh_min_incremental_peeq': (
                explicit_min_peeq if explicit_min_peeq > 0.0 else
                min_peeq_ratio * restart_elastic_strain),
            'serial_remesh_min_incremental_peeq_by_region': min_peeq_by_region,
            'serial_remesh_min_incremental_peeq_resolution_policy':
                'POSITIVE_ABSOLUTE_THEN_RATIO_FALLBACK',
            'serial_remesh_min_peeq_to_restart_elastic_ratio': min_peeq_ratio,
            'serial_remesh_min_peeq_to_restart_elastic_ratio_by_region':
                min_peeq_ratio_by_region,
            'restart_yield_elastic_strain_by_region': restart_by_region,
            'serial_loading_mode': serial_loading_mode,
            'parallel_plastic_az': serial_loading_mode == 'ALL_AZ_INDEPENDENT_FEEDBACK',
            'parallel_failure_isolation_retry_threshold': parallel_failure_isolation_retry_threshold,
            'parallel_failure_isolation_holds_other_accepted_pressures': bool(
                cfg.get(
                    'parallel_failure_isolation_holds_other_accepted_pressures',
                    True)),
            'parallel_peeq_stall_localization_enabled': (
                False if peeq_onset_detection_only else bool(cfg.get(
                    'parallel_peeq_stall_localization_enabled', False))),
            'parallel_peeq_stall_localization_success_threshold':
                parallel_peeq_stall_localization_success_threshold,
            'target_lambda': float(config.get('target_lambda', 1.0)),
            'equivalent_lambda_band_completion_enabled': bool(cfg.get(
                'equivalent_lambda_band_completion_enabled', False)),
            'equivalent_lambda_completion_lower_limit': min(
                float(config.get('target_lambda', 1.0)),
                max(0.0, float(cfg.get(
                    'equivalent_lambda_completion_lower_limit',
                    config.get('target_lambda', 1.0))))),
            'equivalent_lambda_acceptance_upper_limit': max(
                float(config.get('target_lambda', 1.0)),
                float(cfg.get('equivalent_lambda_acceptance_upper_limit',
                              config.get('target_lambda', 1.0)))),
            'equivalent_lambda_acceptance_epsilon': max(
                0.0, float(cfg.get(
                    'equivalent_lambda_acceptance_epsilon', 0.0))),
            'overshoot_rejection_trial_advanced_groups_only': bool(cfg.get(
                'overshoot_rejection_trial_advanced_groups_only', False)),
            'overshoot_rejection_command_delta_epsilon': max(
                0.0, float(cfg.get(
                    'overshoot_rejection_command_delta_epsilon', 1.0e-12))),
            'overshoot_rejection_applied_pressure_epsilon_MPa': max(
                0.0, float(cfg.get(
                    'overshoot_rejection_applied_pressure_epsilon_MPa',
                    1.0e-12))),
            'overshoot_relative_tolerance': float(cfg.get('overshoot_relative_tolerance', 0.03)),
            'promote_equivalent_lambda_into_command_lambda': bool(
                cfg.get('promote_equivalent_lambda_into_command_lambda', False)),
            'plastic_groups': plastic_groups,
            'support_groups': list(cfg.get('support_groups', SUPPORT_GROUPS)),
            'balanced_postplastic_loading': balanced_postplastic,
            'balanced_postplastic_groups': balanced_groups,
            'balanced_max_lambda_spread': max(
                0.0, float(cfg.get('balanced_max_lambda_spread', 0.1))),
            'balanced_support_increment': max(
                0.0, float(cfg.get(
                    'balanced_support_lambda_increment',
                    cfg.get('support_lambda_increment',
                            config.get('lambda_increment', 0.1))))),
            'postyield_material_mode': postyield_material_mode,
            'global_postyield_sync_enabled': global_postyield_sync,
            'global_postyield_hold_ready_az_command': bool(cfg.get(
                'global_postyield_hold_ready_az_command', True)),
            'global_postyield_hold_support_during_sync': bool(cfg.get(
                'global_postyield_hold_support_during_sync', True)),
            'global_postyield_disable_periodic_remesh_after_transition': bool(
                cfg.get(
                    'global_postyield_disable_periodic_remesh_after_transition',
                    True)),
        }


    def initial_state(config=None):
        cfg = controller_config(config or {})
        increment_groups = list(cfg['plastic_groups'])
        if cfg['balanced_postplastic_loading']:
            increment_groups += list(cfg['support_groups'])
        return {
            'format': 'V82_SERIAL_CONTROLLER_STATE_1',
            'phase': PHASE_COUPLED,
            'plastic_started_by_region': _bool_map({}, cfg['plastic_groups']),
            'local_postyield_applied_groups': [],
            'local_postyield_pending_groups': [],
            'global_postyield_sync_enabled': bool(
                cfg['global_postyield_sync_enabled']),
            'global_postyield_transition_requested': False,
            'global_postyield_transition_ready_groups': [],
            'global_postyield_transition_waiting_groups': list(
                cfg['plastic_groups']),
            'global_postyield_transition_groups': [],
            'global_postyield_transition_exempt_groups': [],
            'global_postyield_transition_reason': None,
            'first_plastic_detected': False,
            'first_plastic_region': None,
            'serial_round_robin_cursor': 2,
            'serial_increment_current': cfg['serial_increment'],
            'serial_increment_by_region': dict(
                (g, (cfg['balanced_support_increment']
                     if g in cfg['support_groups'] else cfg['serial_increment']))
                for g in increment_groups),
            'serial_preyield_command_floor_by_region': dict(
                (g, 0.0) for g in cfg['plastic_groups']),
            'last_active_group': None,
            'trial_active_group': None,
            'trial_previous_lambda': None,
            'trial_command_lambda': None,
            'trial_active_groups': [],
            'trial_balanced_support_groups': [],
            'trial_previous_lambda_by_region': {},
            'trial_command_lambda_by_region': {},
            'balanced_postplastic_accepted_floor': None,
            'balanced_postplastic_trial_cap': None,
            'last_transition_reason': 'INITIAL',
            'controlled_remesh_count': 0,
            'overshoot_retry_count': 0,
            'equivalent_lambda_promotion_count': 0,
            'last_equivalent_lambda_promotion_by_region': {},
            'equivalent_target_complete_by_region': _bool_map(
                {}, cfg['plastic_groups']),
            'last_equivalent_band_completion_groups': [],
            'support_fractional_progress_count': 0,
            'support_fractional_progress_last': {},
            'equivalent_lambda_promotion_policy': (
                'CONVERGED_FINAL_EQUIVALENT_UP_TO_CONFIGURED_UPPER_CLAMP_TARGET'),
            'correction_needed_groups': [],
            'resume_trial_on_next_stage': False,
            'serial_retry_pending': False,
            'serial_retry_active_group': None,
            'serial_retry_count_current': 0,
            'serial_retry_reason': None,
            'serial_retry_source_stage': None,
            'serial_last_min_retry_signature': None,
            'serial_identical_min_retry_count': 0,
            'synchronized_az_leader_hold_groups': [],
            'synchronized_az_leader_hold_events': [],
            'serial_success_count_by_region': dict((g, 0) for g in cfg['plastic_groups']),
            'serial_success_step_recovery_streak': 0,
            'serial_success_step_recovery_last_changes': {},
            'serial_continue_same_active': False,
            'serial_continue_active_group': None,
            'serial_batch_last_active_group': None,
            'serial_batch_last_success_count': 0,
            'serial_batch_last_required_successes': cfg['serial_successes_before_remesh'],
            'serial_batch_last_remesh_triggered': False,
            'serial_batch_last_next_group': None,
            'serial_batch_last_plastic_progress_ready': True,
            'serial_batch_last_missing_plastic_progress_groups': [],
            'serial_batch_last_plastic_progress_required_groups': [],
            'serial_batch_last_zero_applied_pressure_exempt_groups': [],
            'serial_batch_last_all_unfinished_zero_pressure_exempt': False,
            'serial_batch_last_preyield_zero_peeq_groups': [],
            'serial_batch_last_preyield_continue_without_remesh': False,
            'serial_batch_last_target_complete_peeq_exempt_groups': [],
            'serial_batch_last_applied_pressure_by_region': {},
            'serial_batch_last_required_incremental_peeq_by_region': dict(
                cfg['serial_remesh_min_incremental_peeq_by_region']),
            'parallel_isolation_failure_count_by_region': dict(
                (g, 0) for g in cfg['plastic_groups']),
            'parallel_peeq_localization_active': False,
            'parallel_peeq_localization_group': None,
            'parallel_peeq_localization_trigger_success_count': 0,
            'parallel_peeq_localization_trigger_missing_groups': [],
            'parallel_peeq_localization_reason': None,
            'balanced_localization_release_count': 0,
            'balanced_localization_release_last': {},
        }


    def normalize_state(state, config=None):
        cfg = controller_config(config or {})
        out = initial_state(config or {})
        if state:
            out.update(state)
        out['plastic_started_by_region'] = _bool_map(
            out.get('plastic_started_by_region', {}), cfg['plastic_groups'])
        out['local_postyield_applied_groups'] = sorted(set(
            out.get('local_postyield_applied_groups', []) or []))
        out['local_postyield_pending_groups'] = local_postyield_pending_groups(out, config or {})
        out['global_postyield_sync_enabled'] = bool(
            cfg['global_postyield_sync_enabled'])
        out['global_postyield_transition_requested'] = bool(out.get(
            'global_postyield_transition_requested', False))
        ready_groups = [
            group for group in cfg['plastic_groups']
            if bool(out['plastic_started_by_region'].get(group, False))]
        out['global_postyield_transition_ready_groups'] = ready_groups
        out['global_postyield_transition_waiting_groups'] = [
            group for group in cfg['plastic_groups'] if group not in ready_groups]
        transition_groups = [
            group for group in (out.get(
                'global_postyield_transition_groups', []) or [])
            if group in cfg['plastic_groups']]
        transition_exempt_groups = [
            group for group in (out.get(
                'global_postyield_transition_exempt_groups', []) or [])
            if group in cfg['plastic_groups'] and group not in transition_groups]
        if (out['global_postyield_transition_requested'] and
                not transition_groups and
                len(ready_groups) == len(cfg['plastic_groups'])):
            # Backward-compatible normalization for accepted all-ready states
            # written before the explicit transition-group fields existed.
            transition_groups = list(ready_groups)
        out['global_postyield_transition_groups'] = transition_groups
        out['global_postyield_transition_exempt_groups'] = \
            transition_exempt_groups
        phase = str(out.get('phase', PHASE_COUPLED)).upper()
        allowed = [PHASE_COUPLED, PHASE_SUPPORT, PHASE_SERIAL_PRE, PHASE_SERIAL_ALL, PHASE_COMPLETE]
        if phase not in allowed:
            phase = PHASE_COUPLED
        out['phase'] = phase
        try:
            out['serial_round_robin_cursor'] = int(out.get('serial_round_robin_cursor', 2))
        except Exception:
            out['serial_round_robin_cursor'] = 2
        try:
            out['serial_increment_current'] = float(out.get('serial_increment_current', cfg['serial_increment']))
        except Exception:
            out['serial_increment_current'] = cfg['serial_increment']
        raw_steps = out.get('serial_increment_by_region', {}) or {}
        step_map = {}
        increment_groups = list(cfg['plastic_groups'])
        if cfg['balanced_postplastic_loading']:
            increment_groups += list(cfg['support_groups'])
        for group in increment_groups:
            default_increment = (
                cfg['balanced_support_increment']
                if group in cfg['support_groups'] else cfg['serial_increment'])
            try:
                value = float(raw_steps.get(group, default_increment))
            except Exception:
                value = default_increment
            step_map[group] = max(float(cfg['serial_min_increment']), value)
        out['serial_increment_by_region'] = step_map
        raw_preyield_floors = out.get(
            'serial_preyield_command_floor_by_region', {}) or {}
        preyield_floor_map = {}
        for group in cfg['plastic_groups']:
            try:
                value = float(raw_preyield_floors.get(group, 0.0))
            except Exception:
                value = 0.0
            preyield_floor_map[group] = min(
                float(cfg['target_lambda']), max(0.0, value))
        out['serial_preyield_command_floor_by_region'] = preyield_floor_map
        raw_counts = out.get('serial_success_count_by_region', {}) or {}
        count_map = {}
        for group in cfg['plastic_groups']:
            try:
                value = int(raw_counts.get(group, 0))
            except Exception:
                value = 0
            count_map[group] = max(0, value)
        out['serial_success_count_by_region'] = count_map
        try:
            out['serial_success_step_recovery_streak'] = max(
                0, int(out.get('serial_success_step_recovery_streak', 0)))
        except Exception:
            out['serial_success_step_recovery_streak'] = 0
        out['serial_success_step_recovery_last_changes'] = dict(
            out.get('serial_success_step_recovery_last_changes', {}) or {})
        raw_isolation_counts = out.get(
            'parallel_isolation_failure_count_by_region', {}) or {}
        isolation_count_map = {}
        for group in cfg['plastic_groups']:
            try:
                value = int(raw_isolation_counts.get(group, 0))
            except Exception:
                value = 0
            isolation_count_map[group] = max(0, value)
        out['parallel_isolation_failure_count_by_region'] = isolation_count_map
        out['parallel_peeq_localization_active'] = bool(
            out.get('parallel_peeq_localization_active', False))
        localization_group = out.get('parallel_peeq_localization_group')
        if out['parallel_peeq_localization_active']:
            if localization_group not in cfg['plastic_groups']:
                raise RuntimeError(
                    'parallel PEEQ localization requires a valid group: {0!r}'.format(
                        localization_group))
        else:
            out['parallel_peeq_localization_group'] = None
        try:
            out['parallel_peeq_localization_trigger_success_count'] = max(
                0, int(out.get(
                    'parallel_peeq_localization_trigger_success_count', 0)))
        except Exception:
            out['parallel_peeq_localization_trigger_success_count'] = 0
        localization_missing = list(out.get(
            'parallel_peeq_localization_trigger_missing_groups', []) or [])
        out['parallel_peeq_localization_trigger_missing_groups'] = [
            group for group in localization_missing
            if group in cfg['plastic_groups']]
        try:
            out['serial_retry_count_current'] = int(out.get('serial_retry_count_current', 0))
        except Exception:
            out['serial_retry_count_current'] = 0
        out['serial_retry_pending'] = bool(out.get('serial_retry_pending', False))
        retry_active = out.get('serial_retry_active_group')
        if out['serial_retry_pending']:
            if retry_active not in cfg['plastic_groups']:
                raise RuntimeError(
                    'serial_retry_pending requires a valid serial_retry_active_group: {0!r}'.format(
                        retry_active))
        else:
            out['serial_retry_active_group'] = None
        out['serial_continue_same_active'] = bool(
            out.get('serial_continue_same_active', False))
        sync_policy = synchronized_az_policy(config)
        sync_holds = list(out.get('synchronized_az_leader_hold_groups', []) or [])
        out['synchronized_az_leader_hold_groups'] = [
            group for group in sync_holds if group in sync_policy.get('groups', [])]
        out['synchronized_az_leader_hold_events'] = list(
            out.get('synchronized_az_leader_hold_events', []) or [])
        continue_active = out.get('serial_continue_active_group')
        if out['serial_continue_same_active']:
            if continue_active not in cfg['plastic_groups']:
                raise RuntimeError(
                    'serial_continue_same_active requires a valid '
                    'serial_continue_active_group: {0!r}'.format(continue_active))
            if (out['serial_retry_pending'] and
                    retry_active != continue_active):
                raise RuntimeError(
                    'Serial retry/continue active groups disagree: retry={0!r}, '
                    'continue={1!r}'.format(retry_active, continue_active))
        else:
            out['serial_continue_active_group'] = None
        trial_active = out.get('trial_active_group')
        if trial_active is not None and trial_active not in cfg['plastic_groups']:
            raise RuntimeError('Serial trial active group is invalid: ' + repr(trial_active))
        trial_active_groups = list(out.get('trial_active_groups', []) or [])
        invalid_trial_groups = [g for g in trial_active_groups if g not in cfg['plastic_groups']]
        if invalid_trial_groups:
            raise RuntimeError('Parallel serial trial groups are invalid: ' + repr(invalid_trial_groups))
        out['trial_active_groups'] = trial_active_groups
        balanced_support_groups = list(
            out.get('trial_balanced_support_groups', []) or [])
        invalid_balanced_support = [
            group for group in balanced_support_groups
            if group not in cfg['support_groups']]
        if invalid_balanced_support:
            raise RuntimeError(
                'Balanced support trial groups are invalid: ' +
                repr(invalid_balanced_support))
        out['trial_balanced_support_groups'] = balanced_support_groups
        return out


    def update_plastic_from_probe(state, probe_region_state, config=None):
        if no_plastic_material_model(config) and (
                (state or {}).get('first_plastic_detected') or
                any(((state or {}).get('plastic_started_by_region', {}) or {}).values()) or
                (state or {}).get('local_postyield_applied_groups')):
            raise RuntimeError('Plastic/softening history is not valid in the no-plastic reference')
        out = normalize_state(state, config)
        if no_plastic_material_model(config):
            if out.get('first_plastic_detected') or any(out['plastic_started_by_region'].values()):
                raise RuntimeError('Plastic history is not valid in the no-plastic reference')
            return out
        for group in controller_config(config or {})['plastic_groups']:
            row = (probe_region_state or {}).get(group, {}) or {}
            if bool(row.get('plastic_started_after', row.get('plastic_started', False))):
                out['plastic_started_by_region'][group] = True
                if not out.get('first_plastic_detected'):
                    out['first_plastic_detected'] = True
                    out['first_plastic_region'] = group
        return out


    def all_plastic_started(state, config=None):
        state = normalize_state(state, config)
        groups = controller_config(config or {})['plastic_groups']
        if all(bool(state['plastic_started_by_region'].get(g, False))
               for g in groups):
            return True
        # An AZ that reached the accepted command/equivalent target while PEEQ
        # remained exactly zero is physically elastic, not a failed plastic AZ.
        # Once the one-time transition explicitly records that exemption, it is
        # settled for synchronization only; it is never marked plastic or softened.
        if state.get('global_postyield_transition_requested', False):
            exempt = set(state.get(
                'global_postyield_transition_exempt_groups', []) or [])
            return all(
                bool(state['plastic_started_by_region'].get(group, False)) or
                group in exempt
                for group in groups)
        return False


    def global_postyield_sync_waiting(state, config=None):
        cfg = controller_config(config or {})
        if not cfg['global_postyield_sync_enabled']:
            return False
        state = normalize_state(state, config)
        return not all(bool(state['plastic_started_by_region'].get(group, False))
                       for group in cfg['plastic_groups'])


    def global_postyield_transition_pending(state, config=None):
        cfg = controller_config(config or {})
        if not cfg['global_postyield_sync_enabled']:
            return False
        state = normalize_state(state, config)
        return bool(
            all(bool(state['plastic_started_by_region'].get(group, False))
                for group in cfg['plastic_groups']) and
            not state.get('global_postyield_transition_requested', False))


    def support_complete(group_lambdas, config=None, tolerance=1.0e-12):
        cfg = controller_config(config or {})
        target = cfg['target_lambda']
        return all(float(group_lambdas.get(g, 0.0)) >= target - tolerance for g in cfg['support_groups'])


    def plastic_az_complete(group_lambdas, config=None, tolerance=1.0e-12):
        cfg = controller_config(config or {})
        target = cfg['target_lambda']
        return all(float(group_lambdas.get(g, 0.0)) >= target - tolerance for g in cfg['plastic_groups'])


    def balanced_groups_complete(group_lambdas, config=None, tolerance=1.0e-12):
        cfg = controller_config(config or {})
        target = cfg['target_lambda']
        return all(
            float(group_lambdas.get(group, 0.0)) >= target - tolerance
            for group in cfg['balanced_postplastic_groups'])


    def choose_serial_active(group_lambdas, state, config=None):
        cfg = controller_config(config or {})
        state = normalize_state(state, config)
        target = cfg['target_lambda']
        corrections = set(state.get('correction_needed_groups', []) or [])
        not_done = [g for g in cfg['plastic_groups']
                    if float(group_lambdas.get(g, 0.0)) < target - 1.0e-12 or g in corrections]
        if (cfg['global_postyield_sync_enabled'] and
                state.get('phase') == PHASE_SERIAL_PRE and
                cfg['global_postyield_hold_ready_az_command']):
            # An AZ that has latched accepted PEEQ onset keeps its accepted command
            # lambda while the remaining AZ groups catch up.  Its local pressure is
            # still recomputed from its own current L0/L feedback; only the command
            # increment is held.
            not_done = [
                group for group in not_done
                if not bool(state['plastic_started_by_region'].get(group, False))]
        if not not_done:
            return None
        # A rejected serial trial must retry the exact same active AZ from the
        # exact same accepted geometry/Pbase/lambda state.  Do not let the normal
        # priority or round-robin selector move to another region on retry.
        retry_active = state.get('serial_retry_active_group')
        if state.get('serial_retry_pending') and retry_active in not_done:
            return retry_active
        localization_group = state.get('parallel_peeq_localization_group')
        if (state.get('parallel_peeq_localization_active') and
                localization_group in not_done):
            return localization_group
        continue_active = state.get('serial_continue_active_group')
        if state.get('serial_continue_same_active') and continue_active in not_done:
            if cfg['balanced_postplastic_loading']:
                accepted_floor = min(
                    float(group_lambdas.get(group, 0.0))
                    for group in cfg['balanced_postplastic_groups'])
                balanced_cap = min(
                    target,
                    accepted_floor + cfg['balanced_max_lambda_spread'])
                lagging_plastic = [
                    group for group in not_done
                    if float(group_lambdas.get(group, 0.0)) <
                    balanced_cap - 1.0e-15]
                if (float(group_lambdas.get(continue_active, 0.0)) <
                        balanced_cap - 1.0e-15 or not lagging_plastic):
                    return continue_active
            else:
                return continue_active
        unplastic = [g for g in not_done if not state['plastic_started_by_region'].get(g, False)]
        if unplastic:
            unplastic.sort(key=lambda g: (float(group_lambdas.get(g, 0.0)), int(g.split('_')[1])))
            return unplastic[0]
        if cfg['balanced_postplastic_loading']:
            # The bookkeeping cursor must point at the lagging AZ that can
            # actually advance inside the balance window.  A round-robin cursor at
            # the cap would misattribute a support/catch-up failure to an AZ whose
            # command did not change.
            return sorted(
                not_done,
                key=lambda g: (
                    float(group_lambdas.get(g, 0.0)),
                    int(g.split('_')[1])))[0]
        start = int(state.get('serial_round_robin_cursor', 2))
        indices = sorted(int(group.split('_')[1])
                         for group in cfg['plastic_groups'])
        order = ([index for index in indices if index >= start] +
                 [index for index in indices if index < start])
        for idx in order:
            group = 'AZ_%02d' % idx
            if group in not_done:
                return group
        return sorted(not_done)[0]


    def next_round_robin_cursor(active_group, config=None):
        groups = controller_config(config or {})['plastic_groups']
        indices = sorted(int(group.split('_')[1]) for group in groups)
        if not active_group or not indices:
            return indices[0] if indices else 2
        try:
            idx = int(str(active_group).split('_')[1])
        except Exception:
            return indices[0]
        later = [index for index in indices if index > idx]
        return later[0] if later else indices[0]


    def parallel_failure_isolation_active(state, config=None):
        cfg = controller_config(config or {})
        threshold = int(cfg['parallel_failure_isolation_retry_threshold'])
        return bool(
            cfg['parallel_plastic_az'] and threshold > 0 and
            state.get('serial_retry_pending') and
            int(state.get('serial_retry_count_current', 0)) >= threshold)


    def parallel_peeq_localization_active(state, config=None):
        cfg = controller_config(config or {})
        return bool(
            cfg['parallel_plastic_az'] and
            cfg['parallel_peeq_stall_localization_enabled'] and
            state.get('parallel_peeq_localization_active') and
            state.get('parallel_peeq_localization_group') in cfg['plastic_groups'])


    def parallel_local_command_active(state, config=None):
        return bool(
            parallel_failure_isolation_active(state, config) or
            parallel_peeq_localization_active(state, config))


    def active_groups_for_phase(state, config=None):
        state = normalize_state(state, config)
        cfg = controller_config(config or {})
        phase = state['phase']
        sync = synchronized_az_policy(config)
        if sync['enabled']:
            # A held command is not load removal. True remesh still uses the
            # unchanged nonnegative target-minus-Pbase pressure representation.
            completed = set(individual_completed_groups(state, config))
            return [g for g in _ordered_unique(sync['groups'] + list(cfg['support_groups']))
                    if g not in completed]
        if phase == PHASE_COUPLED:
            return list(ALL_GROUPS)
        if phase == PHASE_SUPPORT:
            return list(cfg['support_groups'])
        if phase in (PHASE_SERIAL_PRE, PHASE_SERIAL_ALL):
            balanced_support = (
                list(cfg['support_groups'])
                if cfg['balanced_postplastic_loading'] else [])
            if cfg['parallel_plastic_az']:
                if parallel_local_command_active(state, config):
                    # Only one AZ command is advanced during repeated-failure
                    # isolation, but the other AZ pressures that reproduce the
                    # accepted unremeshed state must stay applied.  They are not
                    # embedded in Pbase until controlled remesh; zeroing them here
                    # would change the accepted start equilibrium.
                    if cfg[
                            'parallel_failure_isolation_holds_other_accepted_pressures']:
                        return _ordered_unique(
                            list(cfg['plastic_groups']) + balanced_support)
                    active = state.get('trial_active_group')
                    if active in cfg['plastic_groups']:
                        return _ordered_unique([active] + balanced_support)
                return _ordered_unique(
                    list(cfg['plastic_groups']) + balanced_support)
            active = (state.get('trial_active_group') or
                      state.get('serial_continue_active_group') or
                      state.get('last_active_group'))
            groups = [active] if active else []
            return _ordered_unique(groups + balanced_support)
        return []


    def plan_stage_trial_lambdas(group_lambdas, state, config=None, coupled_stage0_advance=False):
        cfg = controller_config(config or {})
        state = normalize_state(state, config)
        current = dict((g, min(cfg['target_lambda'], max(0.0, float(group_lambdas.get(g, 0.0))))) for g in ALL_GROUPS)
        trial = dict(current)
        phase = state['phase']
        active = None
        increment = 0.0
        sync = synchronized_az_policy(config)
        if sync['enabled']:
            hold_groups = list(state.get(
                'synchronized_az_leader_hold_groups', []) or [])
            completed = individual_completed_groups(state, config)
            # A rejected trial is not proof that the accepted geometry is
            # already at the completion band. Re-arm only from explicit SAFE
            # accepted equivalence; this never removes an OXH physical support.
            if bool((config or {}).get('synchronized_az_loading', {}).get(
                    'leader_hold_recheck_below_completion_lower', False)):
                accepted_audit = dict(state.get('synchronized_az_completion_audit', {}) or {})
                accepted_eq = dict(accepted_audit.get('explicit_equivalent_lambda_by_region', {}) or {})
                rearmed = []
                if accepted_audit.get('eligible_safe_probe', False):
                    for group in hold_groups:
                        try:
                            value = float(accepted_eq[group])
                        except (KeyError, TypeError, ValueError, OverflowError):
                            continue
                        if (0.0 <= value < cfg['equivalent_lambda_completion_lower_limit'] - 1.0e-12
                                and current[group] < cfg['target_lambda'] - 1.0e-12):
                            rearmed.append(group)
                if rearmed:
                    hold_groups = [g for g in hold_groups if g not in rearmed]
                    events = list(state.get('synchronized_az_leader_rearm_events', []) or [])
                    events.append({'groups': rearmed, 'accepted_equivalent': accepted_eq,
                                   'accepted_command': dict(current),
                                   'reason': 'SAFE_ACCEPTED_BELOW_LOWER_RETRY_WITH_REDUCED_STEP',
                                   'physical_supports_changed': False})
                    state['synchronized_az_leader_rearm_events'] = events
            trial = sync_lambdas(
                current, trial, config, hold_groups=hold_groups,
                completed_groups=completed)
            if phase == PHASE_COMPLETE:
                return trial, state, None, 0.0
            plastic_controls = [g for g in sync['groups'] if g in cfg['plastic_groups']]
            if not plastic_controls:
                raise ValueError('Synchronized AZ controller needs a plastic bookkeeping group')
            active = state.get('serial_retry_active_group')
            if active not in plastic_controls:
                active = plastic_controls[0]
            step_map = dict(state.get('serial_increment_by_region', {}) or {})
            advancing_sync_groups = [
                g for g in sync['groups'] if g not in hold_groups and g not in completed and
                current[g] < cfg['target_lambda'] - 1.0e-12]
            step = min([sync['lambda_increment']] + [
                max(0.0, float(step_map.get(g, sync['lambda_increment'])))
                for g in advancing_sync_groups])
            advance = phase != PHASE_COUPLED or coupled_stage0_advance
            if advance:
                for group in advancing_sync_groups:
                    trial[group] = min(cfg['target_lambda'], current[group] + step)
            trial = sync_lambdas(
                current, trial, config, hold_groups=hold_groups,
                completed_groups=completed)
            if (advance and bool((config or {}).get('synchronized_az_loading', {}).get(
                    'leader_hold_recheck_below_completion_lower', False)) and
                    any(g not in completed and current[g] < cfg['target_lambda'] - 1.0e-12
                        for g in sync['groups']) and
                    not any(trial[g] > current[g] + 1.0e-15 for g in sync['groups'])):
                raise RuntimeError('SYNC_NO_PROGRESS: command spread/leader hold leaves no advancing AZ; '
                                   'accepted=%s holds=%s; unchanged solve not repeated' % (current, hold_groups))
            increment = trial[active] - current[active]
            previous = dict((g, current[g]) for g in sync['groups'])
            commands = dict((g, trial[g]) for g in sync['groups'])
            state['trial_active_group'] = active
            state['trial_previous_lambda'] = current[active]
            state['trial_command_lambda'] = trial[active]
            state['trial_previous_lambda_by_region'] = previous
            state['trial_command_lambda_by_region'] = commands
            state['trial_active_groups'] = [g for g in plastic_controls
                                            if trial[g] > current[g] + 1.0e-15]
            state['trial_balanced_support_groups'] = [g for g in sync['groups']
                if g in cfg['support_groups'] and trial[g] > current[g] + 1.0e-15]
            state['parallel_failure_isolation_active'] = False
            state['parallel_peeq_localization_active'] = False
            state['parallel_peeq_localization_group'] = None
            state['synchronized_az_loading_active'] = True
            state['synchronized_az_leader_hold_groups'] = hold_groups
            state['synchronized_target_feedback_pending'] = bool(
                trial[active] >= cfg['target_lambda'] - 1.0e-12 and
                not state.get('synchronized_az_collective_complete', False))
            return trial, state, active, increment
        if phase == PHASE_COUPLED:
            if coupled_stage0_advance:
                increment = cfg['preplastic_increment']
                for g in ALL_GROUPS:
                    trial[g] = min(cfg['target_lambda'], current[g] + increment)
        elif phase == PHASE_SUPPORT:
            increment = cfg['support_increment']
            previous_by_group = {}
            command_by_group = {}
            for g in cfg['support_groups']:
                previous_by_group[g] = current[g]
                command_by_group[g] = min(
                    cfg['target_lambda'], current[g] + increment)
                trial[g] = command_by_group[g]
            # SUPPORT overshoot may select an intermediate safe frame.  Persist
            # both ends of the command interval so after_success can accept the
            # exact load-fraction progress represented by that safe frame.
            state['trial_previous_lambda_by_region'] = previous_by_group
            state['trial_command_lambda_by_region'] = command_by_group
        elif phase in (PHASE_SERIAL_PRE, PHASE_SERIAL_ALL):
            global_sync_waiting = bool(
                cfg['global_postyield_sync_enabled'] and
                phase == PHASE_SERIAL_PRE and
                not all(bool(state['plastic_started_by_region'].get(group, False))
                        for group in cfg['plastic_groups']))
            if (cfg['balanced_postplastic_loading'] and
                    state.get('parallel_peeq_localization_active')):
                localization_group = state.get(
                    'parallel_peeq_localization_group')
                accepted_floor = min(
                    current[group]
                    for group in cfg['balanced_postplastic_groups'])
                balanced_cap = min(
                    cfg['target_lambda'],
                    accepted_floor + cfg['balanced_max_lambda_spread'])
                if (localization_group in cfg['plastic_groups'] and
                        current[localization_group] >=
                        balanced_cap - 1.0e-15 and
                        accepted_floor < current[localization_group] - 1.0e-15):
                    # Repeating the same isolated pressure endpoint cannot create
                    # new path-dependent PEEQ. Release the localization only long
                    # enough for lagging balanced controls to catch up; ordinary
                    # failure/PEEQ localization can be selected again later.
                    state['balanced_localization_release_count'] = int(
                        state.get(
                            'balanced_localization_release_count', 0)) + 1
                    state['balanced_localization_release_last'] = {
                        'released_group': localization_group,
                        'released_group_lambda': current[localization_group],
                        'accepted_floor': accepted_floor,
                        'balanced_cap': balanced_cap,
                        'reason': 'LOCALIZED_GROUP_AT_BALANCE_CAP_RELEASE_PEERS',
                    }
                    state['parallel_peeq_localization_active'] = False
                    state['parallel_peeq_localization_group'] = None
                    state['parallel_peeq_localization_reason'] = None
            active = choose_serial_active(current, state, config)
            if active is not None:
                if (state.get('serial_retry_pending') and
                        state.get('serial_retry_active_group') != active):
                    # Heal a stale legacy folder/predicted selector that points to
                    # an already-complete AZ.  The actual unfinished trial cursor
                    # is authoritative.
                    state['serial_retry_active_group'] = active
                    state['last_transition_reason'] = \
                        'STALE_RETRY_ACTIVE_GROUP_HEALED_TO_ACTUAL_TRIAL'
                step_map = dict(state.get('serial_increment_by_region', {}) or {})
                increment = float(step_map.get(
                    active, state.get('serial_increment_current', cfg['serial_increment'])))
                state['serial_increment_current'] = increment
                state['trial_active_group'] = active
                state['trial_previous_lambda'] = current[active]
                preyield_command_floors = dict(state.get(
                    'serial_preyield_command_floor_by_region', {}) or {})
                active_command_base = current[active]
                if (global_sync_waiting and
                        not bool(state['plastic_started_by_region'].get(
                            active, False))):
                    active_command_base = max(
                        active_command_base,
                        float(preyield_command_floors.get(
                            active, active_command_base)))
                balanced_cap = cfg['target_lambda']
                if (cfg['balanced_postplastic_loading'] and
                        not global_sync_waiting):
                    accepted_floor = min(
                        current[group]
                        for group in cfg['balanced_postplastic_groups'])
                    balanced_cap = min(
                        cfg['target_lambda'],
                        accepted_floor + cfg['balanced_max_lambda_spread'])
                    state['balanced_postplastic_accepted_floor'] = accepted_floor
                    state['balanced_postplastic_trial_cap'] = balanced_cap
                state['trial_command_lambda'] = max(
                    current[active], min(
                        cfg['target_lambda'], balanced_cap,
                        active_command_base + increment))
                if cfg['parallel_plastic_az']:
                    active_groups = []
                    previous_by_group = {}
                    command_by_group = {}
                    planned_groups = list(cfg['plastic_groups'])
                    if (global_sync_waiting and
                            cfg['global_postyield_hold_ready_az_command']):
                        planned_groups = [
                            group for group in planned_groups
                            if not bool(state['plastic_started_by_region'].get(
                                group, False))]
                    if parallel_local_command_active(state, config):
                        planned_groups = [active]
                    for group in planned_groups:
                        if current[group] >= cfg['target_lambda'] - 1.0e-12:
                            continue
                        group_increment = float(step_map.get(group, cfg['serial_increment']))
                        command_base = current[group]
                        if (global_sync_waiting and
                                not bool(state['plastic_started_by_region'].get(
                                    group, False))):
                            command_base = max(
                                command_base,
                                float(preyield_command_floors.get(
                                    group, command_base)))
                        previous_by_group[group] = current[group]
                        command_by_group[group] = max(
                            current[group], min(
                                cfg['target_lambda'], balanced_cap,
                                command_base + group_increment))
                        trial[group] = command_by_group[group]
                        if command_by_group[group] > current[group] + 1.0e-15:
                            active_groups.append(group)
                    balanced_support_groups = []
                    if (cfg['balanced_postplastic_loading'] and
                            not (global_sync_waiting and cfg[
                                'global_postyield_hold_support_during_sync']) and
                            not parallel_local_command_active(state, config)):
                        for group in cfg['support_groups']:
                            if current[group] >= cfg['target_lambda'] - 1.0e-12:
                                continue
                            support_increment = float(step_map.get(
                                group, cfg['balanced_support_increment']))
                            previous_by_group[group] = current[group]
                            command_by_group[group] = max(
                                current[group], min(
                                    cfg['target_lambda'], balanced_cap,
                                    current[group] + support_increment))
                            trial[group] = command_by_group[group]
                            if command_by_group[group] > current[group] + 1.0e-15:
                                balanced_support_groups.append(group)
                    state['trial_active_groups'] = active_groups
                    state['trial_balanced_support_groups'] = \
                        balanced_support_groups
                    state['trial_previous_lambda_by_region'] = previous_by_group
                    state['trial_command_lambda_by_region'] = command_by_group
                else:
                    trial[active] = state['trial_command_lambda']
                    state['trial_active_groups'] = [active]
                    state['trial_previous_lambda_by_region'] = {active: current[active]}
                    state['trial_command_lambda_by_region'] = {
                        active: state['trial_command_lambda']}
        return trial, state, active, increment


    def zero_inactive_applied(applied_by_surface, pairs, active_groups):
        active = set(active_groups or [])
        out = {}
        for pair in pairs:
            surface = pair['surface']
            group = pair['group']
            out[surface] = max(0.0, float(applied_by_surface.get(surface, 0.0))) if group in active else 0.0
        return out


    def trial_advanced_groups(state, config=None):
        """Return controls whose current trial command actually increased.

        V88 can legitimately run a support-only catch-up job while every plastic
        AZ is held at the balance-window ceiling.  The folder's bookkeeping AZ is
        still valid, but it is not an advanced command in that one job.
        """
        cfg = controller_config(config or {})
        previous = dict(
            (state or {}).get('trial_previous_lambda_by_region', {}) or {})
        command = dict(
            (state or {}).get('trial_command_lambda_by_region', {}) or {})
        return [
            group for group in cfg['balanced_postplastic_groups']
            if group in previous and
            float(command.get(group, previous[group])) >
            float(previous[group]) + 1.0e-15]


    def _apply_serial_retry_local_pbase_relaxation(
            handoff, state, active_group, reason, rejection_probe, config,
            retry_increment):
        """Apply the bounded accepted-memory correction on the real retry path.

        A zero-safe-frame equivalent-lambda rejection can be caused entirely by
        Pbase memory already present at the accepted stage start.  Reducing the
        command microstep cannot change that frame-zero value, so repeated retry
        reduction otherwise deadlocks at serial_min_increment.  This correction
        changes only the accepted Pbase bookkeeping for the rejecting active AZ;
        failed geometry, pressure endpoint, PEEQ, thickness and lambda are never
        promoted, and Abaqus still receives only nonnegative applied pressure.
        """
        raw_cfg = dict((config or {}).get('v82_serial_controller', {}) or {})
        enabled = bool(raw_cfg.get(
            'serial_overshoot_local_pbase_relaxation_enabled', False))
        default_fraction = float(raw_cfg.get(
            'support_overshoot_local_pbase_relaxation_fraction', 0.0))
        fraction_by_region = dict(raw_cfg.get(
            'serial_overshoot_local_pbase_relaxation_fraction_by_region', {}) or {})
        fraction = float(fraction_by_region.get(
            active_group, fraction_by_region.get(
                str(active_group).upper(), default_fraction)))
        default_max_events = int(raw_cfg.get(
            'support_overshoot_local_pbase_relaxation_max_events_per_region', 0))
        max_events_by_region = dict(raw_cfg.get(
            'serial_overshoot_local_pbase_relaxation_max_events_by_region', {}) or {})
        max_events = int(max_events_by_region.get(
            active_group, max_events_by_region.get(
                str(active_group).upper(), default_max_events)))
        zero_safe_only = bool(raw_cfg.get(
            'support_overshoot_local_pbase_relaxation_zero_safe_fraction_only',
            True))
        minimum_increment = float(raw_cfg.get(
            'serial_min_lambda_increment', 0.00125))
        audit = {
            'format': 'V89_SERIAL_RETRY_LOCAL_PBASE_RELAXATION_1',
            'enabled': enabled,
            'applied': False,
            'active_group': active_group,
            'reason': str(reason),
            'fraction': fraction,
            'default_fraction': default_fraction,
            'regional_fraction_override': (
                fraction if abs(fraction - default_fraction) > 1.0e-15 else None),
            'max_events_per_region': max_events,
            'default_max_events_per_region': default_max_events,
            'regional_max_events_override': (
                max_events if max_events != default_max_events else None),
            'retry_increment': float(retry_increment),
            'minimum_increment': minimum_increment,
            'selected_safe_load_factor': None,
            'source': 'ACCEPTED_STAGE_START_PBASE_MEMORY_ONLY',
            'failed_trial_state_committed': False,
            'negative_abaqus_load_written': False,
            'rows': {},
            'skip_reason': None,
            'terminal_block': False,
            'frame0_equivalent_lambda': None,
            'equivalent_lambda_upper_limit': None,
            'equivalent_lambda_excess': None,
            'equivalent_lambda_excess_percent_of_upper': None,
            'estimated_additional_pbase_reduction_fraction': None,
            'estimated_additional_relaxation_events': None,
            'estimate_note': None,
            'affected_surfaces': [],
            'current_Pbase_by_surface': {},
        }
        if not enabled:
            audit['skip_reason'] = 'DISABLED'
            return audit
        if str(reason) != 'EQUIVALENT_LAMBDA_OVERSHOOT':
            audit['skip_reason'] = 'NOT_EQUIVALENT_LAMBDA_OVERSHOOT'
            return audit
        if float(retry_increment) > minimum_increment + 1.0e-15:
            audit['skip_reason'] = 'RETRY_INCREMENT_ABOVE_MINIMUM'
            return audit
        if not (0.0 < fraction < 1.0):
            raise RuntimeError(
                'Serial retry local Pbase relaxation fraction must be inside (0,1)')
        if max_events <= 0:
            raise RuntimeError(
                'Serial retry local Pbase relaxation max events must be positive')
        probe = dict(rejection_probe or {})
        if not bool(probe.get('overshoot_detected', False)):
            audit['skip_reason'] = 'PROBE_HAS_NO_OVERSHOOT'
            return audit
        frames = list(probe.get('frames', []) or [])
        if not frames:
            audit['skip_reason'] = 'PROBE_HAS_NO_FRAMES'
            return audit
        selected_index = int(probe.get(
            'selected_safe_frame_index', probe.get('final_frame_index', 0)))
        selected_row = (frames[selected_index]
                        if 0 <= selected_index < len(frames) else {})
        selected_factor = float(selected_row.get(
            'load_factor', selected_row.get('frame_time', 0.0)) or 0.0)
        selected_factor = min(1.0, max(0.0, selected_factor))
        audit['selected_safe_load_factor'] = selected_factor
        if zero_safe_only and selected_factor > 1.0e-12:
            audit['skip_reason'] = 'SAFE_FRAME_ALREADY_HAS_FRACTIONAL_PROGRESS'
            return audit
        eligible = list(probe.get(
            'overshoot_rejection_eligible_groups', []) or [])
        above = list(frames[-1].get('above_target_groups', []) or [])
        if active_group not in eligible or active_group not in above:
            audit['skip_reason'] = 'ACTIVE_GROUP_NOT_REJECTION_ELIGIBLE'
            return audit

        upper_limit = max(
            float((config or {}).get('target_lambda', 1.0)),
            float(raw_cfg.get(
                'equivalent_lambda_acceptance_upper_limit',
                (config or {}).get('target_lambda', 1.0))))
        upper_epsilon = max(0.0, float(raw_cfg.get(
            'equivalent_lambda_acceptance_epsilon', 0.0)))
        effective_upper_limit = upper_limit + upper_epsilon
        equivalent_map = dict(selected_row.get(
            'equivalent_lambda_by_AZ', {}) or {})
        frame0_equivalent = float(equivalent_map.get(active_group, 0.0))
        excess = max(0.0, frame0_equivalent - effective_upper_limit)
        estimated_fraction = (
            max(0.0, 1.0 - effective_upper_limit / frame0_equivalent)
            if frame0_equivalent > 0.0 else 0.0)
        estimated_events = 0
        if estimated_fraction > 0.0 and 0.0 < fraction < 1.0:
            estimated_events = int(math.ceil(
                math.log(effective_upper_limit / frame0_equivalent) /
                math.log(1.0 - fraction)))
        surface_group = dict(handoff.get('surface_group', {}) or {})
        surfaces = [surface for surface, group in surface_group.items()
                    if str(group).upper() == str(active_group).upper()]
        if not surfaces and str(active_group).upper().startswith('AZ_'):
            surfaces = [
                'AZ_p_surface_%02d' % int(str(active_group).split('_')[-1])]
        base = dict(handoff.get('base_pressure_by_surface', {}) or {})
        audit.update({
            'frame0_equivalent_lambda': frame0_equivalent,
            'equivalent_lambda_upper_limit': upper_limit,
            'equivalent_lambda_acceptance_epsilon': upper_epsilon,
            'equivalent_lambda_effective_upper_limit': effective_upper_limit,
            'equivalent_lambda_excess': excess,
            'equivalent_lambda_excess_percent_of_upper': (
                100.0 * excess / upper_limit if upper_limit > 0.0 else None),
            'estimated_additional_pbase_reduction_fraction': estimated_fraction,
            'estimated_additional_relaxation_events': estimated_events,
            'estimate_note': (
                'FIRST_ORDER_EQUIVALENT_LAMBDA_SCALING_ESTIMATE; '
                'actual geometry-feedback response must be re-solved'),
            'affected_surfaces': list(surfaces),
            'current_Pbase_by_surface': dict(
                (surface, max(0.0, float(base[surface])))
                for surface in surfaces if surface in base),
        })

        counts = dict(state.get(
            'support_local_pbase_relaxation_count_by_region', {}) or {})
        prior_count = max(0, int(counts.get(active_group, 0)))
        if prior_count >= max_events:
            audit['skip_reason'] = 'REGIONAL_EVENT_LIMIT_REACHED'
            audit['terminal_block'] = True
            return audit
        changed = False
        map_names = (
            'base_pressure_by_surface',
            'physical_total_by_surface',
            'embedded_pressure_history_by_surface',
            'previous_base_pressure_by_surface',
        )
        for surface in surfaces:
            if surface not in base:
                continue
            before = max(0.0, float(base[surface]))
            after = max(0.0, before * (1.0 - fraction))
            for map_name in map_names:
                mapping = handoff.get(map_name)
                if isinstance(mapping, dict) and surface in mapping:
                    mapping[surface] = after
            base[surface] = after
            audit['rows'][surface] = {
                'group': active_group,
                'event_index': prior_count + 1,
                'Pbase_before_relaxation': before,
                'Pbase_after_relaxation': after,
                'absolute_reduction': before - after,
                'fraction': fraction,
            }
            changed = True
        handoff['base_pressure_by_surface'] = base
        if changed:
            counts[active_group] = prior_count + 1
            state['support_local_pbase_relaxation_count_by_region'] = counts
            audit['applied'] = True
            audit['skip_reason'] = None
        else:
            audit['skip_reason'] = 'ACTIVE_GROUP_PBASE_SURFACE_NOT_FOUND'
        return audit


    def rejected_serial_retry_handoff(stage_start_handoff, active_group, reason,
                                        config=None, source_stage=None,
                                        selection_group_lambdas=None,
                                        rejection_probe=None):
        """Return a handoff that retries the same serial microstep start state.

        The input handoff is the immutable stage-start accepted state.  No failed
        trial lambda, Pbase, PEEQ, thickness, or geometry is copied into the result.
        Only retry-controller metadata and a smaller lambda increment are changed.
        """
        cfg = controller_config(config or {})
        handoff = copy.deepcopy(stage_start_handoff or {})
        state = normalize_state(handoff.get('v82_controller_state', {}), config)
        if state.get('phase') not in (PHASE_SERIAL_PRE, PHASE_SERIAL_ALL):
            raise RuntimeError('Serial retry requested outside a serial phase: ' + str(state.get('phase')))
        active_group = str(active_group or state.get('trial_active_group') or
                           state.get('serial_retry_active_group') or '')
        group_lambdas = dict(handoff.get('group_lambda', {}) or {})
        selector_lambdas = dict(selection_group_lambdas or group_lambdas)
        # A legacy stage-folder descriptor can lag the actual controller cursor in
        # all-AZ mode.  Never preserve a completed predicted AZ as the retry
        # selector; derive the actual unfinished cursor from the accepted state.
        if (active_group in cfg['plastic_groups'] and
                float(selector_lambdas.get(active_group, 0.0)) >=
                cfg['target_lambda'] - 1.0e-12):
            active_group = choose_serial_active(selector_lambdas, state, config)
        sentinel_retry_groups = []
        original_active_group = active_group
        if active_group not in cfg['plastic_groups']:
            if (state.get('phase') == PHASE_SERIAL_PRE and
                    cfg['parallel_plastic_az'] and
                    str(active_group).upper() in ('AZ_NONE', 'NONE')):
                sentinel_retry_groups = [
                    group for group in cfg['balanced_postplastic_groups']
                    if float(selector_lambdas.get(group, 0.0)) <
                    cfg['target_lambda'] - 1.0e-12]
                plastic_candidates = [
                    group for group in sentinel_retry_groups
                    if group in cfg['plastic_groups']]
                if plastic_candidates:
                    active_group = sorted(
                        plastic_candidates,
                        key=lambda group: (
                            float(selector_lambdas.get(group, 0.0)),
                            int(group.split('_')[1])))[0]
                    state['serial_retry_sentinel_resolution'] = {
                        'original_active_group': original_active_group,
                        'resolved_bookkeeping_group': active_group,
                        'retry_groups': list(sentinel_retry_groups),
                        'reason': 'PARALLEL_PREYIELD_AZ_NONE_WHOLE_TRIAL_RETRY',
                    }
            if active_group not in cfg['plastic_groups']:
                raise RuntimeError('Serial retry active group is invalid: ' + repr(active_group))
        retry_count = int(state.get('serial_retry_count_current', 0)) + 1
        if retry_count > int(cfg['serial_max_retries']):
            raise RuntimeError('Maximum serial retries exceeded for ' + active_group)
        # The stage-start handoff can legitimately retain serial_increment_current
        # from the previously active AZ.  A fresh active AZ still has its own
        # per-region step (normally 0.1), so reducing the scalar would incorrectly
        # cascade AZ_02's retry size into AZ_03, AZ_04, and every later region.
        # Retry the rejected active AZ from that AZ's persisted step instead.
        step_map = dict(state.get('serial_increment_by_region', {}) or {})
        current_increment = max(0.0, float(
            step_map.get(active_group, cfg['serial_increment'])))
        reduction = float(cfg['serial_retry_reduction_factor'])
        if reduction <= 0.0 or reduction >= 1.0:
            reduction = 0.5
        retry_increment = max(float(cfg['serial_min_increment']), current_increment * reduction)
        sync_policy = synchronized_az_policy(config)
        sync_attempt_deltas = {}
        sync_attempt_commands = {}
        sync_attempt_source = None
        if sync_policy['enabled']:
            # The accepted handoff intentionally clears trial maps after a
            # rejected FIRST job. Reconstruct that plan when absent; never use
            # the bookkeeping active AZ as a proxy for the advancing batch.
            previous_map = dict(state.get('trial_previous_lambda_by_region', {}) or {})
            command_map = dict(state.get('trial_command_lambda_by_region', {}) or {})
            if previous_map or command_map:
                for group in sync_policy['groups']:
                    if (group not in previous_map or group not in command_map or
                            abs(float(previous_map[group]) -
                                float(group_lambdas[group])) > 1.0e-10):
                        raise RuntimeError('SYNC_RETRY_PLAN_MISMATCH: ' + group)
                sync_attempt_source = 'ACCEPTED_PRETRIAL_CONTROLLER'
            else:
                command_map, _, _, _ = plan_stage_trial_lambdas(
                    group_lambdas, state, config)
                previous_map = dict(group_lambdas)
                sync_attempt_source = 'RECONSTRUCTED_FIRST_JOB_FROM_ACCEPTED_HANDOFF'
            for group in sync_policy['groups']:
                delta = float(command_map[group]) - float(previous_map[group])
                if not (-1.0e-12 <= delta <= 1.0):
                    raise RuntimeError('SYNC_RETRY_INVALID_COMMAND_DELTA: ' + group)
                sync_attempt_deltas[group] = max(0.0, delta)
                sync_attempt_commands[group] = float(command_map[group])
        if (sync_policy['enabled'] and sync_policy['leader_hold_enabled'] and
                str(reason) == 'EQUIVALENT_LAMBDA_OVERSHOOT'):
            leader_probe = dict(rejection_probe or {})
            leader_frames = list(leader_probe.get('frames', []) or [])
            leader_final = leader_frames[-1] if leader_frames else {}
            leader_above = [
                group for group in list(
                    leader_final.get('above_target_groups', []) or [])
                if group in sync_policy['groups']]
            if leader_above:
                leader_holds = list(state.get(
                    'synchronized_az_leader_hold_groups', []) or [])
                for group in leader_above:
                    if group not in leader_holds:
                        leader_holds.append(group)
                state['synchronized_az_leader_hold_groups'] = leader_holds
                leader_events = list(state.get(
                    'synchronized_az_leader_hold_events', []) or [])
                leader_events.append({
                    'reason': str(reason),
                    'groups': list(leader_above),
                    'accepted_lambda_by_region': dict(group_lambdas),
                    'rejected_equivalent_lambda_by_region': dict(
                        leader_final.get('equivalent_lambda_by_AZ', {}) or {}),
                })
                state['synchronized_az_leader_hold_events'] = leader_events
        minimum_guard_increment = retry_increment
        if sync_policy['enabled']:
            positive_deltas = [value for value in sync_attempt_deltas.values()
                               if value > 1.0e-15]
            # A held AZ at its floor does not mean the actual batch reached its
            # minimum. Count only retries that were really SOLVED at that floor.
            minimum_guard_increment = min(positive_deltas) if positive_deltas else float('inf')
            if minimum_guard_increment > float(cfg['serial_min_increment']) + 1.0e-12:
                state['serial_last_min_retry_signature'] = None
                state['serial_identical_min_retry_count'] = 0
        if (str(reason) == 'EQUIVALENT_LAMBDA_OVERSHOOT' and
                minimum_guard_increment <= float(cfg['serial_min_increment']) + 1.0e-12):
            probe = dict(rejection_probe or {})
            frames = list(probe.get('frames', []) or [])
            final_row = frames[-1] if frames else {}
            above_groups = sorted(list(
                final_row.get('above_target_groups', []) or []))
            equivalent_map = dict(
                final_row.get('equivalent_lambda_by_AZ', {}) or {})
            signature = '|'.join([
                str(reason), str(active_group),
                '%.12g' % float(group_lambdas.get(active_group, 0.0)),
                '%.12g' % float(retry_increment),
                ','.join(above_groups),
                ','.join('%s=%.12g' % (
                    group, float(equivalent_map.get(group, 0.0)))
                    for group in above_groups),
            ])
            if sync_policy['enabled']:
                signature += '|ACTUAL_BATCH:' + ','.join(
                    '%s=%.12g' % (g, sync_attempt_commands[g])
                    for g in sorted(sync_attempt_commands))
            prior_signature = state.get('serial_last_min_retry_signature')
            identical_count = (
                int(state.get('serial_identical_min_retry_count', 0)) + 1
                if signature == prior_signature else 1)
            state['serial_last_min_retry_signature'] = signature
            state['serial_identical_min_retry_count'] = identical_count
            if identical_count > int(cfg['serial_identical_min_retry_limit']):
                raise RuntimeError(
                    'Identical minimum-increment retry deadlock for %s: '
                    'count=%d limit=%d signature=%s' % (
                        active_group, identical_count,
                        int(cfg['serial_identical_min_retry_limit']), signature))
        previous_increment_by_region = {}
        retry_increment_by_region = {}
        isolation_was_active = parallel_failure_isolation_active(state, config)
        peeq_localization_was_active = parallel_peeq_localization_active(
            state, config)
        if cfg['parallel_plastic_az']:
            # The whole simultaneous AZ_02..AZ_15 trial is rejected. Keep every
            # accepted lambda/Pbase/geometry unchanged and reduce each unfinished
            # AZ's own step for the next same-start retry.
            retry_groups = list(cfg['plastic_groups'])
            if sentinel_retry_groups:
                retry_groups = list(sentinel_retry_groups)
            elif cfg['balanced_postplastic_loading']:
                previous_map = dict(
                    state.get('trial_previous_lambda_by_region', {}) or {})
                command_map = dict(
                    state.get('trial_command_lambda_by_region', {}) or {})
                retry_groups = [
                    group for group, previous in previous_map.items()
                    if group in cfg['balanced_postplastic_groups'] and
                    float(command_map.get(group, previous)) >
                    float(previous) + 1.0e-15]
                if not retry_groups:
                    # Legacy/resume handoffs may predate the V88 trial maps.  The
                    # explicit failed bookkeeping AZ is then the only defensible
                    # step to reduce; accepted geometry and all lambdas still stay
                    # unchanged.
                    retry_groups = [active_group]
            if isolation_was_active or peeq_localization_was_active:
                retry_groups = [active_group]
            if sync_policy['enabled']:
                # This is a WHOLE synchronized trial rejection, including when
                # the first job failed and the immutable handoff has no maps.
                # Reduce every unfinished member, not only the held cursor.
                # This changes command step sizes, never physical OXH supports.
                retry_groups = list(sync_policy['groups'])
            for group in retry_groups:
                if float(selector_lambdas.get(group, 0.0)) >= cfg['target_lambda'] - 1.0e-12:
                    continue
                default_increment = (
                    cfg['balanced_support_increment']
                    if group in cfg['support_groups'] else cfg['serial_increment'])
                old_step = max(
                    0.0, float(step_map.get(group, default_increment)))
                reduction_base = old_step
                if sync_policy['enabled'] and sync_attempt_deltas.get(group, 0.0) > 1.0e-15:
                    # The joint minimum/spread cap may have made the attempted
                    # step smaller than this member's stored nominal step.
                    reduction_base = min(old_step, sync_attempt_deltas[group])
                new_step = max(float(cfg['serial_min_increment']), reduction_base * reduction)
                previous_increment_by_region[group] = old_step
                retry_increment_by_region[group] = new_step
                step_map[group] = new_step
            retry_increment = float(step_map.get(active_group, retry_increment))
        else:
            previous_increment_by_region[active_group] = current_increment
            retry_increment_by_region[active_group] = retry_increment
            step_map[active_group] = retry_increment
        relaxation_audit = _apply_serial_retry_local_pbase_relaxation(
            handoff, state, active_group, reason, rejection_probe, config,
            retry_increment)
        handoff['serial_retry_local_pbase_relaxation'] = relaxation_audit
        state['serial_increment_current'] = retry_increment
        state['serial_increment_by_region'] = step_map
        state['serial_retry_pending'] = True
        state['serial_retry_active_group'] = active_group
        next_retry_active_group = active_group
        if isolation_was_active and not peeq_localization_was_active:
            isolation_counts = dict(
                state.get('parallel_isolation_failure_count_by_region', {}) or {})
            isolation_counts[active_group] = int(
                isolation_counts.get(active_group, 0)) + 1
            state['parallel_isolation_failure_count_by_region'] = isolation_counts
            unfinished = [g for g in cfg['plastic_groups']
                          if float(selector_lambdas.get(g, 0.0)) <
                          cfg['target_lambda'] - 1.0e-12]
            if len(unfinished) > 1:
                start = cfg['plastic_groups'].index(active_group)
                order = (cfg['plastic_groups'][start + 1:] +
                         cfg['plastic_groups'][:start])
                for candidate in order:
                    if candidate in unfinished:
                        next_retry_active_group = candidate
                        break
                state['serial_retry_active_group'] = next_retry_active_group
        # Retry is the sole active-selection mode until this rejected microstep is
        # accepted.  Do not leave a second continuation selector beside it.
        state['serial_continue_same_active'] = False
        state['serial_continue_active_group'] = None
        state['serial_retry_count_current'] = retry_count
        state['serial_retry_reason'] = str(reason)
        state['serial_retry_source_stage'] = source_stage
        state['serial_success_step_recovery_streak'] = 0
        state['serial_success_step_recovery_last_changes'] = {}
        state['resume_trial_on_next_stage'] = False
        state['trial_active_group'] = None
        state['trial_previous_lambda'] = None
        state['trial_command_lambda'] = None
        state['trial_active_groups'] = []
        state['trial_previous_lambda_by_region'] = {}
        state['trial_command_lambda_by_region'] = {}
        state['last_transition_reason'] = 'SERIAL_TRIAL_REJECTED_RETRY_SAME_START'
        handoff['v82_controller_state'] = state
        audit = {
            'format': 'V83_SERIAL_RETRY_POLICY_1',
            'active_group': active_group,
            'original_active_group': original_active_group,
            'preyield_sentinel_retry_resolved': bool(sentinel_retry_groups),
            'preyield_sentinel_retry_groups': list(sentinel_retry_groups),
            'reason': str(reason),
            'retry_count': retry_count,
            'previous_increment': current_increment,
            'retry_increment': retry_increment,
            'serial_loading_mode': cfg['serial_loading_mode'],
            'parallel_trial_rejected_whole': bool(cfg['parallel_plastic_az']),
            'parallel_failure_isolation_active': bool(isolation_was_active),
            'parallel_peeq_localization_active': bool(
                peeq_localization_was_active),
            'next_retry_active_group': next_retry_active_group,
            'previous_increment_by_region': previous_increment_by_region,
            'retry_increment_by_region': retry_increment_by_region,
            'synchronized_retry_attempt_source': sync_attempt_source,
            'synchronized_retry_attempt_delta_by_region': sync_attempt_deltas,
            'synchronized_retry_actual_minimum_increment': (
                minimum_guard_increment if sync_attempt_deltas and
                minimum_guard_increment != float('inf') else None),
            'minimum_increment': float(cfg['serial_min_increment']),
            'reduction_factor': reduction,
            'source_stage': source_stage,
            'group_lambda_unchanged': True,
            'selector_lambdas_source': (
                'LAST_ACCEPTED_PREVIOUS_TRIAL' if selection_group_lambdas is not None
                else 'STAGE_START_HANDOFF'),
            'Pbase_unchanged': not bool(relaxation_audit.get('applied', False)),
            'Pbase_failed_trial_promotion': False,
            'serial_retry_local_pbase_relaxation': relaxation_audit,
            'geometry_unchanged': True,
            'plastic_history_unchanged': True,
            'thickness_unchanged': True,
            'fresh_applied_pressure_ramp_from_zero': True,
            'negative_applied_pressure_allowed': False,
            'serial_batch_active_group': active_group,
            'serial_batch_success_count': int(
                (state.get('serial_success_count_by_region', {}) or {}).get(active_group, 0)),
            'serial_batch_required_successes': int(cfg['serial_successes_before_remesh']),
            'serial_batch_remesh_triggered': False,
            'serial_batch_same_az_continues': True,
        }
        return handoff, audit


    def after_success(state, group_lambdas, probe, config=None, stable_by_group=None,
                      applied_pressure_by_group=None):
        cfg = controller_config(config or {})
        sync = synchronized_az_policy(config)
        individual = bool((config or {}).get('individual_az_completion_remesh', False))
        newly_completed = []
        base_state = normalize_state(state, config)
        phase_before = base_state.get('phase')
        failure_isolation_trial = parallel_failure_isolation_active(
            base_state, config)
        peeq_localization_trial = parallel_peeq_localization_active(
            base_state, config)
        # Only the selected safe frame is accepted into irreversible local plastic
        # history. The final frame is inspected separately to detect that a coupled
        # trial reached first plastic, but unsafe-frame PEEQ is never committed.
        state = update_plastic_from_probe(
            base_state, (probe or {}).get('safe_plastic_by_region', {}), config)
        # While globally synchronizing first PEEQ onset, an accepted trial that
        # leaves an AZ elastic must advance the next command endpoint.  Replanning
        # forever from the barely changed physical equivalent lambda repeats the
        # same pressure input and can never create new PEEQ.  This cursor is only
        # load-control memory: it does not promote accepted lambda, Pbase,
        # geometry, PEEQ, or thickness and is updated only after an accepted trial.
        preyield_command_floors = dict(base_state.get(
            'serial_preyield_command_floor_by_region', {}) or {})
        if phase_before == PHASE_SERIAL_PRE:
            trial_commands = dict(base_state.get(
                'trial_command_lambda_by_region', {}) or {})
            for group in list(base_state.get('trial_active_groups', []) or []):
                if (group in cfg['plastic_groups'] and
                        not bool(state['plastic_started_by_region'].get(
                            group, False)) and
                        group in trial_commands):
                    preyield_command_floors[group] = min(
                        float(cfg['target_lambda']), max(
                            float(preyield_command_floors.get(group, 0.0)),
                            float(trial_commands[group])))
        state['serial_preyield_command_floor_by_region'] = \
            preyield_command_floors
        final_state = update_plastic_from_probe(
            base_state, (probe or {}).get('final_plastic_by_region', {}), config)
        selected_index = int((probe or {}).get('selected_safe_frame_index', (probe or {}).get('final_frame_index', 0)))
        frame_rows = (probe or {}).get('frames', []) or []
        selected_row = frame_rows[selected_index] if selected_index >= 0 and selected_index < len(frame_rows) else {}
        eq_map = selected_row.get('equivalent_lambda_by_AZ', {}) or {}
        tol = cfg['overshoot_relative_tolerance']
        overshoot = bool((probe or {}).get('overshoot_detected', False))
        group_lambdas = dict(group_lambdas)
        promoted = {}
        band_completed = []
        if (not sync['enabled'] and cfg['promote_equivalent_lambda_into_command_lambda'] and
                not overshoot and
                bool((probe or {}).get('equivalent_lambda_promotion_eligible', False))):
            target = float(cfg['target_lambda'])
            lower = float(cfg['equivalent_lambda_completion_lower_limit'])
            upper = float(cfg['equivalent_lambda_acceptance_upper_limit'])
            effective_upper = upper + float(
                cfg['equivalent_lambda_acceptance_epsilon'])
            promotion_cap = target
            if (cfg['balanced_postplastic_loading'] and
                    state.get('phase') in (PHASE_SERIAL_PRE, PHASE_SERIAL_ALL)):
                promotion_floor = min(
                    float(group_lambdas.get(group, 0.0))
                    for group in cfg['balanced_postplastic_groups'])
                promotion_cap = min(
                    target,
                    promotion_floor + cfg['balanced_max_lambda_spread'])
            for group in cfg['plastic_groups']:
                command = max(0.0, float(group_lambdas.get(group, 0.0)))
                equivalent = float(eq_map.get(group, command))
                band_completion = bool(
                    cfg['equivalent_lambda_band_completion_enabled'] and
                    equivalent >= lower - 1.0e-12 and
                    equivalent <= effective_upper + 1.0e-12)
                if band_completion:
                    accepted = target
                    if command < target - 1.0e-12:
                        group_lambdas[group] = accepted
                        promoted[group] = {
                            'previous_command_lambda': command,
                            'accepted_equivalent_lambda': accepted,
                            'physical_equivalent_lambda': equivalent,
                            'equivalent_band_completion': True,
                            'completion_lower_limit': lower,
                            'acceptance_upper_limit': upper,
                            'acceptance_epsilon': float(
                                cfg['equivalent_lambda_acceptance_epsilon']),
                            'effective_acceptance_upper_limit': effective_upper,
                        }
                    band_completed.append(group)
                elif (equivalent > command + 1.0e-12 and
                        equivalent <= effective_upper + 1.0e-12):
                    accepted = min(target, promotion_cap, equivalent)
                    if accepted > command + 1.0e-12:
                        group_lambdas[group] = accepted
                        promoted[group] = {
                            'previous_command_lambda': command,
                            'accepted_equivalent_lambda': accepted,
                            'physical_equivalent_lambda': equivalent,
                            'equivalent_band_completion': False,
                        }
            completion_map = dict(state.get(
                'equivalent_target_complete_by_region', {}) or {})
            for group in cfg['plastic_groups']:
                completion_map[group] = bool(
                    completion_map.get(group, False) or
                    group in band_completed)
            state['equivalent_target_complete_by_region'] = completion_map
            state['last_equivalent_band_completion_groups'] = list(
                band_completed)
            if promoted:
                state['equivalent_lambda_promotion_count'] = int(
                    state.get('equivalent_lambda_promotion_count', 0)) + 1
                state['last_equivalent_lambda_promotion_by_region'] = promoted
                state['equivalent_lambda_promotion_policy'] = (
                    'CONVERGED_FINAL_EQUIVALENT_BAND_COMPLETES_TARGET_OTHERWISE_PROMOTE_UP_TO_BALANCED_CAP')
        collective_complete = False
        if sync['enabled']:
            import math
            valid_equivalents = {}
            missing_or_invalid = []
            for group in sync['groups']:
                try:
                    equivalent = float(eq_map[group])
                    if math.isnan(equivalent) or math.isinf(equivalent):
                        raise ValueError('Non-finite equivalent lambda')
                    valid_equivalents[group] = equivalent
                except (KeyError, TypeError, ValueError, OverflowError):
                    missing_or_invalid.append(group)
            eligible = bool(not overshoot and (probe or {}).get(
                'equivalent_lambda_promotion_eligible', False))
            if individual:
                eligible = bool(not overshoot and selected_row.get('safe') is True and
                                selected_index == int((probe or {}).get('final_frame_index', -1)))
            lower = float(cfg['equivalent_lambda_completion_lower_limit'])
            upper = float(cfg['equivalent_lambda_acceptance_upper_limit'])
            effective_upper = upper + float(
                cfg['equivalent_lambda_acceptance_epsilon'])
            passive_audit = dict((probe or {}).get(
                'passive_pressure_acceptance_by_region', {}) or {})
            passive_groups = [g for g in sync['groups']
                if sync.get('accepted_pressure_plateau_passive_exception', False)
                and (passive_audit.get(g, {}) or {}).get('allowed') is True]
            collective_complete = bool(eligible and not missing_or_invalid and
                all(lower - 1.0e-12 <= valid_equivalents[g] and
                    (valid_equivalents[g] <= effective_upper + 1.0e-12 or
                     g in passive_groups)
                    for g in sync['groups']) and
                (stable_by_group is None or
                 all(bool(stable_by_group.get(g, False)) for g in sync['groups'])))
            completion_map = dict(state.get('equivalent_target_complete_by_region', {}) or {})
            if individual:
                newly_completed = latch_individual_completion(
                    state, group_lambdas, probe, config)
                completion_map = dict(state.get('equivalent_target_complete_by_region', {}) or {})
                collective_complete = bool(eligible and not missing_or_invalid and
                    all(completion_map.get(group, False) and
                        0.0 <= valid_equivalents[group] <= effective_upper + 1.0e-12
                        for group in sync['groups']) and
                    (stable_by_group is None or all(
                        bool(stable_by_group.get(group, False)) for group in sync['groups'])))
            leader_holds = list(state.get(
                'synchronized_az_leader_hold_groups', []) or [])
            state['synchronized_az_collective_complete'] = collective_complete
            state['sync_collective_complete'] = collective_complete
            state['synchronized_az_completion_audit'] = {
                'eligible_safe_probe': eligible,
                'explicit_equivalent_lambda_by_region': valid_equivalents,
                'missing_or_invalid_groups': missing_or_invalid,
                'completion_lower_limit': lower,
                'completion_upper_limit': upper,
                'completion_upper_epsilon': float(
                    cfg['equivalent_lambda_acceptance_epsilon']),
                'effective_completion_upper_limit': effective_upper,
                'passive_pressure_exception_groups': passive_groups,
                'passive_pressure_acceptance_by_region': passive_audit,
                'leader_hold_groups': list(leader_holds),
                'max_command_lambda_spread': float(sync['max_lambda_spread']),
                'all_groups_complete_together': collective_complete,
                'individual_completion_latched': individual,
                'newly_completed_groups': list(newly_completed),
            }
            completion_map = dict(state.get('equivalent_target_complete_by_region', {}) or {})
            for group in sync['groups']:
                if not individual:
                    completion_map[group] = collective_complete
                    if collective_complete:
                        group_lambdas[group] = float(cfg['target_lambda'])
            state['equivalent_target_complete_by_region'] = completion_map
            state['last_equivalent_band_completion_groups'] = (
                list(newly_completed) if individual else
                (list(sync['groups']) if collective_complete else []))
            if collective_complete:
                state['synchronized_az_leader_hold_groups'] = []
        corrections = []
        for group in cfg['plastic_groups']:
            cmd = max(0.0, float(group_lambdas.get(group, 0.0)))
            eq = float(eq_map.get(group, cmd))
            lower = (
                cfg['equivalent_lambda_completion_lower_limit']
                if cfg['equivalent_lambda_band_completion_enabled'] else
                cmd * (1.0 - tol))
            if cmd >= cfg['target_lambda'] - 1.0e-12 and eq < lower - 1.0e-12:
                corrections.append(group)
        state['correction_needed_groups'] = corrections
        if cfg['balanced_postplastic_loading'] and not overshoot and not sync['enabled']:
            # PEDI/TOP/AZ01 share the postplastic command window with the plastic
            # AZ groups, but they retain their own feedback acceptance.  If a
            # support group has not settled, keep its accepted lambda at the
            # pretrial value.  The 0.1 balance window then prevents the other
            # groups from running away while it catches up.
            previous_map = dict(
                state.get('trial_previous_lambda_by_region', {}) or {})
            for group in state.get('trial_balanced_support_groups', []) or []:
                if not bool((stable_by_group or {}).get(group, True)):
                    group_lambdas[group] = float(
                        previous_map.get(group, group_lambdas.get(group, 0.0)))
        controlled_remesh = False
        reason = None
        if overshoot:
            controlled_remesh = True
            active = state.get('trial_active_group')
            group_lambdas = dict(group_lambdas)
            if phase_before == PHASE_SUPPORT:
                previous_map = dict(
                    state.get('trial_previous_lambda_by_region', {}) or {})
                command_map = dict(
                    state.get('trial_command_lambda_by_region', {}) or {})
                try:
                    selected_load_factor = float(selected_row.get(
                        'load_factor', selected_row.get('frame_time', 0.0)))
                except Exception:
                    selected_load_factor = 0.0
                selected_load_factor = min(1.0, max(0.0, selected_load_factor))
                accepted_map = {}
                progress_made = False
                for group in cfg['support_groups']:
                    command = float(command_map.get(
                        group, group_lambdas.get(group, 0.0)))
                    previous = float(previous_map.get(group, command))
                    accepted = previous + selected_load_factor * (
                        command - previous)
                    accepted = min(
                        float(cfg['target_lambda']), max(previous, accepted))
                    group_lambdas[group] = accepted
                    accepted_map[group] = {
                        'previous_lambda': previous,
                        'trial_command_lambda': command,
                        'accepted_lambda': accepted,
                    }
                    if accepted > previous + 1.0e-12:
                        progress_made = True
                state['support_fractional_progress_count'] = int(
                    state.get('support_fractional_progress_count', 0)) + 1
                state['support_fractional_progress_last'] = {
                    'selected_safe_frame_index': selected_index,
                    'selected_safe_load_factor': selected_load_factor,
                    'progress_made': progress_made,
                    'by_group': accepted_map,
                }
            elif (phase_before in (PHASE_SERIAL_PRE, PHASE_SERIAL_ALL) and
                    cfg['parallel_plastic_az']):
                # A V85 parallel overshoot rejects every command in the trial, not
                # only the folder's bookkeeping AZ.  Restore all accepted command
                # lambdas and reduce each unfinished region's independent step.
                previous_map = dict(
                    state.get('trial_previous_lambda_by_region', {}) or {})
                command_map = dict(
                    state.get('trial_command_lambda_by_region', {}) or {})
                step_map = dict(state.get('serial_increment_by_region', {}) or {})
                reduction = float(cfg['serial_retry_reduction_factor'])
                if reduction <= 0.0 or reduction >= 1.0:
                    reduction = 0.5
                for group, previous_lambda in previous_map.items():
                    retry_groups = list(cfg['plastic_groups'])
                    if cfg['balanced_postplastic_loading']:
                        retry_groups += list(cfg['support_groups'])
                    if group not in retry_groups:
                        continue
                    if (cfg['balanced_postplastic_loading'] and
                            float(command_map.get(group, previous_lambda)) <=
                            float(previous_lambda) + 1.0e-15):
                        continue
                    group_lambdas[group] = float(previous_lambda)
                    default_increment = (
                        cfg['balanced_support_increment']
                        if group in cfg['support_groups'] else
                        cfg['serial_increment'])
                    current_step = float(step_map.get(
                        group, default_increment))
                    step_map[group] = max(
                        float(cfg['serial_min_increment']), current_step * reduction)
                state['serial_increment_by_region'] = step_map
                if active in cfg['plastic_groups']:
                    state['serial_increment_current'] = float(
                        step_map.get(active, cfg['serial_increment']))
            elif active and state.get('trial_previous_lambda') is not None:
                group_lambdas[active] = float(state['trial_previous_lambda'])
            if (phase_before in (PHASE_SERIAL_PRE, PHASE_SERIAL_ALL) and
                    active in cfg['plastic_groups'] and
                    not cfg['parallel_plastic_az']):
                current_step = float((state.get('serial_increment_by_region', {}) or {}).get(
                    active, state.get('serial_increment_current', cfg['serial_increment'])))
                reduced_step = max(float(cfg['serial_min_increment']),
                                   current_step * float(cfg['serial_retry_reduction_factor']))
                step_map = dict(state.get('serial_increment_by_region', {}) or {})
                step_map[active] = reduced_step
                state['serial_increment_by_region'] = step_map
                state['serial_increment_current'] = reduced_step
            elif phase_before in (PHASE_SERIAL_PRE, PHASE_SERIAL_ALL):
                state['serial_increment_current'] = cfg['serial_retry_increment']
            state['overshoot_retry_count'] = int(state.get('overshoot_retry_count', 0)) + 1
            # If the first local plastic event is observed in the final frame of a
            # coupled trial, the accepted geometry can still be rolled back to the
            # last safe frame while the controller permanently leaves coupled mode.
            if phase_before == PHASE_COUPLED and final_state.get('first_plastic_detected'):
                state['phase'] = (
                    PHASE_SERIAL_PRE
                    if (cfg['balanced_postplastic_loading'] or
                        cfg['global_postyield_sync_enabled'])
                    else PHASE_SUPPORT)
                state['first_plastic_detected'] = True
                state['first_plastic_region'] = final_state.get('first_plastic_region')
                state['resume_trial_on_next_stage'] = False
                reason = (
                    'FIRST_LOCAL_PLASTIC_WITH_OVERSHOOT_START_BALANCED_POSTPLASTIC'
                    if cfg['balanced_postplastic_loading'] else
                    'FIRST_LOCAL_PLASTIC_WITH_OVERSHOOT_ROLLBACK')
            elif phase_before in (PHASE_SERIAL_PRE, PHASE_SERIAL_ALL):
                # Serial overshoot rejects the active command increment and retries
                # from the previous command lambda with the configured reduction.
                state['resume_trial_on_next_stage'] = False
                reason = 'SERIAL_OVERSHOOT_ROLLBACK_RETRY_SMALLER_INCREMENT'
            elif phase_before == PHASE_SUPPORT:
                # The selected safe frame is a converged state.  Its load fraction
                # is accepted into SUPPORT lambda memory; only the unsafe remainder
                # is rejected.  The next stage advances from this accepted value,
                # so it cannot repeat an already-proven command interval forever.
                state['resume_trial_on_next_stage'] = False
                reason = 'SUPPORT_OVERSHOOT_ACCEPT_SAFE_FRAME_FRACTIONAL_PROGRESS'
            else:
                # During SUPPORT_FINISH there is no single active AZ lambda to
                # revert. Preserve the same support command target and continue the
                # remaining positive delta from the safe-frame Pbase after remesh.
                state['resume_trial_on_next_stage'] = True
                reason = 'OVERSHOOT_ROLLBACK_RESUME_SAME_COMMAND'
        elif state['phase'] == PHASE_COUPLED and final_state.get('first_plastic_detected'):
            state['phase'] = (
                PHASE_SERIAL_PRE
                if (cfg['balanced_postplastic_loading'] or
                    cfg['global_postyield_sync_enabled'])
                else PHASE_SUPPORT)
            state['resume_trial_on_next_stage'] = False
            if cfg['global_postyield_sync_enabled']:
                # Latch the accepted local PEEQ onset but stay on the same global
                # mesh.  Remaining AZ groups continue with independent L0/L
                # pressure feedback; the first global transition remesh occurs only
                # after every configured plastic AZ has latched onset.
                controlled_remesh = False
                state['global_postyield_transition_reason'] = \
                    'FIRST_ACCEPTED_PEEQ_LATCH_WAIT_FOR_ALL_AZ'
                reason = 'FIRST_LOCAL_PLASTIC_LATCHED_CONTINUE_GLOBAL_SYNC'
            else:
                controlled_remesh = True
                reason = (
                    'FIRST_LOCAL_PLASTIC_START_BALANCED_POSTPLASTIC'
                    if cfg['balanced_postplastic_loading'] else
                    'FIRST_LOCAL_PLASTIC_PAUSE_AZ02_15')
        elif state['phase'] == PHASE_SUPPORT and support_complete(group_lambdas, config) and all(bool((stable_by_group or {}).get(g, True)) for g in cfg['support_groups']):
            if (cfg['balanced_postplastic_loading'] and
                    plastic_az_complete(group_lambdas, config)):
                state['phase'] = PHASE_COMPLETE
                state['resume_trial_on_next_stage'] = False
                controlled_remesh = False
                reason = 'ALL_BALANCED_GROUPS_TARGETS_COMPLETE'
            else:
                state['phase'] = PHASE_SERIAL_PRE if not all_plastic_started(state, config) else PHASE_SERIAL_ALL
                state['resume_trial_on_next_stage'] = False
                controlled_remesh = True
                reason = 'SUPPORT_GROUPS_REACHED_TARGET_START_SERIAL'
        elif (state['phase'] in (PHASE_SERIAL_PRE, PHASE_SERIAL_ALL) and
              cfg['balanced_postplastic_loading'] and
              plastic_az_complete(group_lambdas, config) and
              not global_postyield_transition_pending(state, config)):
            state['resume_trial_on_next_stage'] = False
            if support_complete(group_lambdas, config):
                state['phase'] = PHASE_COMPLETE
                controlled_remesh = False
                reason = 'ALL_BALANCED_GROUPS_TARGETS_COMPLETE'
            else:
                # Equivalent-lambda promotion can finish the plastic AZ set one
                # command window before PEDI/TOP.  Finish only that <=0.1 tail;
                # this is not the old support-first phase.
                state['phase'] = PHASE_SUPPORT
                controlled_remesh = not bool(
                    cfg['global_postyield_sync_enabled'] and
                    state.get('global_postyield_transition_requested', False) and
                    cfg[
                        'global_postyield_disable_periodic_remesh_after_transition'])
                reason = (
                    'BALANCED_AZ_COMPLETE_FINISH_SUPPORT_TAIL_NO_REMESH'
                    if not controlled_remesh else
                    'BALANCED_AZ_COMPLETE_FINISH_SUPPORT_TAIL')
        elif state['phase'] in (PHASE_SERIAL_PRE, PHASE_SERIAL_ALL):
            state['resume_trial_on_next_stage'] = False
            active = (state.get('trial_active_group') or
                      state.get('serial_continue_active_group') or
                      state.get('last_active_group'))
            if (active not in cfg['plastic_groups'] and
                    (cfg['global_postyield_sync_enabled'] or local_postyield_enabled(config))):
                # The 31b coupled driver can accept the first PEEQ-bearing frame
                # and switch phase inside the same legacy loop before a serial
                # trial cursor has been planned.  Bootstrap a deterministic
                # waiting-AZ cursor from the accepted lambda/readiness state; this
                # is bookkeeping only and does not retroactively change the
                # already accepted coupled load command.
                active = choose_serial_active(group_lambdas, state, config)
                if (active not in cfg['plastic_groups'] and
                        global_postyield_transition_pending(state, config)):
                    # A single accepted coupled frame can make every AZ ready at
                    # once.  In that case the hold-ready selector deliberately has
                    # no waiting AZ to return, but the remaining serial-success
                    # bookkeeping still expects a deterministic cursor before the
                    # one-time global remesh branch below is reached.  This cursor
                    # is bookkeeping only; the transition resets per-AZ success
                    # counters and changes every configured AZ together.
                    active = sorted(
                        cfg['plastic_groups'],
                        key=lambda group: (
                            float(group_lambdas.get(group, 0.0)),
                            int(group.split('_')[1])))[0]
                    state['last_transition_reason'] = \
                        'GLOBAL_PEEQ_ALL_READY_BOOTSTRAP_TRANSITION_CURSOR'
                if active in cfg['plastic_groups']:
                    state['last_active_group'] = active
                    state['trial_active_group'] = active
                    state['trial_active_groups'] = []
                    if state.get('last_transition_reason') != \
                            'GLOBAL_PEEQ_ALL_READY_BOOTSTRAP_TRANSITION_CURSOR':
                        state['last_transition_reason'] = \
                            'GLOBAL_PEEQ_SYNC_BOOTSTRAP_ACTIVE_FROM_ACCEPTED_STATE'
            if active not in cfg['plastic_groups']:
                raise RuntimeError(
                    'Serial success has no valid active group: '
                    'trial_active_group={0!r}, serial_continue_active_group={1!r}, '
                    'last_active_group={2!r}'.format(
                        state.get('trial_active_group'),
                        state.get('serial_continue_active_group'),
                        state.get('last_active_group')))
            state['last_active_group'] = active
            # Preserve the accepted per-AZ microstep. A step reduced after failure
            # remains the default for that AZ on its later round-robin visits.
            if active in cfg['plastic_groups']:
                accepted_step = float((state.get('serial_increment_by_region', {}) or {}).get(
                    active, state.get('serial_increment_current', cfg['serial_increment'])))
                step_map = dict(state.get('serial_increment_by_region', {}) or {})
                step_map[active] = accepted_step
                state['serial_increment_by_region'] = step_map
                state['serial_increment_current'] = accepted_step
            state['serial_retry_pending'] = False
            state['serial_retry_active_group'] = None
            state['serial_retry_count_current'] = 0
            state['serial_retry_reason'] = None
            state['serial_retry_source_stage'] = None
            state['serial_last_min_retry_signature'] = None
            state['serial_identical_min_retry_count'] = 0
            isolation_counts = dict(
                state.get('parallel_isolation_failure_count_by_region', {}) or {})
            isolation_counts[active] = 0
            state['parallel_isolation_failure_count_by_region'] = isolation_counts
            if failure_isolation_trial:
                # A successful repeated-failure isolation trial remains local until
                # its accepted safe frame proves the requested plastic progress.
                state['parallel_peeq_localization_active'] = True
                state['parallel_peeq_localization_group'] = active
                state['parallel_peeq_localization_reason'] = \
                    'REPEATED_SOLVER_FAILURE_ISOLATION'
            success_map = dict(state.get('serial_success_count_by_region', {}) or {})
            success_count = int(success_map.get(active, 0)) + 1
            success_map[active] = success_count
            state['serial_success_count_by_region'] = success_map
            recovery_streak = int(state.get(
                'serial_success_step_recovery_streak', 0)) + 1
            state['serial_success_step_recovery_streak'] = recovery_streak
            recovery_changes = {}
            if (cfg['serial_success_step_recovery_enabled'] and
                    recovery_streak % int(
                        cfg['serial_success_step_recovery_interval']) == 0):
                recovery_groups = [active]
                if cfg['parallel_plastic_az']:
                    recovery_groups = [
                        group for group in (
                            state.get('trial_active_groups', []) or [])
                        if group in cfg['plastic_groups']]
                step_map = dict(state.get('serial_increment_by_region', {}) or {})
                recovery_cap = float(cfg['serial_success_step_recovery_cap'])
                recovery_factor = float(cfg['serial_success_step_recovery_factor'])
                for group in recovery_groups:
                    if float(group_lambdas.get(group, 0.0)) >= \
                            cfg['target_lambda'] - 1.0e-12:
                        continue
                    old_step = max(
                        float(cfg['serial_min_increment']),
                        float(step_map.get(group, cfg['serial_increment'])))
                    new_step = min(recovery_cap, old_step * recovery_factor)
                    if new_step > old_step + 1.0e-15:
                        step_map[group] = new_step
                        recovery_changes[group] = {
                            'old': old_step,
                            'new': new_step,
                            'streak': recovery_streak,
                        }
                state['serial_increment_by_region'] = step_map
                state['serial_increment_current'] = float(
                    step_map.get(active, state['serial_increment_current']))
            state['serial_success_step_recovery_last_changes'] = recovery_changes
            required = int(cfg['serial_successes_before_remesh'])
            active_complete = (
                active is not None and
                float(group_lambdas.get(active, 0.0)) >= cfg['target_lambda'] - 1.0e-12)
            state['serial_batch_last_active_group'] = active
            state['serial_batch_last_success_count'] = success_count
            state['serial_batch_last_required_successes'] = required
            state['serial_batch_last_remesh_triggered'] = False
            state['serial_batch_last_next_group'] = active
            current_plastic = (probe or {}).get('safe_plastic_by_region', {}) or {}
            trial_groups = [
                group for group in (state.get('trial_active_groups', []) or [])
                if group in cfg['plastic_groups']]
            target_complete_peeq_exempt_groups = [
                group for group in trial_groups
                if float(group_lambdas.get(group, 0.0)) >=
                cfg['target_lambda'] - 1.0e-12]
            peeq_candidate_groups = [
                group for group in trial_groups
                if group not in target_complete_peeq_exempt_groups]
            pressure_map = dict(applied_pressure_by_group or {})
            if (applied_pressure_by_group is None or
                    not cfg[
                        'serial_remesh_plastic_progress_requires_positive_applied_pressure']):
                plastic_progress_required_groups = list(peeq_candidate_groups)
                zero_pressure_exempt_groups = []
            else:
                pressure_epsilon = float(
                    cfg['serial_remesh_positive_applied_pressure_epsilon_MPa'])
                plastic_progress_required_groups = [
                    group for group in peeq_candidate_groups
                    if float(pressure_map.get(group, 0.0)) > pressure_epsilon]
                zero_pressure_exempt_groups = [
                    group for group in peeq_candidate_groups
                    if group not in plastic_progress_required_groups]
            missing_plastic_progress = []
            preyield_zero_peeq_groups = []
            required_peeq_by_region = dict(
                cfg['serial_remesh_min_incremental_peeq_by_region'])
            if cfg['serial_remesh_requires_current_plastic_progress']:
                for group in plastic_progress_required_groups:
                    row = current_plastic.get(group, {}) or {}
                    representative_peeq = float(row.get(
                        'median_element_max_peeq', row.get('max_peeq', 0.0)))
                    maximum_peeq = float(row.get('max_peeq', representative_peeq))
                    required_peeq = float(required_peeq_by_region.get(
                        group, cfg['serial_remesh_min_incremental_peeq']))
                    if (cfg[
                            'serial_preyield_zero_peeq_continue_without_remesh_enabled'] and
                            phase_before == PHASE_SERIAL_PRE and
                            not bool(state.get(
                                'plastic_started_by_region', {}).get(group, False)) and
                            not bool(row.get('current_trigger', False)) and
                            representative_peeq <=
                            cfg['peeq_detection_tolerance'] + 1.0e-15 and
                            maximum_peeq <=
                            cfg['peeq_detection_tolerance'] + 1.0e-15):
                        # PEEQ=0 is the expected state before first yield. It is not
                        # a plastic-remesh stall. Keep the converged accepted
                        # pressure/lambda advance on the same geometry until a real
                        # local plastic signal appears; then the ordinary 0.1 PEEQ
                        # remesh gate and localization become active.
                        preyield_zero_peeq_groups.append(group)
                    if (not bool(row.get('current_trigger', False)) or
                            representative_peeq + 1.0e-15 <
                            required_peeq):
                        missing_plastic_progress.append(group)
            if cfg['serial_remesh_requires_current_plastic_progress']:
                # A target-complete AZ cannot receive another positive lambda
                # increment, so repeating the same command cannot accumulate more
                # PEEQ.  Exempt only those target-complete trial groups and accept
                # their converged safe frame; unfinished positive-pressure groups
                # still have to satisfy the configured PEEQ threshold.
                all_trial_groups_target_complete = bool(trial_groups) and all(
                    group in target_complete_peeq_exempt_groups
                    for group in trial_groups)
                # If every unfinished trial group has zero incremental Abaqus
                # pressure, the nonnegative-pressure/Pbase policy makes additional
                # PEEQ physically unavailable in this trial.  These groups were
                # already excluded from the PEEQ requirement above; treating an
                # empty required set as failure would deadlock the same accepted
                # AZ forever.  Accept only the converged safe frame, remesh, and
                # continue round-robin without changing lambda or Pbase policy.
                all_unfinished_zero_pressure_exempt = (
                    cfg[
                        'serial_zero_applied_pressure_peeq_deadlock_release_enabled'] and
                    bool(peeq_candidate_groups) and
                    not plastic_progress_required_groups and
                    all(group in zero_pressure_exempt_groups
                        for group in peeq_candidate_groups))
                plastic_progress_ready = (
                    (bool(plastic_progress_required_groups) and
                     not missing_plastic_progress) or
                    all_trial_groups_target_complete or
                    all_unfinished_zero_pressure_exempt)
            else:
                all_unfinished_zero_pressure_exempt = False
                plastic_progress_ready = True
            state['serial_batch_last_plastic_progress_ready'] = bool(
                plastic_progress_ready)
            state['serial_batch_last_missing_plastic_progress_groups'] = list(
                missing_plastic_progress)
            state['serial_batch_last_plastic_progress_required_groups'] = list(
                plastic_progress_required_groups)
            state['serial_batch_last_zero_applied_pressure_exempt_groups'] = list(
                zero_pressure_exempt_groups)
            state['serial_batch_last_all_unfinished_zero_pressure_exempt'] = bool(
                all_unfinished_zero_pressure_exempt)
            state['serial_batch_last_preyield_zero_peeq_groups'] = list(
                preyield_zero_peeq_groups)
            state['serial_batch_last_target_complete_peeq_exempt_groups'] = list(
                target_complete_peeq_exempt_groups)
            state['serial_batch_last_applied_pressure_by_region'] = dict((
                group, float(pressure_map.get(group, 0.0)))
                for group in trial_groups)
            state['serial_batch_last_required_incremental_peeq_by_region'] = dict(
                required_peeq_by_region)
            localization_active = parallel_peeq_localization_active(state, config)
            preyield_continue_without_remesh = bool(
                phase_before == PHASE_SERIAL_PRE and
                active in preyield_zero_peeq_groups)
            if (localization_active and
                    state.get('parallel_peeq_localization_group') in
                    preyield_zero_peeq_groups):
                state['parallel_peeq_localization_active'] = False
                state['parallel_peeq_localization_group'] = None
                state['parallel_peeq_localization_reason'] = None
                localization_active = False
            state['serial_batch_last_preyield_continue_without_remesh'] = bool(
                preyield_continue_without_remesh)
            localization_missing_plastic_progress = [
                group for group in missing_plastic_progress
                if group not in preyield_zero_peeq_groups]
            if (cfg['parallel_plastic_az'] and
                    cfg['parallel_peeq_stall_localization_enabled'] and
                    not localization_active and
                    localization_missing_plastic_progress and
                    success_count >= int(
                        cfg['parallel_peeq_stall_localization_success_threshold'])):
                unfinished_missing = [
                    group for group in localization_missing_plastic_progress
                    if float(group_lambdas.get(group, 0.0)) <
                    cfg['target_lambda'] - 1.0e-12]
                localization_group = (
                    active if active in unfinished_missing else
                    (unfinished_missing[0] if unfinished_missing else None))
                if localization_group is not None:
                    state['parallel_peeq_localization_active'] = True
                    state['parallel_peeq_localization_group'] = localization_group
                    state['parallel_peeq_localization_trigger_success_count'] = \
                        success_count
                    state['parallel_peeq_localization_trigger_missing_groups'] = \
                        list(localization_missing_plastic_progress)
                    state['parallel_peeq_localization_reason'] = \
                        'LONG_ACCEPTED_PEEQ_STALL'
                    localization_active = True
                    active = localization_group
                    state['last_active_group'] = active
                    state['serial_batch_last_active_group'] = active
                    state['serial_batch_last_next_group'] = active
                    success_count = int(success_map.get(active, 0))
                    state['serial_batch_last_success_count'] = success_count
            if all_plastic_started(state, config):
                state['phase'] = PHASE_SERIAL_ALL
            else:
                state['phase'] = PHASE_SERIAL_PRE
            global_transition_now = global_postyield_transition_pending(
                state, config)
            raw_ready_groups = [
                group for group in cfg['plastic_groups']
                if bool(state['plastic_started_by_region'].get(group, False))]
            raw_waiting_groups = [
                group for group in cfg['plastic_groups']
                if not bool(state['plastic_started_by_region'].get(group, False))]
            target_complete_elastic_transition_now = bool(
                cfg['global_postyield_sync_enabled'] and
                not state.get('global_postyield_transition_requested', False) and
                raw_ready_groups and raw_waiting_groups and
                all(float(group_lambdas.get(group, 0.0)) >=
                    cfg['target_lambda'] - 1.0e-12 or
                    group in individual_completed_groups(state, config)
                    for group in raw_waiting_groups))
            global_sync_waiting_now = bool(
                cfg['global_postyield_sync_enabled'] and
                not all_plastic_started(state, config))
            if global_transition_now:
                # One accepted common frame becomes the sole global transition
                # source.  The remesh applicator sees all readiness flags in this
                # handoff and changes every AZ material to the same softened
                # Elastic-only policy in one operation.
                controlled_remesh = True
                state['phase'] = PHASE_SERIAL_ALL
                state['global_postyield_transition_requested'] = True
                state['global_postyield_transition_ready_groups'] = list(
                    cfg['plastic_groups'])
                state['global_postyield_transition_waiting_groups'] = []
                state['global_postyield_transition_groups'] = list(
                    cfg['plastic_groups'])
                state['global_postyield_transition_exempt_groups'] = []
                state['global_postyield_transition_reason'] = \
                    'ALL_AZ_ACCEPTED_PEEQ_READY_SINGLE_GLOBAL_REMESH'
                state['serial_continue_same_active'] = False
                state['serial_continue_active_group'] = None
                state['parallel_peeq_localization_active'] = False
                state['parallel_peeq_localization_group'] = None
                state['parallel_peeq_localization_reason'] = None
                state['serial_success_count_by_region'] = dict(
                    (group, 0) for group in cfg['plastic_groups'])
                state['serial_batch_last_remesh_triggered'] = True
                state['serial_batch_last_next_group'] = active
                reason = 'ALL_AZ_PEEQ_READY_GLOBAL_REMESH_AND_SOFTEN'
            elif target_complete_elastic_transition_now:
                # Every still-unready AZ has reached an accepted target command or
                # equivalent-lambda completion without any PEEQ.  Repeating the
                # target load cannot create a new increment.  Preserve those AZs as
                # elastoplastic/elastic exemptions and soften only the AZs whose
                # accepted safe frames actually latched PEEQ.
                controlled_remesh = True
                state['phase'] = PHASE_SERIAL_ALL
                state['global_postyield_transition_requested'] = True
                state['global_postyield_transition_ready_groups'] = list(
                    raw_ready_groups)
                state['global_postyield_transition_waiting_groups'] = list(
                    raw_waiting_groups)
                state['global_postyield_transition_groups'] = list(
                    raw_ready_groups)
                state['global_postyield_transition_exempt_groups'] = list(
                    raw_waiting_groups)
                state['global_postyield_transition_reason'] = \
                    'TARGET_COMPLETE_ELASTIC_AZ_EXEMPT_SINGLE_GLOBAL_REMESH'
                state['serial_continue_same_active'] = False
                state['serial_continue_active_group'] = None
                state['parallel_peeq_localization_active'] = False
                state['parallel_peeq_localization_group'] = None
                state['parallel_peeq_localization_reason'] = None
                state['serial_success_count_by_region'] = dict(
                    (group, 0) for group in cfg['plastic_groups'])
                state['serial_batch_last_remesh_triggered'] = True
                state['serial_batch_last_next_group'] = active
                reason = \
                    'TARGET_COMPLETE_ELASTIC_AZ_EXEMPT_GLOBAL_REMESH_SOFTEN_YIELDED'
            elif plastic_az_complete(group_lambdas, config) and not state.get('correction_needed_groups'):
                state['phase'] = PHASE_COMPLETE
                controlled_remesh = False
                state['serial_continue_same_active'] = False
                state['serial_continue_active_group'] = None
                state['parallel_peeq_localization_active'] = False
                state['parallel_peeq_localization_group'] = None
                state['parallel_peeq_localization_reason'] = None
                success_map[active] = 0
                state['serial_success_count_by_region'] = success_map
                reason = 'ALL_PLASTIC_AZ_TARGETS_COMPLETE'
            elif no_plastic_material_model(config):
                # No yield wait or periodic material-reset remesh in this reference.
                # Geometry/solver-safety failures still use the existing remesh path.
                controlled_remesh = False
                state['serial_continue_same_active'] = True
                state['serial_continue_active_group'] = active
                state['trial_active_group'] = None
                state['trial_previous_lambda'] = None
                state['trial_command_lambda'] = None
                reason = 'POSTYIELD_GLOBAL_ELASTIC_CONTINUE_NO_PEEQ_REMESH_GATE'
            elif local_postyield_enabled(config):
                # Onset and target-completion remesh are handled below. Do not
                # add periodic material resets while other AZ sets are waiting.
                controlled_remesh = False
                state['serial_continue_same_active'] = True
                state['serial_continue_active_group'] = active
                state['trial_active_group'] = None
                state['trial_previous_lambda'] = None
                state['trial_command_lambda'] = None
                reason = 'LOCAL_AZ_CONTINUE_WITH_CURRENT_MATERIALS'
            elif global_sync_waiting_now:
                controlled_remesh = False
                state['phase'] = PHASE_SERIAL_PRE
                state['serial_continue_same_active'] = True
                state['serial_continue_active_group'] = active
                state['trial_active_group'] = None
                state['trial_previous_lambda'] = None
                state['trial_command_lambda'] = None
                state['parallel_peeq_localization_active'] = False
                state['parallel_peeq_localization_group'] = None
                state['parallel_peeq_localization_reason'] = None
                state['global_postyield_transition_ready_groups'] = [
                    group for group in cfg['plastic_groups']
                    if bool(state['plastic_started_by_region'].get(group, False))]
                state['global_postyield_transition_waiting_groups'] = [
                    group for group in cfg['plastic_groups']
                    if not bool(state['plastic_started_by_region'].get(group, False))]
                reason = 'ACCEPTED_PEEQ_SYNC_CONTINUE_UNREADY_AZ_NO_REMESH'
            elif (cfg['global_postyield_sync_enabled'] and
                    state.get('global_postyield_transition_requested', False) and
                    cfg[
                        'global_postyield_disable_periodic_remesh_after_transition']):
                controlled_remesh = False
                state['serial_continue_same_active'] = True
                state['serial_continue_active_group'] = active
                state['trial_active_group'] = None
                state['trial_previous_lambda'] = None
                state['trial_command_lambda'] = None
                state['parallel_peeq_localization_active'] = False
                state['parallel_peeq_localization_group'] = None
                state['parallel_peeq_localization_reason'] = None
                reason = 'POSTYIELD_GLOBAL_ELASTIC_CONTINUE_NO_PEEQ_REMESH_GATE'
            elif preyield_continue_without_remesh:
                controlled_remesh = False
                state['serial_continue_same_active'] = True
                state['serial_continue_active_group'] = active
                state['trial_active_group'] = None
                state['trial_previous_lambda'] = None
                state['trial_command_lambda'] = None
                state['parallel_peeq_localization_active'] = False
                state['parallel_peeq_localization_group'] = None
                state['parallel_peeq_localization_reason'] = None
                reason = 'SERIAL_MICROSTEP_ACCEPTED_PREYIELD_CONTINUE_TO_FIRST_PLASTIC'
            elif ((success_count >= required or active_complete or
                   localization_active) and
                  plastic_progress_ready):
                controlled_remesh = True
                state['serial_round_robin_cursor'] = next_round_robin_cursor(active, config)
                state['serial_continue_same_active'] = False
                state['serial_continue_active_group'] = None
                state['parallel_peeq_localization_active'] = False
                state['parallel_peeq_localization_group'] = None
                state['parallel_peeq_localization_reason'] = None
                success_map[active] = 0
                state['serial_success_count_by_region'] = success_map
                state['serial_batch_last_remesh_triggered'] = True
                state['serial_batch_last_next_group'] = 'AZ_%02d' % state['serial_round_robin_cursor']
                reason = 'SERIAL_BATCH_ACCEPTED_REMESH_AND_ADVANCE'
            else:
                controlled_remesh = False
                state['serial_continue_same_active'] = True
                state['serial_continue_active_group'] = active
                state['trial_active_group'] = None
                state['trial_previous_lambda'] = None
                state['trial_command_lambda'] = None
                if ((success_count >= required or active_complete) and
                        not plastic_progress_ready):
                    if (cfg['serial_remesh_requires_current_plastic_progress'] and
                            not plastic_progress_required_groups):
                        reason = ('SERIAL_MICROSTEP_ACCEPTED_WAIT_FOR_'
                                  'POSITIVE_APPLIED_PRESSURE')
                    else:
                        if localization_active:
                            reason = ('SERIAL_MICROSTEP_ACCEPTED_'
                                      'LOCALIZE_PEEQ_STALL')
                        else:
                            reason = ('SERIAL_MICROSTEP_ACCEPTED_WAIT_FOR_'
                                      'LOCAL_PLASTIC_PROGRESS')
                else:
                    reason = 'SERIAL_MICROSTEP_ACCEPTED_CONTINUE_SAME_AZ'
        if sync['enabled'] and not overshoot:
            transition_pending = global_postyield_transition_pending(state, config)
            new_material_transition = bool(individual and
                state.get('global_postyield_transition_requested', False) and
                not base_state.get('global_postyield_transition_requested', False))
            if collective_complete and not transition_pending and not new_material_transition:
                state['phase'] = PHASE_COMPLETE
                state['resume_trial_on_next_stage'] = False
                controlled_remesh = False
                reason = 'SYNCHRONIZED_ALL_AZ_EQUIVALENT_TARGETS_COMPLETE'
            elif state['phase'] in (PHASE_COMPLETE, PHASE_SUPPORT):
                # Command one alone is not proof of local pressure-target success.
                state['phase'] = (PHASE_SERIAL_ALL if
                    state.get('global_postyield_transition_requested', False)
                    else PHASE_SERIAL_PRE)
                state['resume_trial_on_next_stage'] = False
                controlled_remesh = False
                reason = 'SYNCHRONIZED_AZ_TARGET_FEEDBACK_CONTINUE'
        if individual and newly_completed and not overshoot:
            # Numerical reference reset is independent of the material switch.
            # Preserve any common-transition flags set by the existing policy.
            state['individual_completion_pending_remesh'] = True
            state['individual_completion_remesh_count'] = int(
                state.get('individual_completion_remesh_count', 0)) + 1
            state['individual_completion_material_reason'] = reason
            if state['phase'] == PHASE_COMPLETE:
                state['phase'] = (PHASE_SERIAL_ALL if
                    state.get('global_postyield_transition_requested', False)
                    else phase_before)
            state['resume_trial_on_next_stage'] = False
            controlled_remesh = True
            reason = 'INDIVIDUAL_AZ_TARGET_REACHED_REMESH'
        elif individual and state.get('individual_completion_pending_remesh', False):
            raise RuntimeError('Individual completion remesh was not committed before continuation')
        pending = local_postyield_pending_groups(state, config or {})
        state['local_postyield_pending_groups'] = pending
        if pending and not overshoot:
            # Material installation takes precedence even if the same accepted
            # frame also reaches the final length band. Verify the new law in a
            # subsequent solve; never label the old-law ODB as softened.
            state['phase'] = PHASE_SERIAL_ALL if all_plastic_started(state, config) else PHASE_SERIAL_PRE
            state['resume_trial_on_next_stage'] = False
            state['serial_continue_same_active'] = False
            state['serial_continue_active_group'] = None
            controlled_remesh = True
            reason = 'LOCAL_AZ_PEEQ_READY_REMESH_AND_SOFTEN'
        state['last_transition_reason'] = reason or 'CONTINUE_SAME_PHASE'
        if controlled_remesh:
            state['controlled_remesh_count'] = int(state.get('controlled_remesh_count', 0)) + 1
            state['serial_success_step_recovery_streak'] = 0
        return state, group_lambdas, controlled_remesh, reason

    _result = _Namespace()
    for _name, _value in locals().items():
        if not _name.startswith('_result'):
            setattr(_result, _name, _value)
    return _result

CONTROLLER = _build_controller()

def _build_folder_layout():
    import os

    PHASE_SERIAL_PRE = CONTROLLER.PHASE_SERIAL_PRE
    PHASE_SERIAL_ALL = CONTROLLER.PHASE_SERIAL_ALL
    normalize_state = CONTROLLER.normalize_state
    choose_serial_active = CONTROLLER.choose_serial_active


    def serial_root_for_chain(chain_root, master_work_dir='chain'):
        """Return a sibling SERIAL_AZ folder paired with chain, chain_1, ..."""
        chain_root = os.path.abspath(chain_root)
        parent = os.path.dirname(chain_root)
        base = os.path.basename(chain_root)
        master_work_dir = str(master_work_dir or 'chain')
        suffix = ''
        if base == master_work_dir:
            suffix = ''
        elif base.startswith(master_work_dir + '_'):
            suffix = base[len(master_work_dir):]
        else:
            suffix = '_' + base
        return os.path.join(parent, 'SERIAL_AZ' + suffix)


    def serial_phase_descriptor(handoff, config=None):
        handoff = handoff or {}
        config = config or {}
        state = normalize_state(handoff.get('v82_controller_state', {}), config)
        phase = state.get('phase')
        if phase not in (PHASE_SERIAL_PRE, PHASE_SERIAL_ALL):
            return None
        group_lambdas = handoff.get('group_lambda', {}) or {}
        if bool(state.get('resume_trial_on_next_stage', False)):
            active = state.get('trial_active_group')
        else:
            # Mirror v60_stage_feedback_runner.py exactly: a new serial stage
            # selects the next active group with choose_serial_active; only a
            # failed/resumed trial reuses trial_active_group.
            active = choose_serial_active(group_lambdas, state, config)
        if not active:
            active = 'AZ_NONE'
        mode = 'PREYIELD' if phase == PHASE_SERIAL_PRE else 'ROUNDROBIN'
        return {
            'phase': phase,
            'active_group': active,
            'mode': mode,
            'retry_pending': bool(state.get('serial_retry_pending', False)),
            'retry_count': int(state.get('serial_retry_count_current', 0)),
            'retry_reason': state.get('serial_retry_reason'),
        }


    def serial_stage_folder_name(serial_index, descriptor):
        active = str(descriptor.get('active_group', 'AZ_NONE')).upper().replace('_', '')
        mode = str(descriptor.get('mode', 'SERIAL')).upper()
        name = 'serial_%03d_%s_%s' % (int(serial_index), active, mode)
        if bool(descriptor.get('retry_pending', False)):
            name += '_RETRY%02d' % int(descriptor.get('retry_count', 0))
        return name


    def resolve_stage_directory(chain_root, serial_root, global_stage_index,
                                serial_index, handoff, config=None):
        descriptor = serial_phase_descriptor(handoff, config)
        if descriptor is None:
            return os.path.join(chain_root, 'stage_%03d' % int(global_stage_index)), None
        # Physically separate the pre-yield elastic preparation from the
        # plastic round-robin continuation.  This is storage-only: controller,
        # lambda, pressure, retry, remesh and stopping logic are unchanged.
        phase_folder = ('ELASTIC_PRELOAD' if descriptor.get('phase') == PHASE_SERIAL_PRE
                        else 'PLASTIC_ROUND_ROBIN')
        folder = serial_stage_folder_name(serial_index, descriptor)
        return os.path.join(serial_root, phase_folder, folder), descriptor

    _result = _Namespace()
    for _name, _value in locals().items():
        if not _name.startswith('_result'):
            setattr(_result, _name, _value)
    return _result

FOLDER_LAYOUT = _build_folder_layout()

def _build_inp_length():
    """Read CURRENT total wire lengths from exact Assembly-level Elsets in Job-3new.inp (V60).

    The set names are not invented, aliased, or renamed. The caller supplies the
    exact set names recorded in V48_HANDOFF.json / Job-3new.inp. For each exact
    Assembly-level Elset, V60 sums the lengths of all unique two-node wire elements
    belonging to that set:

        L_set = sum_e |x_b(e) - x_a(e)|

    Disconnected wire components are valid and are summed because the user grouped
    the desired region wires into one Assembly set. Components are never connected
    by an artificial angle-sorted segment. A same-name Nset may exist, but it is
    not used to invent connectivity. If an exact Assembly-level Elset is missing,
    V60 stops with an error.
    """

    import os
    import re
    import math


    def _attrs(line):
        out = {}
        parts = [p.strip() for p in line.split(',')]
        out['__keyword__'] = parts[0].upper()
        for p in parts[1:]:
            if '=' in p:
                k, v = p.split('=', 1)
                out[k.strip().lower()] = v.strip()
            elif p:
                out[p.lower()] = True
        return out


    def _read_expanded(path, stack=None):
        path = os.path.abspath(path)
        if stack is None:
            stack = []
        if path in stack:
            raise RuntimeError('Recursive *Include detected: ' + path)
        if not os.path.exists(path):
            raise RuntimeError('Missing input/include file: ' + path)
        stack = stack + [path]
        base = os.path.dirname(path)
        out = []
        with open(path, 'r') as f:
            lines = f.readlines()
        for line in lines:
            st = line.strip()
            if st.lower().startswith('*include'):
                a = _attrs(st)
                inc = a.get('input') or a.get('file')
                if not inc:
                    raise RuntimeError('*Include has no input= path in ' + path)
                inc = inc.strip().strip('"').strip("'")
                inc_path = inc if os.path.isabs(inc) else os.path.join(base, inc)
                out.extend(_read_expanded(inc_path, stack))
            else:
                out.append(line)
        return out


    def _collect_block(lines, i):
        data = []
        j = i + 1
        while j < len(lines):
            st = lines[j].lstrip()
            if st.startswith('*') and not st.startswith('**'):
                break
            if lines[j].strip() and not lines[j].lstrip().startswith('**'):
                data.append(lines[j].strip())
            j += 1
        return data, j


    def _float(s):
        return float(str(s).strip().replace('D', 'E').replace('d', 'e'))


    def _int(s):
        return int(float(str(s).strip()))


    def _empty_mesh(name):
        return {
            'name': name,
            'nodes': {},
            'elements': {},
            'nsets': {},
            'elsets': {},
        }


    def _append_set(mesh, kind, name, entry):
        key = str(name).upper()
        mesh[kind].setdefault(key, []).append(entry)


    def _parse_set_data(data, generate):
        raw = []
        for row in data:
            raw.extend([x.strip() for x in row.split(',') if x.strip()])
        if generate:
            vals = []
            ints = [_int(x) for x in raw]
            if len(ints) % 3 == 0:
                stride = 3
            elif len(ints) % 2 == 0:
                stride = 2
            else:
                raise RuntimeError('Invalid generated set data: ' + str(raw[:20]))
            for i in range(0, len(ints), stride):
                start = ints[i]
                end = ints[i + 1]
                step = ints[i + 2] if stride == 3 else 1
                if step == 0:
                    raise RuntimeError('Zero increment in generated set')
                stop = end + (1 if step > 0 else -1)
                vals.extend(list(range(start, stop, step)))
            return vals
        vals = []
        for x in raw:
            try:
                vals.append(_int(x))
            except Exception:
                vals.append(x)
        return vals


    def _parse_model(inp_path):
        lines = _read_expanded(inp_path)
        parts = {}
        global_mesh = _empty_mesh('__GLOBAL__')
        assembly_sets = {'nsets': {}, 'elsets': {}}
        instances = {}
        current_part = None
        in_assembly = False
        i = 0
        while i < len(lines):
            st = lines[i].strip()
            if not st or st.startswith('**'):
                i += 1
                continue
            low = st.lower()
            kw = st.split(',', 1)[0].strip().lower()
            if kw == '*part':
                a = _attrs(st)
                name = a.get('name')
                if not name:
                    raise RuntimeError('*Part without name')
                current_part = _empty_mesh(name)
                parts[name.upper()] = current_part
                i += 1
                continue
            if kw == '*end part':
                current_part = None
                i += 1
                continue
            if kw == '*assembly':
                in_assembly = True
                i += 1
                continue
            if kw == '*end assembly':
                in_assembly = False
                i += 1
                continue
            if kw == '*instance':
                a = _attrs(st)
                name = a.get('name')
                part = a.get('part')
                data, j = _collect_block(lines, i)
                translation = (0.0, 0.0, 0.0)
                rotation = None
                nums = []
                for row in data:
                    try:
                        nums.append([_float(x) for x in row.split(',') if x.strip()])
                    except Exception:
                        pass
                if nums and len(nums[0]) >= 3:
                    translation = tuple(nums[0][:3])
                if len(nums) >= 2 and len(nums[1]) >= 7:
                    rotation = tuple(nums[1][:7])
                if name and part:
                    instances[name.upper()] = {
                        'name': name,
                        'part': part,
                        'translation': translation,
                        'rotation': rotation,
                    }
                i = j
                continue

            target = current_part if current_part is not None else global_mesh
            if kw == '*node':
                data, j = _collect_block(lines, i)
                for row in data:
                    p = [x.strip() for x in row.split(',') if x.strip()]
                    if len(p) >= 3:
                        lab = _int(p[0])
                        c = [_float(x) for x in p[1:4]]
                        while len(c) < 3:
                            c.append(0.0)
                        target['nodes'][lab] = tuple(c[:3])
                i = j
                continue
            if kw == '*element':
                data, j = _collect_block(lines, i)
                element_type = (_attrs(st).get('type') or '').strip().upper()
                if element_type.startswith('CONN') or element_type in ('MASS', 'ROTARYI'):
                    # Non-geometric assembly elements do not contribute to boundary wire length.
                    # Connector connectivity may use qualified labels such as Part-2-1.214.
                    i = j
                    continue
                for row in data:
                    p = [x.strip() for x in row.split(',') if x.strip()]
                    if len(p) >= 3:
                        lab = _int(p[0])
                        conn = tuple(_int(x) for x in p[1:])
                        target['elements'][lab] = conn
                i = j
                continue
            if kw in ('*nset', '*elset'):
                a = _attrs(st)
                kind = 'nsets' if kw == '*nset' else 'elsets'
                attr = 'nset' if kind == 'nsets' else 'elset'
                name = a.get(attr)
                data, j = _collect_block(lines, i)
                if name:
                    entry = {
                        'values': _parse_set_data(data, bool(a.get('generate'))),
                        'instance': a.get('instance'),
                    }
                    if current_part is not None:
                        _append_set(current_part, kind, name, entry)
                    elif in_assembly:
                        assembly_sets[kind].setdefault(name.upper(), []).append(entry)
                    else:
                        _append_set(global_mesh, kind, name, entry)
                i = j
                continue
            i += 1
        return {
            'parts': parts,
            'global': global_mesh,
            'assembly_sets': assembly_sets,
            'instances': instances,
        }


    def _resolve_values(defs, name, seen=None):
        key = str(name).upper()
        if seen is None:
            seen = []
        if key in seen:
            raise RuntimeError('Recursive set reference: ' + ' -> '.join(seen + [key]))
        entries = defs.get(key, [])
        vals = []
        insts = []
        for entry in entries:
            if entry.get('instance'):
                insts.append(entry.get('instance'))
            for v in entry.get('values', []):
                if isinstance(v, int):
                    vals.append(v)
                else:
                    sub = str(v)
                    # Instance.label is allowed in assembly-level sets.
                    m = re.match(r'^([^\.]+)\.(\d+)$', sub)
                    if m:
                        insts.append(m.group(1))
                        vals.append(int(m.group(2)))
                    elif sub.upper() in defs:
                        subvals, subinsts = _resolve_values(defs, sub, seen + [key])
                        vals.extend(subvals)
                        insts.extend(subinsts)
                    else:
                        raise RuntimeError('Unsupported/non-numeric set token {0} in set {1}'.format(sub, name))
        # unique, stable
        out = []
        have = {}
        for v in vals:
            if v not in have:
                have[v] = True
                out.append(v)
        inst_out = []
        have_i = {}
        for v in insts:
            k = str(v).upper()
            if k not in have_i:
                have_i[k] = True
                inst_out.append(v)
        return out, inst_out


    def _rodrigues(point, axis_a, axis_b, angle_deg):
        ax = axis_b[0] - axis_a[0]
        ay = axis_b[1] - axis_a[1]
        az = axis_b[2] - axis_a[2]
        n = math.sqrt(ax * ax + ay * ay + az * az)
        if n <= 0.0:
            return point
        kx, ky, kz = ax / n, ay / n, az / n
        x = point[0] - axis_a[0]
        y = point[1] - axis_a[1]
        z = point[2] - axis_a[2]
        th = angle_deg * math.pi / 180.0
        c = math.cos(th)
        s = math.sin(th)
        dot = kx * x + ky * y + kz * z
        cx = ky * z - kz * y
        cy = kz * x - kx * z
        cz = kx * y - ky * x
        rx = x * c + cx * s + kx * dot * (1.0 - c)
        ry = y * c + cy * s + ky * dot * (1.0 - c)
        rz = z * c + cz * s + kz * dot * (1.0 - c)
        return (rx + axis_a[0], ry + axis_a[1], rz + axis_a[2])


    def _transform(coord, instance):
        if instance is None:
            return coord
        t = instance.get('translation') or (0.0, 0.0, 0.0)
        p = (coord[0] + t[0], coord[1] + t[1], coord[2] + t[2])
        r = instance.get('rotation')
        if r is not None:
            a = (r[0], r[1], r[2])
            b = (r[3], r[4], r[5])
            p = _rodrigues(p, a, b, r[6])
        return p


    def _candidate_contexts(model, set_name, kind):
        key = str(set_name).upper()
        out = []
        # Assembly-level set, normally with instance=...
        entries = model['assembly_sets'][kind].get(key, [])
        if entries:
            vals, inst_names = _resolve_values(model['assembly_sets'][kind], set_name)
            if not inst_names:
                # If only one instance exists, it is unambiguous.
                if len(model['instances']) == 1:
                    inst_names = [list(model['instances'].values())[0]['name']]
                elif model['global'][kind].get(key):
                    out.append((model['global'], None, vals, 'assembly-global'))
            for iname in inst_names:
                inst = model['instances'].get(str(iname).upper())
                if inst is None:
                    raise RuntimeError('Set {0} references unknown instance {1}'.format(set_name, iname))
                part = model['parts'].get(str(inst['part']).upper())
                if part is None:
                    raise RuntimeError('Instance {0} references missing part {1}'.format(iname, inst['part']))
                out.append((part, inst, vals, 'assembly-set'))
            if out:
                return out
        # Part-level set.  Match it to every instance of that part.
        for part in model['parts'].values():
            if key not in part[kind]:
                continue
            vals, _ = _resolve_values(part[kind], set_name)
            matched = [x for x in model['instances'].values() if str(x['part']).upper() == str(part['name']).upper()]
            if not matched:
                out.append((part, None, vals, 'part-set'))
            else:
                for inst in matched:
                    out.append((part, inst, vals, 'part-set'))
        # Global orphan-mesh set.
        if key in model['global'][kind]:
            vals, _ = _resolve_values(model['global'][kind], set_name)
            out.append((model['global'], None, vals, 'global-set'))
        return out



    def _distance(pa, pb):
        dx = pb[0] - pa[0]
        dy = pb[1] - pa[1]
        dz = pb[2] - pa[2]
        return math.sqrt(dx * dx + dy * dy + dz * dz)


    def _coords(mesh, inst, labels):
        out = {}
        for lab in labels:
            if int(lab) not in mesh['nodes']:
                raise RuntimeError('Set references missing node {0}'.format(lab))
            out[int(lab)] = _transform(mesh['nodes'][int(lab)], inst)
        return out


    def _order_path_from_edges(edges):
        """Same topology rule as az_open_boundary_length...v31.py."""
        adjacency = {}
        for a, b in edges:
            adjacency.setdefault(int(a), []).append(int(b))
            adjacency.setdefault(int(b), []).append(int(a))

        deg1 = [k for k, v in adjacency.items() if len(v) == 1]
        bad = [k for k, v in adjacency.items() if len(v) not in (1, 2)]
        if bad:
            raise RuntimeError('Open boundary set has branch/duplicate nodes. Degree not 1 or 2: ' + str(bad[:30]))

        if len(deg1) == 2:
            start = deg1[0]
            is_closed = False
        elif len(deg1) == 0:
            start = int(edges[0][0])
            is_closed = True
        else:
            raise RuntimeError('Expected an open path with 2 endpoints or a closed loop. Endpoint nodes: ' + str(deg1[:30]))

        ordered = []
        prev = None
        cur = start
        max_steps = len(adjacency) + 5
        for _ in range(max_steps):
            ordered.append(cur)
            nbrs = adjacency[cur]
            candidates = [n for n in nbrs if n != prev]
            if not candidates:
                break
            nxt = candidates[0]
            prev, cur = cur, nxt
            if is_closed and cur == start:
                break

        if is_closed:
            if cur != start:
                raise RuntimeError('Could not close loop from element connectivity.')
            if len(ordered) != len(adjacency):
                raise RuntimeError('Closed-loop ordering visited {0} nodes but expected {1}.'.format(len(ordered), len(adjacency)))
        else:
            if len(ordered) != len(adjacency):
                raise RuntimeError('Open-path ordering visited {0} nodes but expected {1}.'.format(len(ordered), len(adjacency)))
            if ordered[-1] not in deg1:
                raise RuntimeError('Open-path ordering did not end at an endpoint.')
        return ordered, is_closed


    def _sort_labels_by_angle(labels, coord_map):
        pts = []
        for lab in labels:
            p = coord_map[int(lab)]
            pts.append((p[0], p[1], int(lab)))
        cx = sum([p[0] for p in pts]) / float(len(pts))
        cy = sum([p[1] for p in pts]) / float(len(pts))
        pts.sort(key=lambda p: math.atan2(p[1] - cy, p[0] - cx))
        return [p[2] for p in pts]


    def _polyline_length(order, coord_map, closed=False):
        if len(order) < 2:
            raise RuntimeError('Need at least 2 points for boundary length.')
        total = 0.0
        last = len(order) if closed else len(order) - 1
        for i in range(last):
            a = order[i]
            b = order[(i + 1) % len(order)]
            total += _distance(coord_map[a], coord_map[b])
        return total


    def _component_count(edges):
        if not edges:
            return 0
        node_to_edges = {}
        for i, (a, b) in enumerate(edges):
            node_to_edges.setdefault(a, []).append(i)
            node_to_edges.setdefault(b, []).append(i)
        unseen = dict((i, True) for i in range(len(edges)))
        count = 0
        while unseen:
            count += 1
            start = next(iter(unseen))
            stack = [start]
            while stack:
                ei = stack.pop()
                if ei not in unseen:
                    continue
                del unseen[ei]
                a, b = edges[ei]
                stack.extend(node_to_edges.get(a, []))
                stack.extend(node_to_edges.get(b, []))
        return count


    def _unique_edges(mesh, element_labels):
        edges = []
        seen = {}
        for elab in element_labels:
            conn = mesh['elements'].get(int(elab))
            if conn is None:
                raise RuntimeError('Set references missing element {0}'.format(elab))
            if len(conn) < 2:
                continue
            a, b = int(conn[0]), int(conn[1])
            key = (a, b) if a <= b else (b, a)
            if key not in seen:
                seen[key] = True
                edges.append((a, b))
        return edges


    def _unique_node_labels_from_edges(edges):
        out = []
        seen = {}
        for a, b in edges:
            for n in (int(a), int(b)):
                if n not in seen:
                    seen[n] = True
                    out.append(n)
        return out


    def _unique_ints(values):
        out = []
        seen = {}
        for v in values:
            n = int(v)
            if n not in seen:
                seen[n] = True
                out.append(n)
        return out


    def _same_context(a, b):
        ma, ia = a[0], a[1]
        mb, ib = b[0], b[1]
        if ma is not mb:
            return False
        na = ia['name'].upper() if ia else ''
        nb = ib['name'].upper() if ib else ''
        return na == nb


    def _fallback_labels(model, set_name, mesh, inst, edge_labels):
        """Prefer a same-name Nset in the same context, as the ODB extractor does."""
        nc = _candidate_contexts(model, set_name, 'nsets')
        if len(nc) == 1 and _same_context((mesh, inst, None, None), nc[0]):
            return _unique_ints(nc[0][2]), 'matching-nset'
        return _unique_node_labels_from_edges(edge_labels), 'elset-nodes'


    def _component_edge_lengths(edges, coord_map):
        """Return component lengths by summing the actual element edges."""
        node_to_edges = {}
        for i, (a, b) in enumerate(edges):
            node_to_edges.setdefault(int(a), []).append(i)
            node_to_edges.setdefault(int(b), []).append(i)
        unseen = dict((i, True) for i in range(len(edges)))
        lengths = []
        edge_counts = []
        node_counts = []
        while unseen:
            start = next(iter(unseen))
            stack = [start]
            comp_edges = []
            comp_nodes = {}
            while stack:
                ei = stack.pop()
                if ei not in unseen:
                    continue
                del unseen[ei]
                a, b = edges[ei]
                comp_edges.append((a, b))
                comp_nodes[int(a)] = True
                comp_nodes[int(b)] = True
                stack.extend(node_to_edges.get(int(a), []))
                stack.extend(node_to_edges.get(int(b), []))
            total = 0.0
            for a, b in comp_edges:
                total += _distance(coord_map[int(a)], coord_map[int(b)])
            lengths.append(total)
            edge_counts.append(len(comp_edges))
            node_counts.append(len(comp_nodes))
        return lengths, edge_counts, node_counts


    def assembly_elset_case_map(inp_path):
        """Return {UPPER_NAME: exact_case_name} for Assembly-level Elsets."""
        lines = _read_expanded(inp_path)
        in_assembly = False
        out = {}
        for line in lines:
            st = line.strip()
            if not st or st.startswith('**'):
                continue
            kw = st.split(',', 1)[0].strip().lower()
            if kw == '*assembly':
                in_assembly = True
                continue
            if kw == '*end assembly':
                in_assembly = False
                continue
            if in_assembly and kw == '*elset':
                a = _attrs(st)
                name = a.get('elset')
                if name:
                    out[str(name).upper()] = str(name)
        return out


    def assembly_elset_names(inp_path):
        return [v for k, v in sorted(assembly_elset_case_map(inp_path).items())]


    def _measure_one(model, set_name):
        key = str(set_name).upper()
        if key not in model['assembly_sets']['elsets']:
            raise RuntimeError(
                'Exact Assembly-level Elset not found for length measurement: {0}'.format(set_name))

        ec = _candidate_contexts(model, set_name, 'elsets')
        assembly_ec = [x for x in ec if str(x[3]).lower().startswith('assembly-set')]
        if len(assembly_ec) != 1:
            raise RuntimeError(
                'Assembly-level Elset {0} did not resolve to one unique instance: {1}'.format(
                    set_name, [x[1]['name'] if x[1] else x[0]['name'] for x in assembly_ec]))

        mesh, inst, element_labels, source = assembly_ec[0]
        edges = _unique_edges(mesh, element_labels)
        if not edges:
            raise RuntimeError('No unique two-node wire element edges found in Assembly Elset ' + str(set_name))
        labels = _unique_node_labels_from_edges(edges)
        cmap = _coords(mesh, inst, labels)
        component_lengths, component_edges, component_nodes = _component_edge_lengths(edges, cmap)
        total_length = sum(component_lengths)

        return total_length, {
            'source': source + ':exact-elset-total-wire-length',
            'instance': inst['name'] if inst else '',
            'elements': len(element_labels),
            'edges': len(edges),
            'nodes': len(labels),
            'components': len(component_lengths),
            'component_lengths': component_lengths,
            'component_edge_counts': component_edges,
            'component_node_counts': component_nodes,
            'ordering': 'assembly_elset_total_wire_length',
            'topology': 'sum_unique_element_edges',
            'closed_path': False,
            'fallback_reason': '',
            'requested_set_name': str(set_name),
            'resolved_set_name': str(set_name),
        }


    def measure_open_boundary_lengths(inp_path, set_names):
        model = _parse_model(inp_path)
        lengths = {}
        details = {}
        for name in set_names:
            length, detail = _measure_one(model, name)
            lengths[name] = float(length)
            details[name] = detail
        return lengths, details


    def read_expanded_inp_text(inp_path):
        """Return a monolithic input text with recursive *Include files expanded."""
        return ''.join(_read_expanded(inp_path))

    _result = _Namespace()
    for _name, _value in locals().items():
        if not _name.startswith('_result'):
            setattr(_result, _name, _value)
    return _result

INP_LENGTH = _build_inp_length()

def _build_peeq_policy():
    import csv
    import json
    import math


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


    def norm(value):
        return str(value).strip().upper()


    def float_token(value):
        return float(str(value).strip().replace('D', 'E').replace('d', 'e'))


    def is_keyword(line):
        s = line.lstrip()
        return s.startswith('*') and not s.startswith('**')


    def parse_attrs(header):
        out = {}
        parts = [x.strip() for x in header.split(',')]
        out['__keyword__'] = parts[0].upper()
        for part in parts[1:]:
            if '=' in part:
                key, value = part.split('=', 1)
                out[key.strip().lower()] = value.strip()
            elif part:
                out[part.lower()] = True
        return out


    def parse_job3_material_database(inp_text):
        lines = inp_text.replace('\r\n', '\n').replace('\r', '\n').split('\n')
        db = {}
        current = None
        i = 0
        while i < len(lines):
            line = lines[i]
            if not is_keyword(line):
                i += 1
                continue
            attrs = parse_attrs(line)
            keyword = attrs['__keyword__']
            j = i + 1
            while j < len(lines) and not is_keyword(lines[j]):
                j += 1
            data = lines[i + 1:j]
            if keyword == '*MATERIAL':
                current = attrs.get('name')
                if current is not None:
                    db.setdefault(current, {'elastic_E': None, 'plastic': [], 'plastic_header': None})
            elif keyword == '*ELASTIC' and current is not None:
                for row in data:
                    st = row.strip()
                    if not st or st.startswith('**'):
                        continue
                    parts = [x.strip() for x in row.split(',')]
                    if parts:
                        db[current]['elastic_E'] = float_token(parts[0])
                        break
            elif keyword == '*PLASTIC' and current is not None:
                table = []
                for row in data:
                    st = row.strip()
                    if not st or st.startswith('**'):
                        continue
                    parts = [x.strip() for x in row.split(',')]
                    if len(parts) >= 2:
                        table.append((float_token(parts[0]), float_token(parts[1])))
                if table:
                    table.sort(key=lambda x: x[1])
                    db[current]['plastic'] = table
                    db[current]['plastic_header'] = line.strip()
            i = j
        return db


    def choose_az_plastic_materials(material_db, configured_names):
        lookup = dict((norm(name), name) for name in material_db)
        selected = []
        for requested in configured_names or []:
            actual = lookup.get(norm(requested))
            if actual is not None and material_db[actual].get('plastic'):
                selected.append(actual)
        if selected:
            return selected
        for name in sorted(material_db.keys()):
            upper = norm(name)
            if material_db[name].get('plastic') and ('CELL' in upper or 'WALL' in upper or 'CUTICLE' in upper):
                selected.append(name)
        if selected:
            return selected
        return [name for name in sorted(material_db.keys()) if material_db[name].get('plastic')]


    def median(values):
        vals = sorted([float(v) for v in values])
        n = len(vals)
        if n == 0:
            return 0.0
        middle = n // 2
        if n % 2:
            return vals[middle]
        return 0.5 * (vals[middle - 1] + vals[middle])


    def read_az_element_peeq(csv_path, selected_materials):
        selected = set(norm(x) for x in selected_materials)
        rows = []
        with open(csv_path, 'r') as f:
            for row in csv.DictReader(f):
                try:
                    element = int(float(row['element']))
                    value = max(0.0, float_token(row['PEEQ']))
                except Exception:
                    continue
                material = row.get('material', 'UNKNOWN')
                rows.append({'element': element, 'material': material, 'PEEQ': value})
        if not rows:
            raise RuntimeError('No AZ PEEQ rows were found in ' + csv_path)

        eligible = [r for r in rows if norm(r['material']) in selected or norm(r['material']).startswith('UNKNOWN')]
        if not eligible:
            eligible = list(rows)

        by_element = {}
        point_count = {}
        for row in eligible:
            element = row['element']
            by_element[element] = max(by_element.get(element, 0.0), row['PEEQ'])
            point_count[element] = point_count.get(element, 0) + 1
        return by_element, point_count, rows


    def _history_without_source(previous_handoff, source_job):
        history = list(previous_handoff.get('v60_plastic_history', []))
        kept = []
        for entry in history:
            if norm(entry.get('source_job', '')) != norm(source_job):
                kept.append(entry)
        return kept


    def compute_peeq_decision(by_element, previous_handoff, source_job, tolerance, fraction_threshold):
        original_history = list(previous_handoff.get('v60_plastic_history', []))
        history = _history_without_source(previous_handoff, source_job)
        if history:
            previous_cumulative = float(history[-1].get('cumulative_peeq_after', 0.0))
            previous_started = bool(history[-1].get('plastic_started_after', False))
        elif original_history:
            # The only retained history entries were for this same source job.
            # Recover the state immediately before that job so rerunning the report
            # is idempotent even after several earlier remesh stages.
            matching = [entry for entry in original_history
                        if norm(entry.get('source_job', '')) == norm(source_job)]
            if matching:
                previous_cumulative = float(matching[-1].get('previous_cumulative_peeq', 0.0))
                previous_started = bool(matching[-1].get('previous_plastic_started', False))
            else:
                previous_cumulative = 0.0
                previous_started = False
        else:
            # Compatibility with an older handoff that has no explicit history.
            previous_cumulative = float(previous_handoff.get('v60_cumulative_peeq', 0.0))
            previous_started = bool(previous_handoff.get('v60_plastic_started', False))

        element_values = dict((int(k), max(0.0, float(v))) for k, v in by_element.items())
        total = len(element_values)
        if total == 0:
            raise RuntimeError('No AZ elements were available for the element-level PEEQ decision')
        effective_values = dict((k, (v if v > float(tolerance) else 0.0))
                                for k, v in element_values.items())
        yielded = len([v for v in effective_values.values() if v > 0.0])
        fraction = float(yielded) / float(total)
        current_trigger = fraction >= float(fraction_threshold)
        plastic_started_after = previous_started or current_trigger
        representative = median(effective_values.values())
        incremental_used = representative if plastic_started_after else 0.0
        cumulative_after = previous_cumulative + max(0.0, incremental_used)

        entry = {
            'source_job': source_job,
            'total_az_elements': total,
            'yielded_az_elements': yielded,
            'yielded_element_fraction': fraction,
            'peeq_tolerance': float(tolerance),
            'fraction_threshold': float(fraction_threshold),
            'element_representative_rule': 'maximum PEEQ over all AZ material/section points in each element',
            'global_representative_rule': 'median of AZ element maxima',
            'current_median_element_max_peeq': representative,
            'previous_plastic_started': previous_started,
            'current_fraction_trigger': current_trigger,
            'plastic_started_after': plastic_started_after,
            'previous_cumulative_peeq': previous_cumulative,
            'incremental_peeq_used': incremental_used,
            'cumulative_peeq_after': cumulative_after,
        }
        history.append(entry)
        return entry, history


    def interpolate_table(table, peeq_position):
        rows = sorted([(float(s), float(p)) for s, p in table], key=lambda x: x[1])
        if len(rows) == 1:
            return rows[0][0], 0.0
        p0 = float(peeq_position)
        if p0 <= rows[0][1]:
            left, right = rows[0], rows[1]
        elif p0 >= rows[-1][1]:
            left, right = rows[-2], rows[-1]
        else:
            left, right = rows[0], rows[1]
            for idx in range(len(rows) - 1):
                if rows[idx][1] <= p0 <= rows[idx + 1][1]:
                    left, right = rows[idx], rows[idx + 1]
                    break
        dp = right[1] - left[1]
        slope = (right[0] - left[0]) / dp if abs(dp) > 1.0e-30 else 0.0
        return left[0] + slope * (p0 - left[1]), slope


    def _fallback_modulus(config, material_name):
        mapping = config.get('fallback_elastic_modulus_MPa', {})
        for key, value in mapping.items():
            if norm(key) == norm(material_name):
                return float(value)
        return None



    def build_configured_hardening_table(job3_table, E, config):
        """Return the immutable source curve used for remesh rebasing.

        JOB3_CURVE preserves the original table.  LINEAR_TANGENT_RATIO keeps the
        first Job-3 yield stress but replaces the post-yield slope by ratio*E on
        the equivalent plastic-strain axis.
        """
        rows = sorted([(float(stress), float(peeq)) for stress, peeq in job3_table],
                      key=lambda x: x[1])
        if not rows:
            raise RuntimeError('Cannot build a hardening table from an empty Job-3 Plastic table')
        mode = str(config.get('plastic_hardening_mode', 'JOB3_CURVE')).strip().upper()
        first_yield = float(rows[0][0])
        if mode == 'JOB3_CURVE':
            return rows, {
                'hardening_source_mode': mode,
                'plastic_tangent_modulus_ratio': None,
                'postyield_tangent_modulus_MPa': None,
            }
        if mode != 'LINEAR_TANGENT_RATIO':
            raise RuntimeError('Unknown plastic_hardening_mode: ' + mode)

        ratio = max(0.0, float(config.get('plastic_tangent_modulus_ratio', 0.1)))
        tangent = ratio * float(E)
        max_peeq = max(0.0, float(config.get('plastic_table_max_peeq', 1.0)))
        increment = max(1.0e-12, float(config.get('plastic_table_peeq_increment', 0.1)))
        n = max(1, int(math.ceil(max_peeq / increment)))
        table = []
        for index in range(n + 1):
            peeq = min(max_peeq, index * increment)
            table.append((first_yield + tangent * peeq, peeq))
        if table[-1][1] < max_peeq - 1.0e-12:
            table.append((first_yield + tangent * max_peeq, max_peeq))
        if len(table) == 1:
            table.append((first_yield + tangent * increment, increment))
        return table, {
            'hardening_source_mode': mode,
            'plastic_tangent_modulus_ratio': ratio,
            'postyield_tangent_modulus_MPa': tangent,
        }

    def build_job3_based_tables(material_db, selected_materials, decision, az_engineering_strain, config):
        result = {}
        metadata = {}
        plastic_started = bool(decision['plastic_started_after'])
        cumulative_peeq = float(decision['cumulative_peeq_after'])
        restart_strain = float(config.get('restart_yield_elastic_strain', 0.01))
        restart_mode = str(config.get('plastic_restart_yield_mode', 'E_TIMES_RESTART_STRAIN')).strip().upper()
        min_remaining = float(config.get('minimum_preyield_remaining_elastic_strain', 1.0e-5))
        extrapolation_dp = float(config.get('plastic_extrapolation_increment', 0.1))
        eps_total = (0.0 if config.get('diagnostic_element_history_enabled', False)
                     else max(0.0, float(az_engineering_strain)))
        postyield_linear = str(config.get(
            'postyield_material_mode', '')).strip().upper() == \
            'LOCAL_LINEAR_ELASTIC_AFTER_PEEQ_ONSET'

        for material in selected_materials:
            record = material_db[material]
            job3_table = sorted([(float(s), float(p)) for s, p in record.get('plastic', [])], key=lambda x: x[1])
            if not job3_table:
                raise RuntimeError('Job-3 Plastic table is missing for material ' + material)
            E = record.get('elastic_E')
            if E is None:
                E = _fallback_modulus(config, material)
            if E is None or float(E) <= 0.0:
                raise RuntimeError('Elastic modulus could not be read from Job-3 for material ' + material)
            E = float(E)
            table, hardening_meta = build_configured_hardening_table(job3_table, E, config)
            first_yield = float(job3_table[0][0])
            original_yield_strain = first_yield / E

            rows = []
            if plastic_started and postyield_linear:
                # The downstream exact-material applicator removes *Plastic and
                # replaces E by postyield_linear_elastic_modulus_ratio * E.  Keep
                # a valid source table in the CSV only for exact material lineage;
                # no remesh-yield offset (including the legacy 0.01 percent value)
                # is applied to the solver input in this branch.
                for stress, plastic_strain in table:
                    rows.append((stress, plastic_strain, plastic_strain,
                                 'POSTYIELD_LINEAR_ELASTIC_LINEAGE_ONLY'))
                remaining_raw = 0.0
                remaining_used = 0.0
                mode = 'POSTYIELD_LINEAR_ELASTIC_PENDING_APPLY'
                reference_stress = first_yield
                slope = None
            elif not plastic_started:
                remaining_raw = original_yield_strain - eps_total
                remaining_used = max(min_remaining, remaining_raw)
                new_first = E * remaining_used
                for stress, plastic_strain in table:
                    rows.append((new_first + (stress - first_yield), plastic_strain, plastic_strain, 'PREYIELD_JOB3_OFFSET'))
                mode = 'PREYIELD_JOB3_OFFSET'
                reference_stress = first_yield
                slope = None
            else:
                reference_stress, slope = interpolate_table(table, cumulative_peeq)
                if restart_mode == 'JOB3_FIRST_YIELD':
                    new_first = first_yield
                    effective_restart_strain = first_yield / E
                elif restart_mode == 'E_TIMES_RESTART_STRAIN':
                    new_first = E * restart_strain
                    effective_restart_strain = restart_strain
                else:
                    raise RuntimeError('Unknown plastic_restart_yield_mode: ' + restart_mode)
                rows.append((new_first, 0.0, cumulative_peeq, 'PLASTIC_JOB3_CUMULATIVE_REBASE'))
                for stress, plastic_strain in table:
                    if plastic_strain > cumulative_peeq + 1.0e-12:
                        new_stress = max(new_first, new_first + (stress - reference_stress))
                        rows.append((new_stress, plastic_strain - cumulative_peeq, plastic_strain, 'PLASTIC_JOB3_REMAINING_HARDENING'))
                if len(rows) == 1:
                    rows.append((new_first + max(0.0, slope) * extrapolation_dp,
                                 extrapolation_dp, cumulative_peeq + extrapolation_dp,
                                 'PLASTIC_JOB3_LINEAR_EXTRAPOLATION'))
                remaining_raw = effective_restart_strain
                remaining_used = effective_restart_strain
                mode = 'PLASTIC_JOB3_CUMULATIVE_REBASE'

            if rows[0][0] <= 0.0 or abs(rows[0][1]) > 1.0e-12:
                raise RuntimeError('Invalid first rebased Plastic row for ' + material)
            result[material] = rows
            metadata[material] = {
                'material': material,
                'mode': mode,
                'E_MPa': E,
                'job3_first_yield_MPa': first_yield,
                'job3_yield_onset_strain': original_yield_strain,
                'job3_total_AZ_engineering_strain': eps_total,
                'remaining_elastic_strain_raw': remaining_raw,
                'remaining_elastic_strain_used': remaining_used,
                'restart_yield_elastic_strain': remaining_used,
                'new_first_yield_MPa': rows[0][0],
                'cumulative_peeq_used': cumulative_peeq if plastic_started else 0.0,
                'job3_reference_stress_at_cumulative_peeq': reference_stress,
                'local_hardening_slope': slope,
                'plastic_restart_yield_mode': (
                    'NOT_APPLICABLE_LINEAR_ELASTIC' if
                    (plastic_started and postyield_linear) else
                    (restart_mode if plastic_started else 'PREYIELD_OFFSET')),
                'hardening_source_mode': hardening_meta['hardening_source_mode'],
                'plastic_tangent_modulus_ratio': hardening_meta['plastic_tangent_modulus_ratio'],
                'postyield_tangent_modulus_MPa': hardening_meta['postyield_tangent_modulus_MPa'],
            }
        return result, metadata


    def write_element_peeq_csv(path, by_element, point_count, tolerance):
        with open(path, 'w') as f:
            writer = csv.writer(f)
            writer.writerow(['element', 'material_point_count', 'element_max_PEEQ', 'yielded_above_tolerance'])
            for element in sorted(by_element.keys()):
                value = float(by_element[element])
                writer.writerow([element, point_count.get(element, 0), '%.16e' % value, str(value > float(tolerance))])


    def write_plastic_table_outputs(csv_path, txt_path, tables, metadata, decision, job3_path):
        columns = [
            'group', 'material_name_preserved', 'mode', 'effective_modulus_E',
            'hardening_source_mode', 'plastic_tangent_modulus_ratio', 'postyield_tangent_modulus_MPa',
            'job3_first_yield', 'job3_yield_onset_strain', 'job3_AZ_engineering_strain',
            'yielded_element_fraction', 'fraction_threshold', 'current_median_element_max_PEEQ',
            'cumulative_PEEQ_used', 'remaining_elastic_strain_used', 'restart_yield_strain_target',
            'new_first_yield', 'new_yield_stress', 'new_plastic_strain',
            'job3_original_PEEQ_position', 'row_type'
        ]
        with open(csv_path, 'w') as f:
            writer = csv.DictWriter(f, fieldnames=columns)
            writer.writeheader()
            for material in sorted(tables.keys()):
                meta = metadata[material]
                for stress, new_peeq, original_peeq, row_type in tables[material]:
                    writer.writerow({
                        'group': 'AZ',
                        'material_name_preserved': material,
                        'mode': meta['mode'],
                        'effective_modulus_E': '%.16e' % meta['E_MPa'],
                        'hardening_source_mode': meta.get('hardening_source_mode'),
                        'plastic_tangent_modulus_ratio': ('' if meta.get('plastic_tangent_modulus_ratio') is None else '%.16e' % meta['plastic_tangent_modulus_ratio']),
                        'postyield_tangent_modulus_MPa': ('' if meta.get('postyield_tangent_modulus_MPa') is None else '%.16e' % meta['postyield_tangent_modulus_MPa']),
                        'job3_first_yield': '%.16e' % meta['job3_first_yield_MPa'],
                        'job3_yield_onset_strain': '%.16e' % meta['job3_yield_onset_strain'],
                        'job3_AZ_engineering_strain': '%.16e' % meta['job3_total_AZ_engineering_strain'],
                        'yielded_element_fraction': '%.16e' % decision['yielded_element_fraction'],
                        'fraction_threshold': '%.16e' % decision['fraction_threshold'],
                        'current_median_element_max_PEEQ': '%.16e' % decision['current_median_element_max_peeq'],
                        'cumulative_PEEQ_used': '%.16e' % meta['cumulative_peeq_used'],
                        'remaining_elastic_strain_used': '%.16e' % meta['remaining_elastic_strain_used'],
                        'restart_yield_strain_target': '%.16e' % meta['restart_yield_elastic_strain'],
                        'new_first_yield': '%.16e' % meta['new_first_yield_MPa'],
                        'new_yield_stress': '%.16e' % stress,
                        'new_plastic_strain': '%.16e' % new_peeq,
                        'job3_original_PEEQ_position': '%.16e' % original_peeq,
                        'row_type': row_type,
                    })

        lines = []
        lines.append('V67 JOB-3-BASED AZ PLASTIC TABLES')
        lines.append('Immutable Job-3 source: ' + job3_path)
        lines.append('AZ plastic decision: %d/%d elements yielded, fraction=%.8e, threshold=%.8e' % (
            decision['yielded_az_elements'], decision['total_az_elements'],
            decision['yielded_element_fraction'], decision['fraction_threshold']))
        lines.append('Plastic branch after this stage: ' + str(decision['plastic_started_after']))
        lines.append('Current representative incremental PEEQ: %.8e' % decision['incremental_peeq_used'])
        lines.append('Cumulative PEEQ on the immutable Job-3 curve: %.8e' % decision['cumulative_peeq_after'])
        lines.append('')
        for material in sorted(tables.keys()):
            meta = metadata[material]
            lines.append('MATERIAL: ' + material)
            lines.append('  mode=' + meta['mode'])
            lines.append('  E_equivalent=%.12e MPa' % meta['E_MPa'])
            lines.append('  hardening source=' + str(meta.get('hardening_source_mode')))
            if meta.get('postyield_tangent_modulus_MPa') is not None:
                lines.append('  post-yield tangent=%.12e MPa (= %.6f * E)' % (
                    meta['postyield_tangent_modulus_MPa'], meta['plastic_tangent_modulus_ratio']))
            lines.append('  Job-3 yield onset strain=%.12e' % meta['job3_yield_onset_strain'])
            lines.append('  new first yield=%.12e MPa' % meta['new_first_yield_MPa'])
            lines.append('  *Plastic, extrapolation=LINEAR')
            for stress, new_peeq, original_peeq, row_type in tables[material]:
                lines.append('  %.12e, %.12e    ** %s; Job3_PEEQ=%.12e' % (
                    stress, new_peeq, row_type, original_peeq))
            lines.append('')
        write_text(txt_path, '\n'.join(lines) + '\n')

    _result = _Namespace()
    for _name, _value in locals().items():
        if not _name.startswith('_result'):
            setattr(_result, _name, _value)
    return _result

PEEQ_POLICY = _build_peeq_policy()

def _build_thickness():
    import csv


    def read_text(path):
        with open(path, 'r') as f:
            return f.read()


    def write_text(path, text):
        with open(path, 'w') as f:
            f.write(text)


    def norm(value):
        return str(value).strip().upper()


    def float_token(value):
        return float(str(value).strip().replace('D', 'E').replace('d', 'e'))


    def is_keyword(line):
        s = line.lstrip()
        return s.startswith('*') and not s.startswith('**')


    def parse_attrs(header):
        out = {}
        parts = [x.strip() for x in header.split(',')]
        out['__keyword__'] = parts[0].upper()
        for part in parts[1:]:
            if '=' in part:
                key, value = part.split('=', 1)
                out[key.strip().lower()] = value.strip()
            elif part:
                out[part.lower()] = True
        return out


    def parse_shell_sections(inp_text):
        lines = inp_text.replace('\r\n', '\n').replace('\r', '\n').split('\n')
        sections = []
        i = 0
        while i < len(lines):
            line = lines[i]
            if not is_keyword(line):
                i += 1
                continue
            attrs = parse_attrs(line)
            keyword = attrs['__keyword__']
            j = i + 1
            while j < len(lines) and not is_keyword(lines[j]):
                j += 1
            data = lines[i + 1:j]
            if keyword == '*SHELL SECTION':
                elset = attrs.get('elset')
                if elset:
                    layers = []
                    if 'composite' in attrs:
                        layer_index = 0
                        for row in data:
                            st = row.strip()
                            if not st or st.startswith('**'):
                                continue
                            parts = [x.strip() for x in row.split(',')]
                            if len(parts) >= 3:
                                try:
                                    thickness = float_token(parts[0])
                                except Exception:
                                    continue
                                layer_index += 1
                                layers.append({
                                    'layer_index': layer_index,
                                    'material': parts[2],
                                    'thickness': thickness,
                                    'composite': True,
                                })
                    else:
                        material = attrs.get('material', 'UNKNOWN')
                        for row in data:
                            st = row.strip()
                            if not st or st.startswith('**'):
                                continue
                            parts = [x.strip() for x in row.split(',')]
                            try:
                                thickness = float_token(parts[0])
                            except Exception:
                                continue
                            layers.append({
                                'layer_index': 1,
                                'material': material,
                                'thickness': thickness,
                                'composite': False,
                            })
                            break
                    if layers:
                        sections.append({
                            'elset': elset,
                            'header': line.strip(),
                            'composite': 'composite' in attrs,
                            'layers': layers,
                        })
            i = j
        return sections


    def read_group_scales(length_csv):
        scales = {}
        with open(length_csv, 'r') as f:
            for row in csv.DictReader(f):
                group = str(row.get('group', '')).strip().upper()
                if group:
                    scales[group] = float(row['biaxial_thickness_scale'])
        return scales


    def choose_section_group(section, selected_az_materials, section_group_map):
        for key, group in (section_group_map or {}).items():
            if norm(key) == norm(section['elset']):
                return str(group).strip().upper()
        selected = set(norm(x) for x in selected_az_materials)
        if any(norm(layer['material']) in selected for layer in section['layers']):
            return 'AZ'
        return None


    def build_job3_thickness_rows(job3_text, length_csv, selected_az_materials, config):
        sections = parse_shell_sections(job3_text)
        scales = read_group_scales(length_csv)
        rows = []
        warnings = []
        for section in sections:
            group = choose_section_group(section, selected_az_materials, config.get('section_group_map', {}))
            if group is None:
                continue
            if group not in scales:
                warnings.append('No thickness scale was available for section %s group %s' % (section['elset'], group))
                continue
            scale = float(scales[group])
            base_total = sum(float(layer['thickness']) for layer in section['layers'])
            new_total = base_total * scale
            for layer in section['layers']:
                rows.append({
                    'group': group,
                    'section_elset': section['elset'],
                    'composite': str(bool(section['composite'])),
                    'layer_index': int(layer['layer_index']),
                    'material': layer['material'],
                    'job3_layer_thickness': float(layer['thickness']),
                    'thickness_scale': scale,
                    'new_layer_thickness': float(layer['thickness']) * scale,
                    'job3_total_section_thickness': base_total,
                    'new_total_section_thickness': new_total,
                })
        return rows, warnings


    def write_thickness_outputs(csv_path, txt_path, rows, warnings, job3_path):
        fields = [
            'group', 'section_elset', 'composite', 'layer_index', 'material',
            'job3_layer_thickness', 'thickness_scale', 'new_layer_thickness',
            'job3_total_section_thickness', 'new_total_section_thickness'
        ]
        with open(csv_path, 'w') as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            for row in rows:
                out = dict(row)
                for key in ['job3_layer_thickness', 'thickness_scale', 'new_layer_thickness',
                            'job3_total_section_thickness', 'new_total_section_thickness']:
                    out[key] = '%.16e' % float(out[key])
                writer.writerow(out)
        lines = ['V60 JOB-3-BASED THICKNESS TABLE', 'Immutable Job-3 source: ' + job3_path]
        if not rows:
            lines.append('No shell section containing the configured AZ plastic materials was identified.')
        current = None
        for row in rows:
            section = row['section_elset']
            if section != current:
                current = section
                lines.append('')
                lines.append('SECTION: %s  group=%s  scale=%.12e' % (
                    section, row['group'], row['thickness_scale']))
                lines.append('  Job-3 total thickness=%.12e' % row['job3_total_section_thickness'])
                lines.append('  new total thickness=%.12e' % row['new_total_section_thickness'])
            lines.append('  layer %d material=%s: %.12e -> %.12e' % (
                row['layer_index'], row['material'], row['job3_layer_thickness'], row['new_layer_thickness']))
        for warning in warnings:
            lines.append('WARNING: ' + warning)
        write_text(txt_path, '\n'.join(lines) + '\n')


    def load_thickness_table(csv_path):
        mapping = {}
        with open(csv_path, 'r') as f:
            for row in csv.DictReader(f):
                key = (norm(row['section_elset']), int(row['layer_index']))
                mapping[key] = float(row['new_layer_thickness'])
        return mapping


    def apply_thickness_table(inp_text, mapping):
        lines = inp_text.replace('\r\n', '\n').replace('\r', '\n').split('\n')
        out = []
        changed = []
        i = 0
        while i < len(lines):
            line = lines[i]
            if not is_keyword(line):
                out.append(line)
                i += 1
                continue
            attrs = parse_attrs(line)
            keyword = attrs['__keyword__']
            j = i + 1
            while j < len(lines) and not is_keyword(lines[j]):
                j += 1
            data = lines[i + 1:j]
            if keyword != '*SHELL SECTION' or attrs.get('elset') is None:
                out.append(line)
                out.extend(data)
                i = j
                continue

            elset = attrs['elset']
            out.append(line)
            layer_index = 0
            section_changed = 0
            for row in data:
                st = row.strip()
                if not st or st.startswith('**'):
                    out.append(row)
                    continue
                parts = [x.strip() for x in row.split(',')]
                if 'composite' in attrs:
                    if len(parts) < 3:
                        out.append(row)
                        continue
                    try:
                        float_token(parts[0])
                    except Exception:
                        out.append(row)
                        continue
                    layer_index += 1
                else:
                    if layer_index >= 1:
                        out.append(row)
                        continue
                    try:
                        float_token(parts[0])
                    except Exception:
                        out.append(row)
                        continue
                    layer_index = 1
                key = (norm(elset), layer_index)
                if key in mapping:
                    parts[0] = '%.12e' % float(mapping[key])
                    out.append(', '.join(parts))
                    changed.append((elset, layer_index, mapping[key]))
                    section_changed += 1
                else:
                    out.append(row)
            i = j
        return '\n'.join(out).rstrip() + '\n', changed

    _result = _Namespace()
    for _name, _value in locals().items():
        if not _name.startswith('_result'):
            setattr(_result, _name, _value)
    return _result

THICKNESS = _build_thickness()

def _build_local_section():
    import json
    import os
    import re
    import sys
    import traceback

    LOCAL_COUNT = 15
    MARKER = '** V81 LOCAL AZ SECTION SPLIT: JOB3 MATERIAL LINEAGE PRESERVED BEFORE FIRST ANALYSIS'


    def read_text(path):
        with open(path, 'r') as f:
            return f.read()


    def write_text(path, text):
        with open(path, 'w') as f:
            f.write(text)


    def write_json(path, data):
        with open(path, 'w') as f:
            json.dump(data, f, indent=2, sort_keys=True)


    def norm(value):
        return str(value).strip().upper()


    def float_token(value):
        return float(str(value).strip().replace('D', 'E').replace('d', 'e'))


    def is_keyword(line):
        s = line.lstrip()
        return s.startswith('*') and not s.startswith('**')


    def parse_attrs(header):
        out = {}
        parts = [x.strip() for x in header.split(',')]
        out['__keyword__'] = parts[0].upper()
        for part in parts[1:]:
            if '=' in part:
                key, value = part.split('=', 1)
                out[key.strip().lower()] = value.strip()
            elif part:
                out[part.lower()] = True
        return out


    def keyword_blocks(lines):
        out = []
        i = 0
        while i < len(lines):
            if not is_keyword(lines[i]):
                i += 1
                continue
            j = i + 1
            while j < len(lines) and not is_keyword(lines[j]):
                j += 1
            out.append((i, j, lines[i], parse_attrs(lines[i]), lines[i + 1:j]))
            i = j
        return out


    def parse_ints(header, rows):
        attrs = parse_attrs(header)
        vals = []
        for row in rows:
            st = row.strip()
            if not st or st.startswith('**'):
                continue
            for token in row.replace(' ', '').split(','):
                if token:
                    try:
                        vals.append(int(token))
                    except Exception:
                        pass
        if 'generate' in attrs and len(vals) >= 2:
            increment = vals[2] if len(vals) > 2 else 1
            if increment == 0:
                raise RuntimeError('Zero increment in generated set: ' + header)
            stop = vals[1] + (1 if increment > 0 else -1)
            return list(range(vals[0], stop, increment))
        return vals


    def format_int_rows(values, width=16):
        vals = sorted(set(int(x) for x in values))
        rows = []
        for i in range(0, len(vals), width):
            rows.append(', '.join(str(x) for x in vals[i:i + width]))
        return rows


    def local_length_set(index):
        return 'AZ_L_sur_%02d' % int(index)


    def local_region(index):
        return 'AZ_%02d' % int(index)


    def local_part_set(index):
        return 'V81_AZ_SET_%02d' % int(index)


    def sanitize(value):
        value = re.sub(r'[^A-Za-z0-9_]+', '_', str(value)).strip('_')
        return value or 'MATERIAL'


    def clone_material_name(index, source_material):
        return 'V81_AZ%02d_%s' % (int(index), sanitize(source_material))


    def infer_target_instance_and_part(inp_text):
        lines = inp_text.replace('\r\n', '\n').replace('\r', '\n').split('\n')
        instance = None
        for wanted in [local_length_set(i) for i in range(1, LOCAL_COUNT + 1)]:
            pat = re.compile(r'(?i)^\s*\*Elset\b[^\n]*\belset\s*=\s*' + re.escape(wanted) + r'(?:\s*,|\s*$)[^\n]*\binstance\s*=\s*([^,\s]+)')
            for line in lines:
                m = pat.search(line)
                if m:
                    instance = m.group(1)
                    break
            if instance:
                break
        if not instance:
            raise RuntimeError('Could not infer target instance from AZ_L_sur_01..15')
        part = None
        in_assembly = False
        for line in lines:
            if not is_keyword(line):
                continue
            attrs = parse_attrs(line)
            kw = attrs['__keyword__']
            if kw == '*ASSEMBLY':
                in_assembly = True
            elif kw == '*END ASSEMBLY':
                in_assembly = False
            elif in_assembly and kw == '*INSTANCE' and norm(attrs.get('name', '')) == norm(instance):
                part = attrs.get('part')
                break
        if not part:
            raise RuntimeError('Could not resolve part for instance ' + str(instance))
        return instance, part


    def parse_assembly_local_sets(inp_text, target_instance=None):
        lines = inp_text.replace('\r\n', '\n').replace('\r', '\n').split('\n')
        out = {}
        in_assembly = False
        for i, j, header, attrs, rows in keyword_blocks(lines):
            kw = attrs['__keyword__']
            if kw == '*ASSEMBLY':
                in_assembly = True
                continue
            if kw == '*END ASSEMBLY':
                in_assembly = False
                continue
            if not in_assembly or kw != '*ELSET':
                continue
            name = attrs.get('elset')
            if not name:
                continue
            m = re.match(r'(?i)^AZ_L_sur_(\d+)$', name)
            if not m:
                continue
            index = int(m.group(1))
            if index < 1 or index > LOCAL_COUNT:
                continue
            instance = attrs.get('instance')
            if target_instance and instance and norm(instance) != norm(target_instance):
                continue
            out[index] = {
                'exact_name': name,
                'instance': instance,
                'labels': sorted(set(parse_ints(header, rows))),
            }
        missing = [i for i in range(1, LOCAL_COUNT + 1) if i not in out]
        if missing:
            raise RuntimeError('Missing Assembly local AZ sets: ' + repr(missing))
        for index in range(1, LOCAL_COUNT + 1):
            if not out[index]['labels']:
                raise RuntimeError('Assembly local AZ set is empty: ' + out[index]['exact_name'])
        return out


    def parse_target_part(inp_text, target_part):
        lines = inp_text.replace('\r\n', '\n').replace('\r', '\n').split('\n')
        blocks = keyword_blocks(lines)
        part_start = None
        part_end = None
        for i, j, header, attrs, rows in blocks:
            if attrs['__keyword__'] == '*PART' and norm(attrs.get('name', '')) == norm(target_part):
                part_start = i
            elif part_start is not None and attrs['__keyword__'] == '*END PART':
                part_end = i
                break
        if part_start is None or part_end is None:
            raise RuntimeError('Target part block was not found: ' + str(target_part))
        elsets = {}
        sections = {}
        for i, j, header, attrs, rows in blocks:
            if i <= part_start or i >= part_end:
                continue
            if attrs['__keyword__'] == '*ELSET' and attrs.get('elset'):
                name = attrs['elset']
                elsets[norm(name)] = {
                    'exact_name': name,
                    'labels': sorted(set(parse_ints(header, rows))),
                    'start': i,
                    'end': j,
                    'header': header,
                }
            elif attrs['__keyword__'] == '*SHELL SECTION' and attrs.get('elset'):
                name = attrs['elset']
                layers = []
                if 'composite' in attrs:
                    for row in rows:
                        st = row.strip()
                        if not st or st.startswith('**'):
                            continue
                        parts = [x.strip() for x in row.split(',')]
                        if len(parts) < 3:
                            continue
                        try:
                            thickness = float_token(parts[0])
                        except Exception:
                            continue
                        layers.append({
                            'thickness': thickness,
                            'nsp': parts[1],
                            'material': parts[2],
                            'angle': parts[3] if len(parts) > 3 else '0.',
                            'parts': parts,
                        })
                else:
                    material = attrs.get('material', 'UNKNOWN')
                    for row in rows:
                        st = row.strip()
                        if not st or st.startswith('**'):
                            continue
                        parts = [x.strip() for x in row.split(',')]
                        try:
                            thickness = float_token(parts[0])
                        except Exception:
                            continue
                        layers.append({
                            'thickness': thickness,
                            'nsp': parts[1] if len(parts) > 1 else '1',
                            'material': material,
                            'angle': '0.',
                            'parts': parts,
                        })
                        break
                sections[norm(name)] = {
                    'exact_elset': name,
                    'start': i,
                    'end': j,
                    'header': header,
                    'attrs': attrs,
                    'rows': list(rows),
                    'layers': layers,
                    'composite': 'composite' in attrs,
                }
        return {
            'lines': lines,
            'part_start': part_start,
            'part_end': part_end,
            'elsets': elsets,
            'sections': sections,
        }


    def parse_material_database(inp_text):
        lines = inp_text.replace('\r\n', '\n').replace('\r', '\n').split('\n')
        starts = []
        first_step = len(lines)
        for index, line in enumerate(lines):
            if not is_keyword(line):
                continue
            attrs = parse_attrs(line)
            if attrs['__keyword__'] == '*MATERIAL' and attrs.get('name'):
                starts.append((index, attrs['name']))
            elif attrs['__keyword__'] == '*STEP' and first_step == len(lines):
                first_step = index
        out = {}
        for pos, (start, name) in enumerate(starts):
            end = starts[pos + 1][0] if pos + 1 < len(starts) else first_step
            block = lines[start:end]
            has_plastic = any(is_keyword(x) and parse_attrs(x)['__keyword__'] == '*PLASTIC' for x in block)
            out[norm(name)] = {
                'exact_name': name,
                'start': start,
                'end': end,
                'lines': block,
                'has_plastic': has_plastic,
            }
        return out, first_step


    def build_job3_local_lineage(job3_text, config=None):
        instance, part = infer_target_instance_and_part(job3_text)
        local_sets = parse_assembly_local_sets(job3_text, instance)
        part_data = parse_target_part(job3_text, part)
        materials, first_step = parse_material_database(job3_text)
        expected = (config or {}).get('v80_expected_source_section_by_region', {})
        material_templates = (config or {}).get(
            'v86_material_template_section_by_region', {})
        material_template_regions = (config or {}).get(
            'v86_material_template_region_by_region', {})
        lineage = {}
        for index in range(1, LOCAL_COUNT + 1):
            labels = set(local_sets[index]['labels'])
            candidates = []
            for section_key, section in part_data['sections'].items():
                elset = part_data['elsets'].get(section_key)
                if not elset:
                    continue
                covered = labels.intersection(set(elset['labels']))
                if covered:
                    candidates.append((section, covered))
            full = [item for item in candidates if item[1] == labels]
            if len(full) != 1:
                raise RuntimeError('Local set %s must be fully contained by exactly one Job-3 shell section; candidates=%s' % (
                    local_sets[index]['exact_name'], repr([(x[0]['exact_elset'], len(x[1])) for x in candidates])))
            section = full[0][0]
            expected_name = None
            for key, value in expected.items():
                if norm(key) == norm(local_region(index)):
                    expected_name = value
                    break
            if expected_name and norm(expected_name) != norm(section['exact_elset']):
                raise RuntimeError('Configured Job-3 lineage mismatch for %s: expected=%s actual=%s' % (
                    local_region(index), expected_name, section['exact_elset']))
            template_name = None
            for key, value in material_templates.items():
                if norm(key) == norm(local_region(index)):
                    template_name = value
                    break
            template_region_name = None
            for key, value in material_template_regions.items():
                if norm(key) == norm(local_region(index)):
                    template_region_name = value
                    break
            template_section = section
            if template_region_name:
                match = re.match(r'(?i)^AZ_(\d+)$', str(template_region_name).strip())
                if not match:
                    raise RuntimeError(
                        'Invalid material template region for %s: %s' %
                        (local_region(index), template_region_name))
                template_index = int(match.group(1))
                if template_index < 1 or template_index > LOCAL_COUNT:
                    raise RuntimeError(
                        'Material template region index is out of range for %s: %s' %
                        (local_region(index), template_region_name))
                template_labels = set(local_sets[template_index]['labels'])
                template_candidates = []
                for section_key, candidate_section in part_data['sections'].items():
                    candidate_elset = part_data['elsets'].get(section_key)
                    if candidate_elset and template_labels.issubset(
                            set(candidate_elset['labels'])):
                        template_candidates.append(candidate_section)
                if len(template_candidates) != 1:
                    raise RuntimeError(
                        'Material template region %s for %s must belong to exactly one shell section; candidates=%s' %
                        (template_region_name, local_region(index),
                         repr([x['exact_elset'] for x in template_candidates])))
                template_section = template_candidates[0]
            elif template_name:
                template_section = part_data['sections'].get(norm(template_name))
                if template_section is None:
                    raise RuntimeError(
                        'Configured material template section is missing for %s: %s' %
                        (local_region(index), template_name))
            if not template_section['layers']:
                raise RuntimeError(
                    'Material template shell section has no parsed layers: ' +
                    template_section['exact_elset'])
            clones = {}
            plastic_sources = []
            for layer in template_section['layers']:
                source = layer['material']
                record = materials.get(norm(source))
                if record is None:
                    raise RuntimeError('Source material block missing in Job-3: ' + source)
                clones[source] = clone_material_name(index, source)
                if record['has_plastic']:
                    plastic_sources.append(source)
            lineage[local_region(index)] = {
                'index': index,
                'region': local_region(index),
                'length_set': local_sets[index]['exact_name'],
                'job3_element_labels': sorted(labels),
                'source_section_elset': section['exact_elset'],
                'material_template_section_elset': template_section['exact_elset'],
                'source_section_composite': bool(template_section['composite']),
                'source_section_header': template_section['header'],
                'source_layers': template_section['layers'],
                'local_part_elset': local_part_set(index),
                'material_clone_map': clones,
                'plastic_source_materials': sorted(set(plastic_sources)),
                'plastic_capable': bool(plastic_sources),
            }
        return {
            'target_instance': instance,
            'target_part': part,
            'regions': lineage,
        }


    def _header_without_generate(header):
        parts = [x.strip() for x in header.split(',')]
        kept = []
        for part in parts:
            if part.lower() == 'generate':
                continue
            kept.append(part)
        return ', '.join(kept)


    def _section_block_for_region(region_info, source_section):
        lines = []
        lines.append('** V86 local section %s; element owner=%s; material template=%s' % (
            region_info['region'], region_info['source_section_elset'],
            region_info.get('material_template_section_elset',
                            region_info['source_section_elset'])))
        attrs = parse_attrs(source_section['header'])
        header_parts = [x.strip() for x in source_section['header'].split(',')]
        out_parts = []
        for pos, part in enumerate(header_parts):
            if pos == 0:
                out_parts.append(part)
            elif '=' in part and part.split('=', 1)[0].strip().lower() == 'elset':
                out_parts.append('elset=' + region_info['local_part_elset'])
            elif '=' in part and part.split('=', 1)[0].strip().lower() == 'material':
                source_mat = part.split('=', 1)[1].strip()
                out_parts.append('material=' + region_info['material_clone_map'][source_mat])
            else:
                out_parts.append(part)
        lines.append(', '.join(out_parts))
        if source_section['composite']:
            for layer in source_section['layers']:
                parts = list(layer['parts'])
                parts[2] = region_info['material_clone_map'][layer['material']]
                lines.append(', '.join(parts))
        else:
            lines.extend(source_section['rows'])
        return lines


    def validate_split_input(inp_text, job3_text, config=None):
        assert_linear_ep_input(job3_text, config, [], 'immutable Job-3')
        role = 'SOURCE_EP'
        if (config or {}).get('diagnostic_peeq_enabled', False):
            role = ('DIAGNOSTIC_EP' if any(
                block[3]['__keyword__'] == '*PLASTIC'
                for block in keyword_blocks(inp_text.splitlines())) else 'MAIN_ELASTIC')
        assert_linear_ep_input(inp_text, config, label='local section/remesh input', role=role)
        lineage = build_job3_local_lineage(job3_text, config)
        postyield_linear = str((config or {}).get(
            'postyield_material_mode', '')).strip().upper() in (
                'LOCAL_LINEAR_ELASTIC_AFTER_PEEQ_ONSET',
                'GLOBAL_LINEAR_ELASTIC_AFTER_ALL_AZ_PEEQ_ONSET')
        instance, part = infer_target_instance_and_part(inp_text)
        if norm(instance) != norm(lineage['target_instance']) or norm(part) != norm(lineage['target_part']):
            raise RuntimeError('Current input instance/part differs from immutable Job-3 lineage')
        assembly_sets = parse_assembly_local_sets(inp_text, instance)
        part_data = parse_target_part(inp_text, part)
        materials, first_step = parse_material_database(inp_text)
        errors = []
        for region, info in sorted(lineage['regions'].items()):
            index = info['index']
            local_set = part_data['elsets'].get(norm(info['local_part_elset']))
            if not local_set:
                errors.append('missing local part elset ' + info['local_part_elset'])
                continue
            if set(local_set['labels']) != set(assembly_sets[index]['labels']):
                errors.append('local part/Assembly membership mismatch ' + region)
            section = part_data['sections'].get(norm(info['local_part_elset']))
            if not section:
                errors.append('missing local Shell Section ' + info['local_part_elset'])
            else:
                actual_mats = [x['material'] for x in section['layers']]
                expected_mats = [info['material_clone_map'][x['material']] for x in info['source_layers']]
                if [norm(x) for x in actual_mats] != [norm(x) for x in expected_mats]:
                    errors.append('local section material lineage mismatch %s actual=%s expected=%s' % (
                        region, repr(actual_mats), repr(expected_mats)))
            for source, clone in info['material_clone_map'].items():
                rec = materials.get(norm(clone))
                if not rec:
                    errors.append('missing cloned material ' + clone)
                else:
                    source_rec = parse_material_database(job3_text)[0].get(norm(source))
                    if source_rec and bool(rec['has_plastic']) != bool(source_rec['has_plastic']):
                        # In the post-yield local-linear mode the exact cloned
                        # material is intentionally changed from Elastic+Plastic
                        # to Elastic-only after that AZ's accepted PEEQ onset.
                        # A later remesh must preserve and validate this state.
                        allowed_soft_transition = (
                            postyield_linear and bool(source_rec['has_plastic']) and
                            not bool(rec['has_plastic']))
                        if not allowed_soft_transition:
                            errors.append('Plastic capability changed for %s -> %s' % (source, clone))
        if errors:
            raise RuntimeError('V81 local split validation failed: ' + '; '.join(errors))
        return lineage


    def split_local_sections(inp_text, job3_text, config=None):
        lineage = build_job3_local_lineage(job3_text, config)
        if MARKER in inp_text:
            validate_split_input(inp_text, job3_text, config)
            return inp_text, {
                'status': 'PASS',
                'mode': 'ALREADY_SPLIT_VALIDATED',
                'lineage': lineage,
            }

        instance, part = infer_target_instance_and_part(inp_text)
        if norm(instance) != norm(lineage['target_instance']) or norm(part) != norm(lineage['target_part']):
            raise RuntimeError('Current input instance/part differs from immutable Job-3')
        assembly_sets = parse_assembly_local_sets(inp_text, instance)
        part_data = parse_target_part(inp_text, part)
        material_db, first_step = parse_material_database(inp_text)

        # Source sections in the current input must retain the Job-3 exact elset names.
        source_sections = {}
        template_sections = {}
        remove_by_source = {}
        for region, info in lineage['regions'].items():
            source_key = norm(info['source_section_elset'])
            current_section = part_data['sections'].get(source_key)
            current_elset = part_data['elsets'].get(source_key)
            if current_section is None or current_elset is None:
                raise RuntimeError('Current input lost source section/elset before first V81 split: ' + info['source_section_elset'])
            source_sections[source_key] = current_section
            template_key = norm(info.get(
                'material_template_section_elset', info['source_section_elset']))
            template_section = part_data['sections'].get(template_key)
            if template_section is None:
                raise RuntimeError(
                    'Current input lost material template section before first V86 split: ' +
                    info.get('material_template_section_elset',
                             info['source_section_elset']))
            template_sections[region] = template_section
            remove_by_source.setdefault(source_key, set()).update(assembly_sets[info['index']]['labels'])
            if not set(assembly_sets[info['index']]['labels']).issubset(set(current_elset['labels'])):
                raise RuntimeError('%s is not contained in current source section %s' % (
                    info['length_set'], info['source_section_elset']))

        lines = part_data['lines']
        replacement = {}
        skip_starts = set()
        remaining_by_source = {}
        for source_key, removed in remove_by_source.items():
            elset = part_data['elsets'][source_key]
            remaining = sorted(set(elset['labels']) - set(removed))
            remaining_by_source[part_data['sections'][source_key]['exact_elset']] = remaining
            if remaining:
                block = [_header_without_generate(elset['header'])] + format_int_rows(remaining)
                replacement[elset['start']] = (elset['end'], block)
            else:
                replacement[elset['start']] = (elset['end'], [])
                section = part_data['sections'][source_key]
                replacement[section['start']] = (section['end'], [])

        local_blocks = [MARKER]
        for region in sorted(lineage['regions'].keys()):
            info = lineage['regions'][region]
            labels = assembly_sets[info['index']]['labels']
            local_blocks.append('*Elset, elset=' + info['local_part_elset'])
            local_blocks.extend(format_int_rows(labels))
        for region in sorted(lineage['regions'].keys()):
            info = lineage['regions'][region]
            local_blocks.extend(_section_block_for_region(
                info, template_sections[region]))

        # Rebuild target part while applying source-elset reductions and adding locals.
        out = []
        i = 0
        while i < len(lines):
            if i == part_data['part_end']:
                out.extend(local_blocks)
                out.append(lines[i])
                i += 1
                continue
            if i in replacement:
                end, block = replacement[i]
                out.extend(block)
                i = end
                continue
            out.append(lines[i])
            i += 1

        # Clone exact source material blocks before the first *Step.
        rebuilt = out
        temp_text = '\n'.join(rebuilt)
        current_materials, insert_at = parse_material_database(temp_text)
        clone_lines = ['** V81 cloned local materials; each region retains its Job-3 material model']
        seen_clones = set()
        for region in sorted(lineage['regions'].keys()):
            info = lineage['regions'][region]
            for source, clone in sorted(info['material_clone_map'].items()):
                if norm(clone) in seen_clones:
                    continue
                seen_clones.add(norm(clone))
                source_rec = current_materials.get(norm(source))
                if source_rec is None:
                    raise RuntimeError('Source material missing from current input: ' + source)
                block = list(source_rec['lines'])
                attrs = parse_attrs(block[0])
                parts = [x.strip() for x in block[0].split(',')]
                new_parts = []
                for pos, token in enumerate(parts):
                    if pos == 0:
                        new_parts.append(token)
                    elif '=' in token and token.split('=', 1)[0].strip().lower() == 'name':
                        new_parts.append('name=' + clone)
                    else:
                        new_parts.append(token)
                block[0] = ', '.join(new_parts)
                clone_lines.append('** %s source material=%s' % (region, source))
                clone_lines.extend(block)
        rebuilt = rebuilt[:insert_at] + clone_lines + rebuilt[insert_at:]
        result_text = '\n'.join(rebuilt).rstrip() + '\n'
        validated = validate_split_input(result_text, job3_text, config)
        audit = {
            'status': 'PASS',
            'mode': 'FIRST_SPLIT_CREATED',
            'target_instance': instance,
            'target_part': part,
            'source_section_remaining_elements': dict((k, len(v)) for k, v in remaining_by_source.items()),
            'lineage': validated,
        }
        return result_text, audit


    def main():
        if len(sys.argv) < 5:
            print('Usage: abaqus python v80_local_section_manager.py input.inp Job-3.inp output.inp audit.json [V58_CONFIG.json]')
            return 1
        inp, job3, outp, auditp = sys.argv[1:5]
        config = {}
        if len(sys.argv) > 5 and os.path.exists(sys.argv[5]):
            with open(sys.argv[5], 'r') as f:
                config = json.load(f)
        text, audit = split_local_sections(read_text(inp), read_text(job3), config)
        write_text(outp, text)
        write_json(auditp, audit)
        print('V81 local section/material split:', audit.get('mode'))
        print('Output:', os.path.abspath(outp))
        print('Audit :', os.path.abspath(auditp))
        return 0


    if __name__ == '__main__':
        try:
            sys.exit(main() or 0)
        except Exception:
            text = traceback.format_exc()
            print(text)
            try:
                write_text('V81_LOCAL_SECTION_MANAGER_ERROR.txt', text)
            except Exception:
                pass
            sys.exit(1)

    _result = _Namespace()
    for _name, _value in locals().items():
        if not _name.startswith('_result'):
            setattr(_result, _name, _value)
    return _result

LOCAL_SECTION = _build_local_section()

def _build_local_failed():
    import csv
    import json
    import math

    norm = PEEQ_POLICY.norm
    float_token = PEEQ_POLICY.float_token
    compute_peeq_decision = PEEQ_POLICY.compute_peeq_decision
    build_job3_based_tables = PEEQ_POLICY.build_job3_based_tables
    build_job3_local_lineage = LOCAL_SECTION.build_job3_local_lineage
    parse_assembly_local_sets = LOCAL_SECTION.parse_assembly_local_sets
    infer_target_instance_and_part = LOCAL_SECTION.infer_target_instance_and_part


    def regional_restart_config(config, region):
        local_config = dict(config)
        restart_by_region = dict(config.get(
            'restart_yield_elastic_strain_by_region', {}) or {})
        restart_value = restart_by_region.get(region)
        if restart_value is None:
            restart_value = restart_by_region.get(region.upper())
        if restart_value is not None:
            restart_value = float(restart_value)
            if restart_value <= 0.0:
                raise RuntimeError(
                    'restart_yield_elastic_strain_by_region must be positive for ' +
                    region)
            local_config['restart_yield_elastic_strain'] = restart_value
        return local_config


    def read_length_rows(path):
        rows = []
        with open(path, 'r') as f:
            for row in csv.DictReader(f):
                rows.append(row)
        return rows


    def local_length_row(rows, set_name):
        matches = [r for r in rows if norm(r.get('set_name', '')) == norm(set_name)]
        if len(matches) != 1:
            raise RuntimeError('Expected exactly one local length row for %s; count=%d' % (set_name, len(matches)))
        return matches[0]


    def read_all_peeq_rows(path):
        rows = []
        with open(path, 'r') as f:
            for row in csv.DictReader(f):
                try:
                    element = int(float(row['element']))
                    value = max(0.0, float_token(row['PEEQ']))
                except Exception:
                    continue
                rows.append({
                    'element': element,
                    'section_point': row.get('section_point', ''),
                    'material': row.get('material', 'UNKNOWN'),
                    'PEEQ': value,
                })
        return rows


    def _nonplastic_decision(region, labels, source_job, tolerance, threshold, previous_history):
        total = len(labels)
        entry = {
            'source_job': source_job,
            'region': region,
            'total_az_elements': total,
            'yielded_az_elements': 0,
            'yielded_element_fraction': 0.0,
            'peeq_tolerance': float(tolerance),
            'fraction_threshold': float(threshold),
            'element_representative_rule': 'PEEQ not applicable: immutable Job-3 source materials have no *Plastic table',
            'global_representative_rule': 'none',
            'current_median_element_max_peeq': 0.0,
            'previous_plastic_started': False,
            'current_fraction_trigger': False,
            'plastic_started_after': False,
            'previous_cumulative_peeq': 0.0,
            'incremental_peeq_used': 0.0,
            'cumulative_peeq_after': 0.0,
            'plastic_capable': False,
            'status': 'JOB3_NO_PLASTIC_PEEQ_NOT_APPLICABLE',
        }
        history = [x for x in list(previous_history or []) if norm(x.get('source_job', '')) != norm(source_job)]
        history.append(entry)
        return entry, history


    def build_local_policy(job3_text, failed_input_text, peeq_csv, length_csv,
                           material_db, previous_handoff, source_job, config):
        lineage = build_job3_local_lineage(job3_text, config)
        instance, part = infer_target_instance_and_part(failed_input_text)
        local_sets = parse_assembly_local_sets(failed_input_text, instance)
        peeq_rows = read_all_peeq_rows(peeq_csv)
        length_rows = read_length_rows(length_csv)
        tolerance = float(config.get('peeq_tolerance', 1.0e-6))
        threshold = float(config.get('yielded_az_element_fraction_threshold', 0.5))
        previous_histories = previous_handoff.get('v80_local_plastic_history_by_region', {}) or {}

        decisions = {}
        histories = {}
        element_rows = []
        combined_tables = {}
        combined_meta = {}
        thickness_rows = []

        for region in sorted(lineage['regions'].keys()):
            info = lineage['regions'][region]
            index = int(info['index'])
            labels = sorted(set(int(x) for x in local_sets[index]['labels']))
            by_element = dict((lab, 0.0) for lab in labels)
            point_count = dict((lab, 0) for lab in labels)
            for row in peeq_rows:
                lab = int(row['element'])
                if lab not in by_element:
                    continue
                by_element[lab] = max(by_element[lab], float(row['PEEQ']))
                point_count[lab] += 1
            prior_history = previous_histories.get(region, [])
            regional_source_job = str(source_job) + ':' + region
            if info['plastic_capable']:
                fake_previous = {'v60_plastic_history': prior_history}
                decision, history = compute_peeq_decision(
                    by_element, fake_previous, regional_source_job, tolerance, threshold)
                if config.get('diagnostic_element_history_enabled', False):
                    # CSV rows already contain pointwise baseline + this segment.
                    # Regional medians are summaries, never a second accumulation.
                    representative = PEEQ_POLICY.median(by_element.values())
                    decision['current_median_element_max_peeq'] = representative
                    decision['cumulative_peeq_after'] = representative
                    decision['incremental_peeq_used'] = max(0.0, representative -
                        float(decision['previous_cumulative_peeq']))
                    decision['global_representative_rule'] = 'diagnostic summary only; no regional PEEQ accumulation'
                    decision['element_history_rule'] = 'same-section-point baseline plus current reference-segment PEEQ'
                decision['region'] = region
                decision['plastic_capable'] = True
                decision['status'] = 'LOCAL_PEEQ_ACTIVE'
            else:
                decision, history = _nonplastic_decision(
                    region, labels, regional_source_job, tolerance, threshold, prior_history)
            decisions[region] = decision
            histories[region] = history

            for lab in labels:
                value = float(by_element[lab])
                element_rows.append({
                    'region': region,
                    'length_set': info['length_set'],
                    'element': lab,
                    'material_point_count': point_count.get(lab, 0),
                    'element_max_PEEQ': value,
                    'yielded_above_tolerance': bool(value > tolerance),
                    'plastic_capable': bool(info['plastic_capable']),
                })

            lrow = local_length_row(length_rows, info['length_set'])
            local_strain = max(0.0, float(lrow['engineering_strain']))
            if info['plastic_capable']:
                source_materials = list(info['plastic_source_materials'])
                local_config = regional_restart_config(config, region)
                tables, metadata = build_job3_based_tables(
                    material_db, source_materials, decision, local_strain,
                    local_config)
                for source_material in tables:
                    clone = info['material_clone_map'][source_material]
                    if clone in combined_tables:
                        raise RuntimeError('Duplicate local material table name: ' + clone)
                    combined_tables[clone] = tables[source_material]
                    meta = dict(metadata[source_material])
                    meta['region'] = region
                    meta['source_material'] = source_material
                    meta['material'] = clone
                    meta['local_engineering_strain'] = local_strain
                    combined_meta[clone] = meta

            scale = float(lrow['biaxial_thickness_scale'])
            base_total = sum(float(x['thickness']) for x in info['source_layers'])
            for layer_index, layer in enumerate(info['source_layers'], 1):
                clone = info['material_clone_map'][layer['material']]
                thickness_rows.append({
                    'group': region,
                    'length_set': info['length_set'],
                    'source_section_elset': info['source_section_elset'],
                    'section_elset': info['local_part_elset'],
                    'composite': str(bool(info['source_section_composite'])),
                    'layer_index': layer_index,
                    'source_material': layer['material'],
                    'material': clone,
                    'job3_layer_thickness': float(layer['thickness']),
                    'thickness_scale': scale,
                    'new_layer_thickness': float(layer['thickness']) * scale,
                    'job3_total_section_thickness': base_total,
                    'new_total_section_thickness': base_total * scale,
                })

        total = sum(int(x['total_az_elements']) for x in decisions.values())
        yielded = sum(int(x['yielded_az_elements']) for x in decisions.values())
        active = [x for x in decisions.values() if x.get('plastic_capable')]
        summary = {
            'format': 'V80_LOCAL_PEEQ_DECISION_1',
            'scope': 'independent AZ_L_sur_01..15 local regions',
            'regions': decisions,
            'total_az_elements': total,
            'yielded_az_elements': yielded,
            'yielded_element_fraction': (float(yielded) / float(total)) if total else 0.0,
            'plastic_started_after': any(bool(x.get('plastic_started_after')) for x in active),
            'cumulative_peeq_after': max([float(x.get('cumulative_peeq_after', 0.0)) for x in active] or [0.0]),
            'control_note': 'Top-level values are logging summaries only; all plastic decisions and cumulative PEEQ are region-local.',
        }
        return {
            'lineage': lineage,
            'decisions': decisions,
            'histories': histories,
            'element_rows': element_rows,
            'tables': combined_tables,
            'metadata': combined_meta,
            'thickness_rows': thickness_rows,
            'summary': summary,
        }


    def write_element_csv(path, rows):
        fields = ['region', 'length_set', 'element', 'material_point_count', 'element_max_PEEQ',
                  'yielded_above_tolerance', 'plastic_capable']
        with open(path, 'w') as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            for row in rows:
                out = dict(row)
                out['element_max_PEEQ'] = '%.16e' % float(out['element_max_PEEQ'])
                writer.writerow(out)


    def write_plastic_tables(csv_path, txt_path, tables, metadata, decisions, job3_path):
        fields = [
            'group', 'material_name_preserved', 'source_material', 'mode', 'effective_modulus_E',
            'hardening_source_mode', 'plastic_tangent_modulus_ratio', 'postyield_tangent_modulus_MPa',
            'job3_first_yield', 'job3_yield_onset_strain', 'job3_AZ_engineering_strain',
            'yielded_element_fraction', 'fraction_threshold', 'current_median_element_max_PEEQ',
            'cumulative_PEEQ_used', 'remaining_elastic_strain_used', 'restart_yield_strain_target',
            'new_first_yield', 'new_yield_stress', 'new_plastic_strain',
            'job3_original_PEEQ_position', 'row_type'
        ]
        with open(csv_path, 'w') as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            for material in sorted(tables.keys()):
                meta = metadata[material]
                decision = decisions[meta['region']]
                for stress, new_peeq, original_peeq, row_type in tables[material]:
                    writer.writerow({
                        'group': meta['region'],
                        'material_name_preserved': material,
                        'source_material': meta['source_material'],
                        'mode': meta['mode'],
                        'effective_modulus_E': '%.16e' % meta['E_MPa'],
                        'hardening_source_mode': meta.get('hardening_source_mode'),
                        'plastic_tangent_modulus_ratio': '' if meta.get('plastic_tangent_modulus_ratio') is None else '%.16e' % meta['plastic_tangent_modulus_ratio'],
                        'postyield_tangent_modulus_MPa': '' if meta.get('postyield_tangent_modulus_MPa') is None else '%.16e' % meta['postyield_tangent_modulus_MPa'],
                        'job3_first_yield': '%.16e' % meta['job3_first_yield_MPa'],
                        'job3_yield_onset_strain': '%.16e' % meta['job3_yield_onset_strain'],
                        'job3_AZ_engineering_strain': '%.16e' % meta['local_engineering_strain'],
                        'yielded_element_fraction': '%.16e' % decision['yielded_element_fraction'],
                        'fraction_threshold': '%.16e' % decision['fraction_threshold'],
                        'current_median_element_max_PEEQ': '%.16e' % decision['current_median_element_max_peeq'],
                        'cumulative_PEEQ_used': '%.16e' % meta['cumulative_peeq_used'],
                        'remaining_elastic_strain_used': '%.16e' % meta['remaining_elastic_strain_used'],
                        'restart_yield_strain_target': '%.16e' % meta['restart_yield_elastic_strain'],
                        'new_first_yield': '%.16e' % meta['new_first_yield_MPa'],
                        'new_yield_stress': '%.16e' % stress,
                        'new_plastic_strain': '%.16e' % new_peeq,
                        'job3_original_PEEQ_position': '%.16e' % original_peeq,
                        'row_type': row_type,
                    })
        lines = ['LOCAL MATERIAL TRANSFER AUDIT (PEEQ-TRIGGERED SOFTENING)', 'Immutable Job-3 source: ' + job3_path]
        for region in sorted(decisions.keys()):
            d = decisions[region]
            lines.append('%s: status=%s plastic_capable=%s yielded=%d/%d fraction=%.8e started=%s cumulative=%.8e' % (
                region, d.get('status'), d.get('plastic_capable'), d['yielded_az_elements'],
                d['total_az_elements'], d['yielded_element_fraction'], d['plastic_started_after'],
                d['cumulative_peeq_after']))
        lines.append('')
        for material in sorted(tables.keys()):
            meta = metadata[material]
            lines.append('MATERIAL: %s  region=%s source=%s mode=%s' % (
                material, meta['region'], meta['source_material'], meta['mode']))
            for stress, new_peeq, original_peeq, row_type in tables[material]:
                lines.append('  %.12e, %.12e  ** %s Job3_PEEQ=%.12e' % (
                    stress, new_peeq, row_type, original_peeq))
            lines.append('')
        with open(txt_path, 'w') as f:
            f.write('\n'.join(lines) + '\n')


    def write_thickness(csv_path, txt_path, rows, job3_path):
        fields = [
            'group', 'length_set', 'source_section_elset', 'section_elset', 'composite',
            'layer_index', 'source_material', 'material', 'job3_layer_thickness',
            'thickness_scale', 'new_layer_thickness', 'job3_total_section_thickness',
            'new_total_section_thickness'
        ]
        with open(csv_path, 'w') as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            for row in rows:
                out = dict(row)
                for key in ['job3_layer_thickness', 'thickness_scale', 'new_layer_thickness',
                            'job3_total_section_thickness', 'new_total_section_thickness']:
                    out[key] = '%.16e' % float(out[key])
                writer.writerow(out)
        lines = ['V81 LOCAL JOB-3-BASED THICKNESS', 'Immutable Job-3 source: ' + job3_path]
        for row in rows:
            if int(row['layer_index']) == 1:
                lines.append('')
                lines.append('%s: %s -> %s, set=%s, scale=%.12e' % (
                    row['group'], row['source_section_elset'], row['section_elset'],
                    row['length_set'], row['thickness_scale']))
            lines.append('  layer %d %s -> %s: %.12e -> %.12e' % (
                row['layer_index'], row['source_material'], row['material'],
                row['job3_layer_thickness'], row['new_layer_thickness']))
        with open(txt_path, 'w') as f:
            f.write('\n'.join(lines) + '\n')

    _result = _Namespace()
    for _name, _value in locals().items():
        if not _name.startswith('_result'):
            setattr(_result, _name, _value)
    return _result

LOCAL_FAILED = _build_local_failed()

def _build_embedded_base():

    configured_feedback_factor = GROUP_POLICY.pressure_feedback_factor

    GROUPS = ['AZ_%02d' % i for i in range(1, 16)] + ['PEDI_01', 'PEDI_02', 'TOP']


    def ci_get(mapping, name):
        target = str(name).upper()
        for key, value in mapping.items():
            if str(key).upper() == target:
                return value
        # Backward-compatible read only: a legacy common AZ lambda can initialize
        # every local AZ controller, but V79 never writes or recombines a common AZ lambda.
        if target.startswith('AZ_'):
            for key, value in mapping.items():
                if str(key).upper() == 'AZ':
                    return value
        raise KeyError(name)


    def median(values):
        vals = sorted(float(v) for v in values)
        if not vals:
            return 0.0
        n = len(vals)
        mid = n // 2
        if n % 2:
            return vals[mid]
        return 0.5 * (vals[mid - 1] + vals[mid])


    def positive_pref(value):
        value = abs(float(value))
        if value <= 0.0:
            raise RuntimeError('P_ref magnitude must be positive')
        return value


    def nonnegative_pref(value):
        """Return a configured pressure magnitude, allowing intentional load-free controls."""
        return max(0.0, abs(float(value)))


    def feedback_factor(pair, lengths, original_l0, gamma):
        set_name = pair['length_set']
        L0 = float(ci_get(original_l0, set_name))
        L = float(ci_get(lengths, set_name))
        return configured_feedback_factor(pair.get('family', pair.get('group', '')), L0, L)


    def clamp_group_lambdas(group_lambdas, target_lambda):
        out = {}
        for group in GROUPS:
            value = float(ci_get(group_lambdas, group))
            out[group] = min(float(target_lambda), max(0.0, value))
        return out


    def history_totals_from_embedded_base_and_applied(pairs, base_by_surface,
                                                        applied_by_surface):
        """Bookkeeping total represented by remesh history plus new delta.

        Pbase is NOT an Abaqus load in the rebased model. It is the pressure-history
        value associated with the stress-free remeshed geometry. Papplied is the only
        pressure written to *Dsload. The sum is used only for progress/lambda history.
        """
        out = {}
        for pair in pairs:
            surface = pair['surface']
            base = max(0.0, float(ci_get(base_by_surface, surface)))
            applied = max(0.0, float(ci_get(applied_by_surface, surface)))
            out[surface] = base + applied
        return out


    def equivalent_lambdas_from_history_pressure(pairs, history_total_by_surface,
                                                   lengths, original_l0, gamma):
        """Return one independent lambda per control key represented by pressure history."""
        by_group = dict((group, []) for group in GROUPS)
        by_surface = {}
        for pair in pairs:
            surface = pair['surface']
            group = pair['group']
            pressure = max(0.0, float(ci_get(history_total_by_surface, surface)))
            pref = nonnegative_pref(pair['p_ref'])
            if pref <= 0.0:
                # A deliberately load-free PEDI/TOP control has no physical
                # pressure-equivalent lambda. Keep the diagnostic at zero; the
                # authoritative command lambda is inherited separately.
                lam = 0.0
            else:
                denom = pref * feedback_factor(
                    pair, lengths, original_l0, gamma)
                lam = pressure / max(denom, 1.0e-30)
            by_surface[surface] = lam
            by_group.setdefault(group, []).append(lam)
        raw = {}
        for group in GROUPS:
            values = by_group.get(group, [])
            if not values:
                raise RuntimeError('No controlled pressure surface for control key ' + group)
            raw[group] = median(values)
        return raw, by_surface


    def embedded_base_progress_state(pairs, base_by_surface, remesh_lengths,
                                      original_l0, gamma, inherited_lambdas,
                                      target_lambda):
        """Evaluate Pbase exactly once on the stress-free remesh geometry.

        The returned raw embedded lambda is diagnostic only.  Command progress is
        the explicitly inherited accepted lambda and is never promoted from Pbase,
        pressure, length, or another equivalent-lambda reconstruction.
        """
        raw_group, raw_surface = equivalent_lambdas_from_history_pressure(
            pairs, base_by_surface, remesh_lengths, original_l0, gamma)
        inherited = clamp_group_lambdas(inherited_lambdas, target_lambda)
        control = {}
        complete = {}
        for group in GROUPS:
            control[group] = inherited[group]
            complete[group] = (
                inherited[group] >= float(target_lambda) - 1.0e-12)
        return raw_group, raw_surface, inherited, control, complete


    def merge_inherited_and_equivalent_lambdas(inherited_lambdas,
                                                equivalent_lambdas,
                                                target_lambda):
        inherited = clamp_group_lambdas(inherited_lambdas, target_lambda)
        merged = {}
        for group in GROUPS:
            equivalent = max(0.0, float(ci_get(equivalent_lambdas, group)))
            merged[group] = min(float(target_lambda), max(inherited[group], equivalent))
        return merged


    def next_lambda_grid_value(value, lambda_increment, target_lambda,
                               tolerance=1.0e-10):
        """Return the next configured lambda grid point strictly above value.

        Examples for increment=0.1: 0.53->0.6, 0.60->0.7, 0.64->0.7,
        and 0.96->1.0. Values already at target remain at target.
        """
        target = max(0.0, float(target_lambda))
        current = min(target, max(0.0, float(value)))
        step = max(0.0, float(lambda_increment))
        tol = max(0.0, float(tolerance))
        if current >= target - tol:
            return target
        if step <= 0.0:
            return current
        # All lambdas are nonnegative, so int() is a floor operation here.
        # Adding the tiny tolerance treats values such as 0.599999999999 as 0.6.
        grid_index = int((current + tol) / step) + 1
        return min(target, grid_index * step)


    def advance_group_lambdas(group_lambdas, lambda_increment, target_lambda):
        current = clamp_group_lambdas(group_lambdas, target_lambda)
        out = {}
        for group in GROUPS:
            out[group] = next_lambda_grid_value(
                current[group], lambda_increment, target_lambda)
        return out


    def advance_lambdas_by_stability(group_lambdas, stable_by_group,
                                      lambda_increment, target_lambda):
        """Advance each control key only when that same key is stable."""
        current = clamp_group_lambdas(group_lambdas, target_lambda)
        out = {}
        for group in GROUPS:
            stable = bool(ci_get(stable_by_group, group))
            if stable:
                out[group] = next_lambda_grid_value(
                    current[group], lambda_increment, target_lambda)
            else:
                out[group] = current[group]
        return out


    def initial_sequential_job_lambdas(inherited_control_lambdas, stage_index,
                                       lambda_increment, target_lambda):
        """Return the lambda represented by the first job in a remesh stage.

        Stage 0 is the first continuation after the original 31b run, so it advances
        to the next configured lambda grid point strictly above the inherited value.
        Later remesh stages resume the lambda of the failed parent job and must not
        skip another grid point.
        """
        current = clamp_group_lambdas(inherited_control_lambdas, target_lambda)
        if int(stage_index) <= 0:
            return advance_group_lambdas(current, lambda_increment, target_lambda)
        return current


    def absolute_target_pressures(pairs, group_lambdas, lengths, original_l0, gamma):
        out = {}
        for pair in pairs:
            group = pair['group']
            lam = max(0.0, float(ci_get(group_lambdas, group)))
            pref = nonnegative_pref(pair['p_ref'])
            pressure = pref * lam * feedback_factor(
                pair, lengths, original_l0, gamma)
            out[pair['surface']] = max(0.0, pressure)
        return out


    def applied_pressures_from_target_history(pairs, target_history_by_surface,
                                               embedded_base_by_surface):
        """Return nonnegative Abaqus delta above the embedded Pbase history.

        Pbase is remembered, not re-applied. Therefore only Papplied is written to
        *Dsload. If the target history is below the embedded base, Papplied is zero;
        the remeshed geometry already represents target-or-greater progress.
        """
        applied = {}
        history_total = {}
        clipped = {}
        for pair in pairs:
            surface = pair['surface']
            target = max(0.0, float(ci_get(target_history_by_surface, surface)))
            base = max(0.0, float(ci_get(embedded_base_by_surface, surface)))
            raw = target - base
            value = max(0.0, raw)
            applied[surface] = value
            history_total[surface] = base + value
            clipped[surface] = raw < 0.0
        return applied, history_total, clipped



    def monotonic_stage_applied_pressures(pairs, current_applied_by_surface,
                                          required_applied_by_surface):
        """Keep Abaqus applied pressure nondecreasing inside one remesh stage.

        Each feedback job in a stage is rebuilt from the same stress-free remeshed
        input rather than from an Abaqus restart state. For path-dependent plastic
        response, lowering the endpoint would discard the previously reached load
        path. Therefore a solved stage may hold or increase Papplied, but never
        decrease it. A new remesh stage may start from a smaller Papplied because
        the accepted pressure has been promoted into Pbase memory.
        """
        out = {}
        positive_deficit = {}
        for pair in pairs:
            surface = pair['surface']
            current = max(0.0, float(ci_get(current_applied_by_surface, surface)))
            required = max(0.0, float(ci_get(required_applied_by_surface, surface)))
            out[surface] = max(current, required)
            positive_deficit[surface] = max(0.0, required - current)
        return out, positive_deficit

    def bounded_initial_incremental_seed(pairs, embedded_base_by_surface,
                                         remesh_lengths, original_l0, gamma,
                                         target_group_lambdas, seed_pressure):
        """Cap the first job at +seed while targeting explicit group lambdas."""
        seed = max(0.0, float(seed_pressure))
        if seed <= 0.0:
            raise RuntimeError('initial_absolute_pressure_MPa must be positive')
        if hasattr(target_group_lambdas, 'items'):
            target_lambdas = clamp_group_lambdas(target_group_lambdas, 1.0e30)
        else:
            target_lambdas = dict((group, float(target_group_lambdas)) for group in GROUPS)
        target_history = absolute_target_pressures(
            pairs, target_lambdas, remesh_lengths, original_l0, gamma)
        out = {}
        for pair in pairs:
            surface = pair['surface']
            base = max(0.0, float(ci_get(embedded_base_by_surface, surface)))
            remaining = max(0.0, target_history[surface] - base)
            out[surface] = min(seed, remaining)
        history_total = history_totals_from_embedded_base_and_applied(
            pairs, embedded_base_by_surface, out)
        return out, history_total, target_history

    _result = _Namespace()
    for _name, _value in locals().items():
        if not _name.startswith('_result'):
            setattr(_result, _name, _value)
    return _result

EMBEDDED_BASE = _build_embedded_base()

def diagnostic_main_snapshot(main_text, main_odb, step_name, main_frame, config):
    """Detach physical-main data before another frame/ODB changes native caches."""
    frame_time = float(main_frame.frameValue)
    frame_increment = int(getattr(main_frame, 'incrementNumber', -1))
    frame_description = str(getattr(main_frame, 'description', ''))
    step_keys = list(main_odb.steps.keys())
    snapshot_step = main_odb.steps[step_name]
    step_period = float(snapshot_step.timePeriod)
    instance_name, unused_part = LOCAL_SECTION.infer_target_instance_and_part(main_text)
    assembly = main_odb.rootAssembly
    target = next(instance for name, instance in assembly.instances.items()
                  if str(name).upper() == str(instance_name).upper())
    mesh = dict((int(element.label), (str(element.type), tuple(element.connectivity)))
                for element in target.elements)
    nodes = dict((int(node.label), tuple(float(x) for x in node.coordinates)) for node in target.nodes)
    sets = dict(('AZ_%02d' % number, PROBE.assembly_set_labels(assembly,
                'AZ_L_sur_%02d' % number, instance_name)) for number in range(1, 16))
    length_sets = dict(('AZ_L_SUR_%02d' % number, sets['AZ_%02d' % number]) for number in range(1, 16))
    for name in ('AZ_L_SUR_TOTAL', 'PEDI_L_SUR_01', 'PEDI_L_SUR_02', 'TOP_L_SUR'):
        length_sets[name] = PROBE.assembly_set_labels(assembly, name, instance_name)
    geometry = (dict((label, value[1]) for label, value in mesh.items()),
                REMESH.get_deformed_coordinates(main_odb, main_frame, instance_name))
    lengths = {}
    for name, labels in length_sets.items():
        edges = set(tuple(sorted(geometry[0][label])) for label in labels)
        total = sum(_element_history_length(geometry[1], edge) for edge in edges)
        adjacency = {}
        for a, b in edges:
            adjacency.setdefault(a, set()).add(b)
            adjacency.setdefault(b, set()).add(a)
        remaining, components = set(adjacency), 0
        while remaining:
            pending = [remaining.pop()]
            components += 1
            while pending:
                neighbors = adjacency[pending.pop()].intersection(remaining)
                remaining.difference_update(neighbors)
                pending.extend(neighbors)
        lengths[name] = (total, 'assembly_elset_total_wire_length_components_%d' % components)
    return {'step_keys': step_keys, 'step_period': step_period,
            'frame_time': frame_time, 'frame_increment': frame_increment,
            'frame_description': frame_description,
            'main_mesh': mesh, 'main_nodes': nodes, 'main_sets': sets,
            'main_geometry': geometry, 'length_by_set': lengths}


def diagnostic_peeq_source(main_odb_path, main_input_path, main_odb, step_name,
                           main_frame, config, applied_groups=None, main_snapshot=None):
    """Read only a paired diagnostic PEEQ field, never diagnostic deformation."""
    import hashlib
    import json
    import math
    import os
    import sys
    from odbAccess import openOdb

    def canonical(path):
        return os.path.normcase(os.path.realpath(os.path.abspath(path)))

    def sha256(path):
        digest = hashlib.sha256()
        with open(path, 'rb') as stream:
            while True:
                block = stream.read(1024 * 1024)
                if not block:
                    break
                digest.update(block)
        return digest.hexdigest()

    def finite(value, label):
        value = float(value)
        if math.isnan(value) or math.isinf(value) or value < 0.0:
            raise RuntimeError('Invalid diagnostic ' + label)
        return value

    def instance(assembly, name):
        keys = [key for key in assembly.instances.keys()
                if str(key).upper() == str(name).upper()]
        if len(keys) != 1:
            raise RuntimeError('Diagnostic target instance is missing or ambiguous: ' + name)
        return assembly.instances[keys[0]]

    if not (config or {}).get('diagnostic_peeq_enabled', False):
        raise RuntimeError('Diagnostic PEEQ reader used without its explicit policy')
    main_odb_path = os.path.abspath(main_odb_path)
    main_input_path = os.path.abspath(main_input_path)
    job = os.path.splitext(os.path.basename(main_odb_path))[0]
    manifest_path = os.path.join(os.path.dirname(main_odb_path), 'DIAGNOSTIC_' + job + '.json')
    with open(manifest_path, 'r') as stream:
        manifest = json.load(stream)
    if manifest.get('main_job') != job:
        raise RuntimeError('Diagnostic pair main job mismatch: ' + job)
    if manifest.get('status') in ('UNAVAILABLE', 'NO_MAIN_ODB'):
        raise DiagnosticFrameUnavailable('No usable diagnostic pair for main job: ' + job)
    if manifest.get('status') not in ('COMPLETE', 'PARTIAL'):
        raise RuntimeError('Diagnostic pair has no verified terminal result: ' + job)
    for key, actual in (('main_input', main_input_path), ('main_odb', main_odb_path)):
        if canonical(manifest.get(key, '')) != canonical(actual):
            raise RuntimeError('Diagnostic pair main path mismatch: ' + key)
    for key in ('main_input', 'main_odb', 'main_sta', 'diagnostic_input', 'diagnostic_odb', 'diagnostic_sta'):
        path = manifest.get(key)
        if (not path or not os.path.isfile(path) or os.path.getsize(path) <= 0 or
                sha256(path) != manifest.get(key + '_sha256')):
            raise RuntimeError('Diagnostic pair hash/file mismatch: ' + key)
    pretrial_path = manifest.get('pretrial_state')
    if (not pretrial_path or not os.path.isfile(pretrial_path) or
            sha256(pretrial_path) != manifest.get('pretrial_state_sha256')):
        raise RuntimeError('Diagnostic pair pretrial history hash mismatch')
    with open(pretrial_path, 'r') as stream:
        pretrial_state = json.load(stream)
    pretrial_controller = pretrial_state.get('v82_controller_state', {})
    manifest_applied = set(manifest.get('applied_groups', []))
    if (local_postyield_pending_groups(pretrial_controller, config) or
            manifest_applied != set(pretrial_controller.get('local_postyield_applied_groups', [])) or
            (applied_groups is not None and manifest_applied != set(applied_groups))):
        raise RuntimeError('Diagnostic pair applied-state mismatch')
    diagnostic_input = os.path.abspath(manifest['diagnostic_input'])
    diagnostic_odb_path = os.path.abspath(manifest['diagnostic_odb'])
    diagnostic_folder = canonical(manifest.get('diagnostic_folder', ''))
    diagnostic_job = str(manifest.get('diagnostic_job', ''))
    if (not diagnostic_job or canonical(os.path.dirname(diagnostic_odb_path)) != diagnostic_folder or
            canonical(diagnostic_odb_path) != canonical(os.path.join(diagnostic_folder, diagnostic_job + '.odb')) or
            canonical(diagnostic_input) != canonical(os.path.join(diagnostic_folder, diagnostic_job + '.inp'))):
        raise RuntimeError('Diagnostic pair job/folder mismatch')
    evidence = {}
    for role in ('main', 'diagnostic'):
        if canonical(manifest[role + '_sta']) != canonical(os.path.splitext(manifest[role + '_odb'])[0] + '.sta'):
            raise RuntimeError('Diagnostic pair status path mismatch: ' + role)
        evidence[role] = diagnostic_sta_evidence(manifest[role + '_sta'])
        if evidence[role] != manifest.get(role + '_status_evidence'):
            raise RuntimeError('Diagnostic pair status evidence changed: ' + role)
    if manifest['status'] == 'COMPLETE' and not all(row['completed'] for row in evidence.values()):
        raise RuntimeError('Completed diagnostic pair has failed status evidence')
    # Match preparation's exact bytes. Text-mode newline translation would
    # disagree with the original CRLF section bytes in reversible markers.
    with open(main_input_path, 'rb') as stream:
        main_text = stream.read()
    with open(diagnostic_input, 'rb') as stream:
        diagnostic_text = stream.read()
    if (not manifest.get('diagnostic_peeq_all_section_points') or
            strip_diagnostic_plastic(diagnostic_text) != main_text):
        raise RuntimeError('Diagnostic/main physical input or all-section-point output contract mismatch')
    if config.get('diagnostic_element_history_enabled', False):
        validate_element_history_diagnostic(main_text, diagnostic_text, pretrial_state, config)
    main_instance, main_part = LOCAL_SECTION.infer_target_instance_and_part(main_text)
    diagnostic_instance, diagnostic_part = LOCAL_SECTION.infer_target_instance_and_part(diagnostic_text)
    if (main_instance.upper(), main_part.upper()) != (diagnostic_instance.upper(), diagnostic_part.upper()):
        raise RuntimeError('Diagnostic input target differs from main input')
    snapshot = main_snapshot if main_snapshot is not None else diagnostic_main_snapshot(
        main_text, main_odb, step_name, main_frame, config)
    main_time = finite(snapshot['frame_time'], 'main frame time')
    main_period = finite(snapshot['step_period'], 'main step period')
    if main_period <= 0.0 or main_time > main_period + max(1.0e-10, main_period * 1.0e-8):
        raise RuntimeError('Main frame is outside its diagnostic-compatible step period')
    time_tolerance = max(1.0e-10, main_period * 1.0e-8)
    step_number = snapshot['step_keys'].index(step_name) + 1

    def converged(frame, role):
        if (finite(frame.frameValue, role + ' time') <= 0.0 or
                any(word in str(getattr(frame, 'description', '')).upper()
                    for word in ('SPECIAL', 'FATAL', 'UNCONVERGED'))):
            return False
        key = '%d:%d' % (step_number, int(getattr(frame, 'incrementNumber', -1)))
        row = evidence[role]['converged_increments'].get(key)
        return bool(row and abs(float(frame.frameValue) - row[0]) <= row[1] + time_tolerance)

    main_frame_scalar = _Namespace()
    main_frame_scalar.frameValue = snapshot['frame_time']
    main_frame_scalar.incrementNumber = snapshot['frame_increment']
    main_frame_scalar.description = snapshot['frame_description']
    if not converged(main_frame_scalar, 'main'):
        raise DiagnosticFrameUnavailable('Main frame is not a verified nonzero converged increment')
    applied = manifest_applied
    groups = ['AZ_%02d' % number for number in range(1, 16)]
    if not applied.issubset(set(groups)):
        raise RuntimeError('Invalid applied AZ set in diagnostic PEEQ reader')
    main_mesh = snapshot['main_mesh']
    main_nodes = snapshot['main_nodes']
    main_sets = snapshot['main_sets']
    if len(set().union(*main_sets.values())) != sum(len(labels) for labels in main_sets.values()):
        raise RuntimeError('Diagnostic PEEQ requires disjoint main AZ sets')
    main_steps = snapshot['step_keys']
    main_geometry = snapshot['main_geometry']

    native_path = (diagnostic_odb_path.encode(sys.getfilesystemencoding() or 'utf-8')
                   if isinstance(diagnostic_odb_path, unicode) else diagnostic_odb_path)
    diagnostic_odb = openOdb(native_path, readOnly=True)
    try:
        diagnostic_assembly = diagnostic_odb.rootAssembly
        diagnostic_target = instance(diagnostic_assembly, diagnostic_instance)
        diagnostic_mesh = dict((int(element.label), (str(element.type), tuple(element.connectivity)))
                               for element in diagnostic_target.elements)
        diagnostic_nodes = dict((int(node.label), tuple(float(x) for x in node.coordinates))
                                for node in diagnostic_target.nodes)
        if main_mesh != diagnostic_mesh or main_nodes != diagnostic_nodes:
            raise RuntimeError('Diagnostic mesh/connectivity/reference coordinates differ from main')
        for group in groups:
            labels = PROBE.assembly_set_labels(diagnostic_assembly, 'AZ_L_sur_' + group[-2:], diagnostic_instance)
            if labels != main_sets[group] or not labels.issubset(set(main_mesh)):
                raise RuntimeError('Diagnostic AZ membership differs from main: ' + group)
        if main_steps != list(diagnostic_odb.steps.keys()):
            raise RuntimeError('Diagnostic step sequence differs from main')
        diagnostic_step = diagnostic_odb.steps[step_name]
        period = finite(diagnostic_step.timePeriod, 'step period')
        if abs(period - main_period) > max(1.0e-12, abs(main_period) * 1.0e-12):
            raise RuntimeError('Diagnostic step period differs from main')
        frames = list(diagnostic_step.frames)
        times = [finite(frame.frameValue, 'frame time') for frame in frames]
        if (not times or times != sorted(times) or times[-1] > period + time_tolerance):
            raise RuntimeError('Invalid diagnostic step frame times')
        if (evidence['diagnostic']['completed'] and times[-1] < period - time_tolerance):
            raise RuntimeError('Completed diagnostic ODB does not cover its full step')
        eligible = [index for index, value in enumerate(times)
                    if abs(value - main_time) <= time_tolerance and converged(frames[index], 'diagnostic')]
        if not eligible:
            raise DiagnosticFrameUnavailable('No exact converged diagnostic frame at the main load state')
        frame_index = eligible[-1]
        frame = frames[frame_index]
        if any(word in str(getattr(frame, 'description', '')).upper() for word in ('SPECIAL', 'FATAL')):
            raise RuntimeError('Diagnostic selected frame is not a regular converged frame')
        elem_sections, plastic_tables, target_part = REPORT_CORE.parse_part_section_material_map(
            diagnostic_text, diagnostic_instance)
        owner = dict((label, group) for group, labels in main_sets.items() for label in labels)
        expected_points = {}
        for label, group in owner.items():
            layers = elem_sections.get(label, [])
            if not layers:
                raise RuntimeError('Diagnostic AZ element has no section lineage: ' + str(label))
            if group not in applied:
                if any(layer['material'] not in plastic_tables for layer in layers):
                    raise RuntimeError('Unsoftened diagnostic AZ layer has no Plastic law: ' + str(label))
                expected_points[label] = set(point for layer in layers
                    for point in range(int(layer['sp_start']), int(layer['sp_end']) + 1))
        seen_points = dict((label, set()) for label in owner)
        maxima = dict((label, 0.0) for label in owner)
        rows, by_material = [], {}
        if 'PEEQ' not in frame.fieldOutputs and expected_points:
            raise RuntimeError('Diagnostic PEEQ is missing for unsoftened AZ elements')
        if 'PEEQ' in frame.fieldOutputs:
            for value in frame.fieldOutputs['PEEQ'].values:
                if str(value.instance.name).upper() != diagnostic_instance.upper():
                    continue
                label = int(value.elementLabel)
                if label not in owner:
                    continue
                section = getattr(value, 'sectionPoint', None)
                point = int(getattr(section, 'number', 1)) if section is not None else 1
                try:
                    peeq = float(value.data)
                except (TypeError, ValueError):
                    peeq = float(value.data[0])
                peeq = finite(peeq, 'PEEQ for element ' + str(label))
                material = REPORT_CORE.material_for_value(elem_sections, label, point)
                if material.startswith('UNKNOWN'):
                    raise RuntimeError('Diagnostic PEEQ has unknown section lineage: ' + str(label))
                seen_points[label].add(point)
                maxima[label] = max(maxima[label], peeq)
                rows.append((label, point, material, peeq))
                by_material.setdefault(material, []).append(peeq)
        for label, required in expected_points.items():
            if seen_points[label] != required:
                raise RuntimeError('Incomplete diagnostic PEEQ section coverage for element %s: expected=%s actual=%s' %
                                   (label, sorted(required), sorted(seen_points[label])))
        for label, group in owner.items():
            if not seen_points[label]:
                if group not in applied:
                    raise RuntimeError('Missing diagnostic PEEQ element: ' + str(label))
                rows.append((label, 1, 'ACCEPTED_SOFTENED_NO_PEEQ', 0.0))
                by_material.setdefault('ACCEPTED_SOFTENED_NO_PEEQ', []).append(0.0)
        if config.get('diagnostic_element_history_enabled', False):
            rows, maxima, by_material = element_history_diagnostic_values(rows, pretrial_state)
        provenance = {
            'policy': 'DIAGNOSTIC_PEEQ_ONLY_MAIN_RESPONSE_AND_GEOMETRY_UNCHANGED',
            'manifest': os.path.abspath(manifest_path),
            'main_job': job, 'main_odb': main_odb_path,
            'main_input_sha256': manifest['main_input_sha256'],
            'main_odb_sha256': manifest['main_odb_sha256'],
            'diagnostic_job': diagnostic_job, 'diagnostic_input': diagnostic_input,
            'diagnostic_input_sha256': manifest['diagnostic_input_sha256'],
            'diagnostic_odb': diagnostic_odb_path,
            'diagnostic_odb_sha256': manifest['diagnostic_odb_sha256'],
            'step_name': step_name, 'main_frame_time': main_time,
            'diagnostic_frame_index': frame_index, 'diagnostic_frame_time': times[frame_index],
            'diagnostic_time_lag': main_time - times[frame_index],
            'frame_rule': 'EXACT_CONVERGED_SAME_LOAD_NO_INTERPOLATION',
            'pair_status': manifest['status'], 'time_match_tolerance': time_tolerance,
            'main_sta_sha256': manifest['main_sta_sha256'],
            'diagnostic_sta_sha256': manifest['diagnostic_sta_sha256'],
            'converged_increment_ids_verified': True,
            'mesh_and_AZ_membership_verified': True, 'section_point_coverage_verified': True,
            'required_peeq_elements': len(expected_points),
            'softened_no_peeq_allowed_groups': sorted(applied),
            'AZ_element_count_by_region': dict((group, len(labels)) for group, labels in main_sets.items()),
        }
        result = {'rows': rows, 'by_material': by_material, 'plastic_tables': plastic_tables,
                  'element_maxima': maxima, 'provenance': provenance}
        if config.get('diagnostic_element_history_enabled', False):
            result['accepted_element_history'] = element_history_accept(
                main_text, main_odb, main_frame, main_instance, pretrial_state, rows, provenance,
                main_geometry=main_geometry)
        return result
    finally:
        diagnostic_odb.close()

def _build_report_core():
    """
    v48_report_core.py

    Run inside the failed analysis folder with Abaqus Python:

        abaqus python v48_report_core.py J3AZP_iter_023

    If the job name is omitted or AUTO, the highest J3AZP*_iter_### ODB is used.

    This script does NOT remesh and does NOT modify material properties. It:
      1) selects the last regular converged frame of the failed ODB;
      2) reports AZ/PEDI/TOP open-boundary lengths and strains;
      3) reports actual AZ PEEQ statistics, including best-effort separation by
         composite-layer material (cell wall / cuticle);
      4) writes suggested shifted Plastic tables for manual review only;
      5) writes V48_HANDOFF.json containing immutable original L0, P_ref,
         current independent control lambdas, accepted base pressure, and current target pressure.

    The handoff is consumed by the companion base/applied V48 runner after the user
    has created/edited a remeshed Job-3.inp.
    """
    configured_feedback_factor = GROUP_POLICY.pressure_feedback_factor
    load_policy_config = GROUP_POLICY.load_policy_config
    local_az_length_set_for_surface = GROUP_POLICY.local_az_length_set_for_surface

    import os
    import re
    import sys
    import csv
    import json
    import math
    import traceback

    try:
        from odbAccess import openOdb
    except Exception as exc:
        print("ERROR: Run with Abaqus Python.")
        print(str(exc))
        sys.exit(2)

    # target instance initialized by V58_COMMON
    AZ_PRESSURE_REGEX = r"^AZ_p_surface_(\d+)$"
    GROUP_LENGTH_CANDIDATES = {
        "AZ": ["AZ_L_sur_TOTAL"],
        "PEDI_01": ["PEDI_L_sur_01"],
        "PEDI_02": ["PEDI_L_sur_02"],
        "TOP": ["top_L_sur_01", "top_L_sur", "TOP_L_sur_01", "TOP_L_sur"],
    }
    GROUP_SURFACE_CANDIDATES = {
        "PEDI_01": ["PEDI_p_surface_01"],
        "PEDI_02": ["PEDI_p_surface_02"],
        "TOP": ["top_surface_p", "TOP_surface_p", "top_p_surface"],
    }

    INCREMENTAL_YIELD_FLOOR_FRACTION = 1.0e-3
    INCREMENTAL_YIELD_FLOOR_ABS = 1.0e-6


    def norm(s):
        return str(s).upper()


    def set_target_instance(value):
        global _V58_REPORT_TARGET_INSTANCE
        _V58_REPORT_TARGET_INSTANCE = str(value)


    def safe_close_odb(odb, warning_path="V48_ODB_CLOSE_WARNING.txt"):
        """Close an Abaqus ODB without allowing a stale/already-closed handle to
        invalidate a report that has already been written successfully.

        Any exception from the report body still propagates normally; only a
        cleanup-time close exception is converted to a warning.
        """
        try:
            odb.close()
        except Exception:
            text = "WARNING: ODB close cleanup raised an exception after report processing.\n" + traceback.format_exc()
            try:
                write_text(warning_path, text)
            except Exception:
                pass
            print(text)


    def pressure_feedback_factor(group, L0, L):
        return configured_feedback_factor(group, L0, L)


    def read_text(path):
        with open(path, "r") as f:
            return f.read()


    def write_text(path, text):
        with open(path, "w") as f:
            f.write(text)


    def float_token(x):
        return float(str(x).strip().replace("D", "E").replace("d", "e"))


    def parse_attrs(header):
        out = {}
        parts = [p.strip() for p in header.split(",")]
        out["__keyword__"] = parts[0].upper()
        for p in parts[1:]:
            if "=" in p:
                k, v = p.split("=", 1)
                out[k.strip().lower()] = v.strip()
            elif p:
                out[p.lower()] = True
        return out


    def is_keyword(line):
        s = line.lstrip()
        return s.startswith("*") and not s.startswith("**")


    def percentile(values, q):
        vals = sorted([float(v) for v in values])
        if not vals:
            return None
        if len(vals) == 1:
            return vals[0]
        x = (len(vals) - 1) * float(q)
        i = int(math.floor(x))
        j = int(math.ceil(x))
        if i == j:
            return vals[i]
        a = x - i
        return vals[i] * (1.0 - a) + vals[j] * a


    def stats(values):
        vals = [float(v) for v in values]
        if not vals:
            return {"n": 0, "nonzero_n": 0, "min": None, "mean": None,
                    "median": None, "p90": None, "p95": None, "max": None}
        return {
            "n": len(vals),
            "nonzero_n": len([v for v in vals if abs(v) > 1.0e-14]),
            "min": min(vals),
            "mean": sum(vals) / float(len(vals)),
            "median": percentile(vals, 0.50),
            "p90": percentile(vals, 0.90),
            "p95": percentile(vals, 0.95),
            "max": max(vals),
        }


    def parse_message_progress(msg_path):
        if not os.path.exists(msg_path):
            return None
        text = read_text(msg_path).replace("\r\n", "\n").replace("\r", "\n")
        current_step = None
        current_increment = None
        last_success_step = None
        last_success_increment = None
        step_dt_sum = {}
        re_step = re.compile(r"\bSTEP\s+(\d+)\s+INCREMENT\s+(\d+)\s+STEP TIME", re.I)
        re_inc = re.compile(r"INCREMENT\s+(\d+)\s+STARTS\.", re.I)
        re_done = re.compile(r"TIME INCREMENT COMPLETED\s+([+\-0-9.EeDd]+)", re.I)
        for line in text.split("\n"):
            m = re_step.search(line)
            if m:
                current_step = int(m.group(1))
            m = re_inc.search(line)
            if m:
                current_increment = int(m.group(1))
            m = re_done.search(line)
            if m and current_step is not None and current_increment is not None:
                dt = float_token(m.group(1))
                last_success_step = current_step
                last_success_increment = current_increment
                step_dt_sum[current_step] = step_dt_sum.get(current_step, 0.0) + dt
        if last_success_step is None:
            return None
        return {
            "last_success_step": last_success_step,
            "last_success_increment": last_success_increment,
            "summed_step_time": step_dt_sum.get(last_success_step),
        }


    def resolve_odb_step_key(odb, requested_step_name):
        """Resolve a JSON-loaded step name against an Abaqus OdbRepository.

        Abaqus Python can return a unicode value from json.load while the ODB
        repository is keyed by its native string type.  Repository membership
        tests can therefore report False even though direct lookup of the same
        visible step name is valid.  Resolve against the explicit key list instead
        of using ``requested_step_name in odb.steps``.
        """
        requested_text = str(requested_step_name)
        available = list(odb.steps.keys())
        for key in available:
            if str(key) == requested_text:
                return key
        requested_norm = norm(requested_text)
        for key in available:
            if norm(key) == requested_norm:
                return key
        raise RuntimeError(
            "V82 requested step is not in ODB: {0}; available steps: {1}".format(
                requested_text, ", ".join([str(x) for x in available])))


    def choose_last_converged_frame(odb, job):
        # V82 can request a controlled-remesh or overshoot-safe frame even when the
        # Abaqus job completed successfully. The selection file is written by
        # v82_probe_odb.py in the same work directory.
        selection_path = "V82_FRAME_SELECTION.json"
        if os.path.exists(selection_path):
            try:
                selection = json.load(open(selection_path, "r"))
                if norm(selection.get("job", "")) == norm(job):
                    step_name = resolve_odb_step_key(odb, selection.get("step_name"))
                    step = odb.steps[step_name]
                    chosen = int(selection.get("frame_index"))
                    if chosen < 0 or chosen >= len(step.frames):
                        raise RuntimeError("V82 requested frame is out of range: " + str(chosen))
                    return step_name, chosen, step, step.frames[chosen], {
                        "source": "V82_FRAME_SELECTION",
                        "selection": selection,
                    }
            except Exception:
                raise
        progress = parse_message_progress(job + ".msg")
        step_names = list(odb.steps.keys())
        if not step_names:
            raise RuntimeError("ODB has no steps")
        if progress is not None:
            idx = max(0, min(progress["last_success_step"] - 1, len(step_names) - 1))
        else:
            idx = len(step_names) - 1
        step_name = step_names[idx]
        step = odb.steps[step_name]
        if not step.frames:
            raise RuntimeError("Selected step has no frames: " + step_name)
        chosen = None
        target = progress.get("summed_step_time") if progress else None
        if target is not None:
            tol = max(1.0e-10, abs(target) * 1.0e-8)
            for i, frame in enumerate(step.frames):
                if frame.frameValue <= target + tol:
                    chosen = i
        if chosen is None:
            chosen = len(step.frames) - 1
            desc = str(getattr(step.frames[chosen], "description", "")).upper()
            if ("SPECIAL" in desc or "FATAL" in desc) and chosen > 0:
                chosen -= 1
        return step_name, chosen, step, step.frames[chosen], progress


    def auto_job_name():
        pat = re.compile(r"^(.*?iter_)(\d+)\.odb$", re.I)
        found = []
        for name in os.listdir("."):
            m = pat.match(name)
            if m:
                found.append((int(m.group(2)), name[:-4]))
        if not found:
            raise RuntimeError("No *iter_###.odb found in current folder")
        found.sort()
        return found[-1][1]


    def get_set_region(assembly, set_name, element=True):
        key = norm(set_name)
        table = assembly.elementSets if element else assembly.nodeSets
        if key in table:
            return table[key]
        for iname, inst in assembly.instances.items():
            table2 = inst.elementSets if element else inst.nodeSets
            if key in table2:
                return table2[key]
        return None


    def unique_edges_from_elset(assembly, set_name):
        reg = get_set_region(assembly, set_name, True)
        if reg is None:
            return None
        out = []
        seen = {}
        for arr in reg.elements:
            for elem in arr:
                conn = list(elem.connectivity)
                if len(conn) >= 2:
                    a, b = int(conn[0]), int(conn[1])
                    key = (a, b) if a <= b else (b, a)
                    if key not in seen:
                        seen[key] = True
                        out.append((a, b))
        return out or None


    def order_path(edges):
        adj = {}
        for a, b in edges:
            adj.setdefault(a, []).append(b)
            adj.setdefault(b, []).append(a)
        bad = [k for k, v in adj.items() if len(v) not in (1, 2)]
        if bad:
            raise RuntimeError("Boundary set branches at nodes " + str(bad[:20]))
        ends = [k for k, v in adj.items() if len(v) == 1]
        if len(ends) == 2:
            start = ends[0]
            closed = False
        elif len(ends) == 0:
            start = edges[0][0]
            closed = True
        else:
            raise RuntimeError("Boundary set is not one open path/loop")
        ordered = []
        prev = None
        cur = start
        for _ in range(len(adj) + 5):
            ordered.append(cur)
            nxts = [x for x in adj[cur] if x != prev]
            if not nxts:
                break
            nxt = nxts[0]
            prev, cur = cur, nxt
            if closed and cur == start:
                break
        if len(ordered) != len(adj):
            raise RuntimeError("Boundary ordering did not visit all nodes")
        return ordered, closed


    def node_base_coords(assembly, labels):
        want = dict((int(x), True) for x in labels)
        out = {}
        for iname, inst in assembly.instances.items():
            for node in inst.nodes:
                lab = int(node.label)
                if lab in want and lab not in out:
                    out[lab] = node.coordinates
        missing = [x for x in labels if x not in out]
        if missing:
            raise RuntimeError("Missing node coordinates: " + str(missing[:20]))
        return out


    def frame_coords(frame, labels, base):
        want = dict((int(x), True) for x in labels)
        coord = {}
        disp = {}
        if "COORD" in frame.fieldOutputs:
            for v in frame.fieldOutputs["COORD"].values:
                lab = int(v.nodeLabel)
                if lab in want:
                    coord[lab] = v.data
        if "U" in frame.fieldOutputs:
            for v in frame.fieldOutputs["U"].values:
                lab = int(v.nodeLabel)
                if lab in want:
                    disp[lab] = v.data
        out = {}
        for lab in labels:
            if lab in coord:
                out[lab] = (float(coord[lab][0]), float(coord[lab][1]))
            else:
                b = base[lab]
                u = disp.get(lab)
                if u is None:
                    out[lab] = (float(b[0]), float(b[1]))
                else:
                    out[lab] = (float(b[0] + u[0]), float(b[1] + u[1]))
        return out


    def path_length(points, closed):
        n = len(points)
        total = 0.0
        last = n if closed else n - 1
        for i in range(last):
            p = points[i]
            q = points[(i + 1) % n]
            dx = q[0] - p[0]
            dy = q[1] - p[1]
            total += math.sqrt(dx * dx + dy * dy)
        return total


    def measure_set_at_frame(assembly, frame, set_name):
        """Exact total wire length of the existing Assembly-level Elset.

        Every unique two-node element edge is measured and summed. Disconnected
        components are allowed. Components are never connected by angle sorting.
        """
        global _V58_REPORT_TARGET_INSTANCE
        key = norm(set_name)
        if key not in assembly.elementSets:
            raise RuntimeError("Exact Assembly-level Elset not found: " + str(set_name))
        if norm(_V58_REPORT_TARGET_INSTANCE) not in assembly.instances:
            raise RuntimeError("Target instance not found in ODB: " + str(_V58_REPORT_TARGET_INSTANCE))
        inst = assembly.instances[norm(_V58_REPORT_TARGET_INSTANCE)]
        base = dict((int(n.label), (float(n.coordinates[0]), float(n.coordinates[1]))) for n in inst.nodes)

        coord = {}
        disp = {}
        if "COORD" in frame.fieldOutputs:
            for v in frame.fieldOutputs["COORD"].values:
                try:
                    if norm(v.instance.name) != norm(_V58_REPORT_TARGET_INSTANCE):
                        continue
                except Exception:
                    continue
                coord[int(v.nodeLabel)] = (float(v.data[0]), float(v.data[1]))
        if "U" in frame.fieldOutputs:
            for v in frame.fieldOutputs["U"].values:
                try:
                    if norm(v.instance.name) != norm(_V58_REPORT_TARGET_INSTANCE):
                        continue
                except Exception:
                    continue
                disp[int(v.nodeLabel)] = (float(v.data[0]), float(v.data[1]))

        edges = []
        seen = {}
        reg = assembly.elementSets[key]
        for arr in reg.elements:
            for elem in arr:
                conn = list(elem.connectivity)
                if len(conn) != 2:
                    continue
                a, b = int(conn[0]), int(conn[1])
                edge_key = (a, b) if a <= b else (b, a)
                if edge_key not in seen:
                    seen[edge_key] = True
                    edges.append((a, b))
        if not edges:
            raise RuntimeError("No two-node wire elements in Assembly Elset " + str(set_name))

        def xy(lab):
            if lab in coord:
                return coord[lab]
            if lab not in base:
                raise RuntimeError("Node label missing from target instance: " + str(lab))
            u = disp.get(lab, (0.0, 0.0))
            return (base[lab][0] + u[0], base[lab][1] + u[1])

        total = 0.0
        node_to_edges = {}
        for i, (a, b) in enumerate(edges):
            xa, ya = xy(a); xb, yb = xy(b)
            dx = xb - xa; dy = yb - ya
            total += math.sqrt(dx * dx + dy * dy)
            node_to_edges.setdefault(a, []).append(i)
            node_to_edges.setdefault(b, []).append(i)
        unseen = dict((i, True) for i in range(len(edges)))
        components = 0
        while unseen:
            components += 1
            start = next(iter(unseen))
            stack = [start]
            while stack:
                ei = stack.pop()
                if ei not in unseen:
                    continue
                del unseen[ei]
                a, b = edges[ei]
                stack.extend(node_to_edges.get(a, []))
                stack.extend(node_to_edges.get(b, []))
        return total, "assembly_elset_total_wire_length_components_{0}".format(components)


    def find_real_set_name(assembly, candidates):
        all_names = {}
        for k in assembly.elementSets.keys():
            all_names[norm(k)] = k
        for iname, inst in assembly.instances.items():
            for k in inst.elementSets.keys():
                all_names[norm(k)] = k
        for c in candidates:
            if norm(c) in all_names:
                return all_names[norm(c)]
        return None


    def detect_surface_names(assembly):
        names = list(assembly.surfaces.keys())
        upper = dict((norm(x), x) for x in names)
        result = {"AZ": []}
        rx = re.compile(AZ_PRESSURE_REGEX, re.I)
        for name in names:
            if rx.match(str(name)):
                result["AZ"].append(name)
        result["AZ"].sort()
        for group in ["PEDI_01", "PEDI_02", "TOP"]:
            result[group] = []
            for c in GROUP_SURFACE_CANDIDATES[group]:
                if norm(c) in upper:
                    result[group] = [upper[norm(c)]]
                    break
        return result


    def surface_element_labels(assembly, surface_names, target_instance):
        labels = {}
        for sname in surface_names:
            surf = assembly.surfaces[sname]
            try:
                arrays = surf.elements
            except Exception:
                arrays = []
            for arr in arrays:
                for elem in arr:
                    try:
                        iname = elem.instanceName
                    except Exception:
                        iname = target_instance
                    if norm(iname) == norm(target_instance):
                        labels[int(elem.label)] = True
        return labels


    def parse_int_set_data(header, rows):
        attrs = parse_attrs(header)
        vals = []
        for row in rows:
            s = row.strip()
            if not s or s.startswith("**"):
                continue
            for tok in s.replace(" ", "").split(","):
                if tok:
                    try:
                        vals.append(int(tok))
                    except Exception:
                        pass
        if "generate" in attrs and len(vals) >= 2:
            inc = vals[2] if len(vals) > 2 else 1
            return list(range(vals[0], vals[1] + (1 if inc > 0 else -1), inc))
        return vals


    def parse_part_section_material_map(inp_text, target_instance):
        lines = inp_text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
        target_part = None
        in_assembly = False
        for line in lines:
            if not is_keyword(line):
                continue
            a = parse_attrs(line)
            kw = a["__keyword__"]
            if kw == "*ASSEMBLY":
                in_assembly = True
            elif kw == "*END ASSEMBLY":
                in_assembly = False
            elif in_assembly and kw == "*INSTANCE" and norm(a.get("name", "")) == norm(target_instance):
                target_part = a.get("part")
                break
        if target_part is None:
            return {}, {}, None

        current_part = None
        elsets = {}
        section_defs = []
        material_plastic = {}
        current_material = None
        i = 0
        while i < len(lines):
            line = lines[i]
            if not is_keyword(line):
                i += 1
                continue
            a = parse_attrs(line)
            kw = a["__keyword__"]
            j = i + 1
            while j < len(lines) and not is_keyword(lines[j]):
                j += 1
            rows = lines[i + 1:j]
            if kw == "*PART":
                current_part = a.get("name")
            elif kw == "*END PART":
                current_part = None
            elif kw == "*MATERIAL":
                current_material = a.get("name")
            elif kw == "*PLASTIC" and current_material:
                table = []
                for row in rows:
                    s = row.strip()
                    if not s or s.startswith("**"):
                        continue
                    p = [x.strip() for x in row.split(",")]
                    if len(p) >= 2:
                        try:
                            table.append((float_token(p[0]), float_token(p[1])))
                        except Exception:
                            pass
                if table:
                    material_plastic[current_material] = table
            if current_part and norm(current_part) == norm(target_part):
                if kw == "*ELSET":
                    name = a.get("elset")
                    if name:
                        elsets[norm(name)] = parse_int_set_data(line, rows)
                elif kw == "*SHELL SECTION":
                    eset = a.get("elset")
                    if eset:
                        if "composite" in a:
                            layers = []
                            sp0 = 1
                            for row in rows:
                                s = row.strip()
                                if not s or s.startswith("**"):
                                    continue
                                p = [x.strip() for x in row.split(",")]
                                if len(p) >= 3:
                                    try:
                                        nsp = int(float_token(p[1]))
                                    except Exception:
                                        nsp = 1
                                    mat = p[2]
                                    layers.append({"material": mat, "sp_start": sp0, "sp_end": sp0 + nsp - 1})
                                    sp0 += nsp
                            section_defs.append({"elset": eset, "layers": layers})
                        else:
                            mat = a.get("material", "UNKNOWN")
                            nsp = 1
                            for row in rows:
                                s = row.strip()
                                if not s or s.startswith("**"):
                                    continue
                                p = [x.strip() for x in row.split(",")]
                                if len(p) >= 2:
                                    try:
                                        nsp = int(float_token(p[1]))
                                    except Exception:
                                        pass
                                break
                            section_defs.append({"elset": eset, "layers": [{"material": mat, "sp_start": 1, "sp_end": nsp}]})
            i = j

        elem_sections = {}
        for sec in section_defs:
            labels = elsets.get(norm(sec["elset"]), [])
            for lab in labels:
                elem_sections[int(lab)] = sec["layers"]
        return elem_sections, material_plastic, target_part


    def material_for_value(elem_sections, elem_label, sp_number):
        layers = elem_sections.get(int(elem_label))
        if not layers:
            return "UNKNOWN"
        for layer in layers:
            if int(sp_number) >= int(layer["sp_start"]) and int(sp_number) <= int(layer["sp_end"]):
                return layer["material"]
        return "UNKNOWN_SP_{0}".format(sp_number)


    def collect_az_peeq(frame, assembly, inp_text):
        if load_policy_config().get('diagnostic_peeq_enabled', False):
            raise RuntimeError('Diagnostic policy cannot read PEEQ from the main ODB or substitute zeros')
        surfaces = detect_surface_names(assembly)
        az_labels = surface_element_labels(assembly, surfaces.get("AZ", []), _V58_REPORT_TARGET_INSTANCE)
        if not az_labels:
            raise RuntimeError("Could not identify AZ elements from AZ pressure surfaces in ODB")
        elem_sections, plastic_tables, target_part = parse_part_section_material_map(inp_text, _V58_REPORT_TARGET_INSTANCE)
        if "PEEQ" not in frame.fieldOutputs:
            cfg = load_policy_config()
            postyield_linear = str(cfg.get(
                "postyield_material_mode", "")).strip().upper() in (
                    "LOCAL_LINEAR_ELASTIC_AFTER_PEEQ_ONSET",
                    "GLOBAL_LINEAR_ELASTIC_AFTER_ALL_AZ_PEEQ_ONSET")
            if not postyield_linear and not no_plastic_material_model(cfg):
                raise RuntimeError("PEEQ is not present in selected frame")
            # Once every relevant local AZ material has switched to Elastic-only,
            # Abaqus can omit the PEEQ field entirely.  Emit explicit zeros so the
            # local policy can retain its already-accepted onset memory instead of
            # aborting the remesh chain.
            rows = [(int(lab), 1, "ELASTIC_NO_PEEQ", 0.0)
                    for lab in sorted(az_labels)]
            return rows, {"ELASTIC_NO_PEEQ": [0.0 for _ in rows]}, \
                plastic_tables, surfaces, target_part
        rows = []
        by_material = {}
        for v in frame.fieldOutputs["PEEQ"].values:
            try:
                iname = v.instance.name
            except Exception:
                iname = _V58_REPORT_TARGET_INSTANCE
            if norm(iname) != norm(_V58_REPORT_TARGET_INSTANCE):
                continue
            lab = int(v.elementLabel)
            if lab not in az_labels:
                continue
            sp = getattr(v, "sectionPoint", None)
            spn = int(getattr(sp, "number", 1)) if sp is not None else 1
            try:
                val = float(v.data)
            except Exception:
                val = float(v.data[0])
            mat = material_for_value(elem_sections, lab, spn)
            by_material.setdefault(mat, []).append(val)
            rows.append((lab, spn, mat, val))
        return rows, by_material, plastic_tables, surfaces, target_part


    def parse_dsload_pressures(inp_text):
        out = {}
        lines = inp_text.splitlines()
        in_ds = False
        custom_amp = None
        for line in lines:
            st = line.strip()
            if st.startswith("*"):
                in_ds = st.lower().startswith("*dsload")
                custom_amp = None
                if in_ds:
                    a = parse_attrs(st)
                    custom_amp = a.get("amplitude")
                continue
            if in_ds and st and not st.startswith("**"):
                p = [x.strip() for x in st.split(",")]
                if len(p) >= 3 and p[1].upper() == "P":
                    out[p[0]] = {"value": float_token(p[2]), "amplitude": custom_amp}
        return out


    def parse_step_default_amplitude(inp_text):
        for line in inp_text.splitlines():
            if line.strip().lower().startswith("*step"):
                a = parse_attrs(line.strip())
                return str(a.get("amplitude", "RAMP")).upper()
        return "RAMP"


    def controlled_surfaces_from_input(inp_text):
        ds = parse_dsload_pressures(inp_text)
        result = []
        rx = re.compile(AZ_PRESSURE_REGEX, re.I)
        for s in ds.keys():
            if rx.match(s):
                result.append(s)
        for group in ["PEDI_01", "PEDI_02", "TOP"]:
            for c in GROUP_SURFACE_CANDIDATES[group]:
                if c in ds and c not in result:
                    result.append(c)
                    break
        return result, ds




    def surface_region_elset_map(inp_text):
        """Return exact Surface name -> exact referenced region Elset for one-row surfaces."""
        lines = inp_text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
        out = {}
        i = 0
        while i < len(lines):
            st = lines[i].strip()
            if not st.lower().startswith("*surface"):
                i += 1
                continue
            attrs = parse_attrs(st)
            name = attrs.get("name")
            rows = []
            j = i + 1
            while j < len(lines) and not is_keyword(lines[j]):
                row = lines[j].strip()
                if row and not row.startswith("**"):
                    parts = [x.strip() for x in row.split(",")]
                    if len(parts) >= 2 and parts[0]:
                        rows.append((parts[0], parts[1].upper()))
                j += 1
            if name and len(rows) == 1:
                out[norm(name)] = {"surface": name, "region": rows[0][0], "side": rows[0][1]}
            i = j
        return out


    def resolve_surface_length_mapping(inp_text, controlled, state_mapping):
        out = dict(state_mapping or {})
        rx = re.compile(AZ_PRESSURE_REGEX, re.I)
        cfg = load_policy_config()
        for surf in controlled:
            if any(norm(k) == norm(surf) for k in out.keys()):
                continue
            if rx.match(surf):
                out[surf] = local_az_length_set_for_surface(surf, cfg)
        return out


    def _job_iteration_number(job):
        m = re.search(r"(?i)iter_(\d+)$", str(job))
        return int(m.group(1)) if m else None


    def _canonical_length_set(group):
        match = re.match(r'(?i)^AZ_(\d+)$', str(group))
        if match:
            return 'AZ_L_sur_%02d' % int(match.group(1))
        return {
            "AZ": "AZ_L_sur_TOTAL",
            "PEDI_01": "PEDI_L_sur_01",
            "PEDI_02": "PEDI_L_sur_02",
            "TOP": "top_L_sur",
        }.get(group, group)


    def _safe_row_float(row, names, default=None):
        for name in names:
            if name in row and str(row.get(name, "")).strip() != "":
                try:
                    return float(row[name])
                except Exception:
                    pass
        return default


    def _load_state_from_cell_log(job, inp_text):
        """Read either the original 31b cell_log or the simplified V44 cell_log.

        V44 full-auto writes cell_log.csv but does not write group_lambda_log.csv.
        The failed iteration state is reconstructed from the latest completed row
        and the actual *Dsload values in the failed input, which are the loads that
        generated the failed ODB.
        """
        cell_log_path = None
        for candidate in ["V68_cell_log.csv", "V67_cell_log.csv", "V64_cell_log.csv", "V62_cell_log.csv", "V60_cell_log.csv", "cell_log.csv"]:
            if os.path.exists(candidate):
                cell_log_path = candidate
                break
        if cell_log_path is None:
            return None, None
        rows = []
        with open(cell_log_path, "r") as f:
            for row in csv.DictReader(f):
                try:
                    row["_iter"] = int(float(row.get("iter", "0")))
                except Exception:
                    continue
                rows.append(row)
        if not rows:
            return None, None

        failed_it = _job_iteration_number(job)
        candidates = [r["_iter"] for r in rows if failed_it is None or r["_iter"] < failed_it]
        if not candidates:
            candidates = [r["_iter"] for r in rows]
        last_it = max(candidates)
        use = [r for r in rows if r["_iter"] == last_it]

        ds_now = parse_dsload_pressures(inp_text)
        p_ref = {}
        total = {}
        base = {}
        l0 = {}
        previous_L = {}
        surface_group = {}
        surface_length = {}
        group_lambda = {}
        group_rep = {}

        # First collect the latest completed state.
        for r in use:
            surf = r.get("pressure_surface")
            group = r.get("group")
            if not surf or not group:
                continue
            aset = r.get("length_set") or _canonical_length_set(group)
            pref = _safe_row_float(r, ["P_ref"])
            l0v = _safe_row_float(r, ["L0"])
            lv = _safe_row_float(r, ["L"])
            pbase = _safe_row_float(r, ["P_base_memory_at_remesh", "P_base_in_geometry"], 0.0)
            pnext = _safe_row_float(r, ["P_next_history", "P_next", "P_target_next", "P_target_history", "P_target"])
            pcur = _safe_row_float(r, ["P_history_total", "P_physical_total", "P_input"])
            if pref is not None:
                p_ref[surf] = pref
            if l0v is not None:
                l0[aset] = l0v
            if lv is not None:
                previous_L[aset] = lv
            base[surf] = 0.0 if pbase is None else pbase
            total[surf] = pnext if pnext is not None else pcur
            surface_group[surf] = group
            surface_length[surf] = aset
            if group not in group_rep:
                group_rep[group] = r

        # The failed input contains the Abaqus APPLIED DELTA endpoint. The remeshed
        # geometry is associated with remembered Pbase history, so the accepted
        # pressure-history endpoint is Pbase_memory + Papplied.
        for surf in list(total.keys()):
            if surf in ds_now:
                pbase = max(0.0, float(base.get(surf, 0.0)))
                papplied = max(0.0, float(ds_now[surf]["value"]))
                total[surf] = pbase + papplied
                base[surf] = pbase

        # Recover one independent control lambda per local AZ surface and one per non-AZ group.
        for group in sorted(set(surface_group.values())):
            values = []
            floors = []
            for r in use:
                if str(r.get("group", "")) != str(group):
                    continue
                surf = r.get("pressure_surface")
                if not surf:
                    continue
                aset = r.get("length_set") or surface_length.get(surf) or _canonical_length_set(group)
                L0 = l0.get(aset)
                Lprev = previous_L.get(aset)
                pref = p_ref.get(surf)
                ptotal = total.get(surf)
                if None not in (L0, Lprev, pref, ptotal):
                    feedback = pressure_feedback_factor(group, L0, Lprev)
                    values.append(ptotal / max(abs(pref) * feedback, 1.0e-30))
                floor_value = _safe_row_float(
                    r, ["next_lambda_group", "next_lambda", "lambda", "lambda_group"], None)
                if floor_value is not None:
                    floors.append(float(floor_value))
            equivalent = percentile(values, 0.50) if values else 0.0
            inherited_floor = max(floors) if floors else 0.0
            # V82 fallback path: preserve the logged command lambda only.  The
            # pressure/length-derived equivalent lambda is diagnostic and must not
            # be promoted into the controller state, even when JSON state recovery
            # falls back to the CSV log.
            group_lambda[group] = inherited_floor

        state = {
            "source": "cell_log",
            "p_ref_by_surface": p_ref,
            "physical_total_by_surface": total,
            "base_pressure_by_surface": base,
            "group_lambda": group_lambda,
            "original_L0_by_set": l0,
            "previous_L_by_set": previous_L,
            "surface_group": surface_group,
            "surface_length_set": surface_length,
        }
        schema = "V44" if use and "P_physical_total" in use[0] else "31b"
        return state, "{0}:{1}_iter_{2}+failed_input".format(schema, cell_log_path, last_it)


    def load_previous_state(job, inp_text):
        candidates = [
            "V60_STATE_{0}.json".format(job),
            "V58_STATE_{0}.json".format(job),
            "V58_CURRENT_STATE.json",
            "V56_STATE_{0}.json".format(job),
            "V56_CURRENT_STATE.json",
            "V55_STATE_{0}.json".format(job),
            "V55_CURRENT_STATE.json",
            "V48_STATE_{0}.json".format(job),
            "V48_CURRENT_STATE.json",
            "V47_STATE_{0}.json".format(job),
            "V47_CURRENT_STATE.json",
            "V45_STATE_{0}.json".format(job),
            "V45_CURRENT_STATE.json",
            "V44_CYCLE_CHECKPOINT.json",
            "V44_FULL_CHECKPOINT.json",
        ]
        for path in candidates:
            if os.path.exists(path):
                with open(path, "r") as f:
                    data = json.load(f)
                return data, "state_json:" + path

        state, source = _load_state_from_cell_log(job, inp_text)
        if state is not None:
            return state, source

        # Last-resort state from current input. Original L0 is filled later from the
        # earliest available iteration ODB first frame. P_ref is filled from an
        # original input copy when available.
        surfaces, ds = controlled_surfaces_from_input(inp_text)
        total = dict((s, ds[s]["value"]) for s in surfaces)
        return {
            "source": "input_only",
            "p_ref_by_surface": {},
            "physical_total_by_surface": dict(total),
            "base_pressure_by_surface": dict((s, 0.0) for s in total.keys()),
            "group_lambda": {},
            "original_L0_by_set": {},
            "surface_group": {},
            "surface_length_set": {},
        }, "input_only"


    def find_original_input_copy():
        names = [
            "V44_ORIGINAL_Job-3.inp", "V40_ORIGINAL_Job-3.inp",
            "V43_ORIGINAL_Job-3.inp", "Job-3.inp",
        ]
        roots = [os.getcwd()]
        cur = os.path.abspath(os.getcwd())
        for _ in range(3):
            cur = os.path.dirname(cur)
            roots.append(cur)
        for root in roots:
            for name in names:
                path = os.path.join(root, name)
                if os.path.exists(path):
                    return path
        return None


    def infer_original_l0_from_earliest_odb(group_set, extra_sets=None,
                                            current_odb=None, current_odb_path=None):
        """Measure L0 from the first frame of the lowest-numbered outer ODB.

        Abaqus may share one native handle for duplicate openOdb() calls to the
        same path. Closing a temporary duplicate can invalidate the caller's ODB
        and all Frame/Step proxies. Reuse the caller-owned handle when the earliest
        ODB is the current report ODB, and close only genuinely separate ODBs.
        """
        pat = re.compile(r"(?i)^J3AZP_iter_(\d+)\.odb$")
        found = []
        for name in os.listdir("."):
            m = pat.match(name)
            if m:
                found.append((int(m.group(1)), name))
        if not found:
            return {}, None
        found.sort()
        path = found[0][1]
        earliest_abs = os.path.normcase(os.path.abspath(path))
        current_abs = os.path.normcase(os.path.abspath(current_odb_path)) if current_odb_path else None
        reuse_current = current_odb is not None and current_abs == earliest_abs
        odb0 = current_odb if reuse_current else openOdb(path, readOnly=True)
        close_local = not reuse_current
        try:
            step_names = list(odb0.steps.keys())
            if not step_names or not odb0.steps[step_names[0]].frames:
                return {}, None
            frame0 = odb0.steps[step_names[0]].frames[0]
            assembly0 = odb0.rootAssembly
            out = {}
            for group, aset in group_set.items():
                real = find_real_set_name(assembly0, [aset] + GROUP_LENGTH_CANDIDATES.get(group, []))
                if real is None:
                    continue
                L0, ordering = measure_set_at_frame(assembly0, frame0, real)
                out[aset] = L0
            for aset in (extra_sets or []):
                if any(norm(k) == norm(aset) for k in out.keys()):
                    continue
                real = find_real_set_name(assembly0, [aset])
                if real is None:
                    continue
                L0, ordering = measure_set_at_frame(assembly0, frame0, real)
                out[aset] = L0
            source = os.path.abspath(path) + ":first_frame"
            if reuse_current:
                source += ":reused_open_handle"
            return out, source
        finally:
            if close_local:
                safe_close_odb(odb0, "V48_L0_ODB_CLOSE_WARNING.txt")

    def infer_target_instance_from_input(inp_text):
        """Infer the exact Assembly instance from the user's existing length Elset.

        No alias is invented. AZ_L_sur_TOTAL is preferred, then the other exact group
        length sets. The returned spelling is the one present in the input.
        """
        exact = ["AZ_L_sur_TOTAL", "AZ_L_sur_01", "PEDI_L_sur_01", "PEDI_L_sur_02", "top_L_sur"]
        lines = inp_text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
        for wanted in exact:
            pat = re.compile(r"(?i)^\s*\*Elset\b[^\n]*\belset\s*=\s*" + re.escape(wanted) + r"(?:\s*,|\s*$)[^\n]*\binstance\s*=\s*([^,\s]+)")
            for line in lines:
                m = pat.search(line)
                if m:
                    return m.group(1)
        # Exact Nset fallback, still no name guessing.
        for wanted in exact:
            pat = re.compile(r"(?i)^\s*\*Nset\b[^\n]*\bnset\s*=\s*" + re.escape(wanted) + r"(?:\s*,|\s*$)[^\n]*\binstance\s*=\s*([^,\s]+)")
            for line in lines:
                m = pat.search(line)
                if m:
                    return m.group(1)
        raise RuntimeError("Could not infer target instance from exact Assembly length sets: " + str(exact))


    def interpolate_table(table, p):
        rows = sorted([(float(s), float(e)) for s, e in table], key=lambda x: x[1])
        if not rows:
            return None, None
        if len(rows) == 1:
            return rows[0][0], 0.0
        if p <= rows[0][1]:
            a, b = rows[0], rows[1]
        elif p >= rows[-1][1]:
            a, b = rows[-2], rows[-1]
        else:
            a = rows[0]
            b = rows[1]
            for i in range(len(rows) - 1):
                if p >= rows[i][1] and p <= rows[i + 1][1]:
                    a, b = rows[i], rows[i + 1]
                    break
        de = b[1] - a[1]
        slope = (b[0] - a[0]) / de if abs(de) > 1.0e-30 else 0.0
        return a[0] + slope * (p - a[1]), slope


    def shifted_table(table, p0):
        """Incremental stress-offset table for a stress-free remeshed reference."""
        rows = sorted([(float(s), float(e)) for s, e in table], key=lambda x: x[1])
        sig0, slope0 = interpolate_table(rows, p0)
        floor = max(INCREMENTAL_YIELD_FLOOR_ABS,
                    abs(rows[0][0]) * INCREMENTAL_YIELD_FLOOR_FRACTION)
        out = [(floor, 0.0)]
        for sig, pe in rows:
            if pe > p0 + 1.0e-12:
                out.append((max(floor, floor + sig - sig0), pe - p0))
        if len(out) == 1:
            dp = 0.1
            out.append((floor + max(0.0, slope0 * dp), dp))
        return out


    def fmt(v):
        return "N/A" if v is None else "{0:.8e}".format(float(v))


    def main():
        job = sys.argv[1] if len(sys.argv) > 1 else "AUTO"
        if str(job).upper() == "AUTO":
            job = auto_job_name()
        inp_path = job + ".inp"
        odb_path = job + ".odb"
        if not os.path.exists(inp_path):
            raise RuntimeError("Missing input: " + inp_path)
        if not os.path.exists(odb_path):
            raise RuntimeError("Missing ODB: " + odb_path)

        inp_text = read_text(inp_path)
        global _V58_REPORT_TARGET_INSTANCE
        if str(_V58_REPORT_TARGET_INSTANCE).upper() == "AUTO":
            _V58_REPORT_TARGET_INSTANCE = infer_target_instance_from_input(inp_text)
        print("V60 target instance: " + str(_V58_REPORT_TARGET_INSTANCE))
        state, state_source = load_previous_state(job, inp_text)
        odb = openOdb(odb_path, readOnly=True)
        try:
            step_name, frame_index, step, frame, progress = choose_last_converged_frame(odb, job)
            # Snapshot native ODB metadata into plain Python scalars before any
            # helper can touch another ODB handle.
            frame_time_value = float(frame.frameValue)
            step_time_period_value = float(getattr(step, "timePeriod", 1.0))
            assembly = odb.rootAssembly
            policy_config = load_policy_config()
            main_snapshot = (diagnostic_main_snapshot(inp_text, odb, step_name, frame, policy_config)
                             if policy_config.get('diagnostic_peeq_enabled', False) else None)

            group_set = {}
            group_lengths = {}
            for group, candidates in GROUP_LENGTH_CANDIDATES.items():
                real = (next((name for name in main_snapshot['length_by_set']
                              if norm(name) in [norm(candidate) for candidate in candidates]), None)
                        if main_snapshot else find_real_set_name(assembly, candidates))
                if real is None:
                    raise RuntimeError("Could not find length set for " + group + ": " + str(candidates))
                group_set[group] = real
                L, ordering = (main_snapshot['length_by_set'][real] if main_snapshot else
                               measure_set_at_frame(assembly, frame, real))
                group_lengths[group] = {"set": real, "L": L, "ordering": ordering}

            diagnostic_source = None
            policy_config = load_policy_config()
            if policy_config.get('diagnostic_peeq_enabled', False):
                surfaces = detect_surface_names(assembly)
                target_part = LOCAL_SECTION.infer_target_instance_and_part(inp_text)[1]
            else:
                peeq_rows, peeq_by_material, plastic_tables, surfaces, target_part = collect_az_peeq(frame, assembly, inp_text)

            # Load factor: V48 deliberately supports only the user's intended Step RAMP
            # without custom per-load amplitudes. This keeps base pressure bookkeeping
            # transparent and auditable.
            step_amp = parse_step_default_amplitude(inp_text)
            controlled, ds = controlled_surfaces_from_input(inp_text)
            surface_length_state = resolve_surface_length_mapping(
                inp_text, controlled, state.get("surface_length_set", {}))
            # Measure every local AZ feedback region at the accepted ODB frame while
            # retaining the four global group lengths for thickness/PEEQ bookkeeping.
            measured_length_sets = {}
            for group in ["AZ", "PEDI_01", "PEDI_02", "TOP"]:
                measured_length_sets[group_set[group]] = dict(group_lengths[group])
            for surf in controlled:
                aset = None
                for key, value in surface_length_state.items():
                    if norm(key) == norm(surf):
                        aset = value
                        break
                if aset is None:
                    aset = group_set["AZ"] if re.match(AZ_PRESSURE_REGEX, surf, re.I) else None
                if aset is None or any(norm(k) == norm(aset) for k in measured_length_sets.keys()):
                    continue
                real = (next((name for name in main_snapshot['length_by_set'] if norm(name) == norm(aset)), None)
                        if main_snapshot else find_real_set_name(assembly, [aset]))
                if real is None:
                    raise RuntimeError("Could not find V78 local length set in failed ODB: " + str(aset))
                Llocal, ordering_local = (main_snapshot['length_by_set'][real] if main_snapshot else
                                         measure_set_at_frame(assembly, frame, real))
                measured_length_sets[real] = {"set": real, "L": Llocal, "ordering": ordering_local}
            custom = [(s, ds[s].get("amplitude")) for s in controlled if ds[s].get("amplitude")]
            if custom:
                raise RuntimeError("Controlled *Dsload has custom amplitude. Remove it and use Step amplitude=RAMP. Found: " + str(custom))
            if step_amp == "STEP":
                factor = 1.0
            else:
                period = step_time_period_value
                factor = max(0.0, min(1.0, frame_time_value / max(period, 1.0e-30)))

            p_ref = state.get("p_ref_by_surface", {})
            # The failed input endpoint is Papplied. The remeshed source geometry is
            # associated with Pbase history, therefore the accepted history value at
            # the last converged RAMP frame is:
            #   Paccepted = Pbase_old + factor * Papplied_endpoint.
            state_base = state.get("base_pressure_by_surface", {}) or {}
            accepted_total = {}
            new_base = {}
            for surf in controlled:
                endpoint = max(0.0, float(ds[surf]["value"]))
                old_base = 0.0
                for key, value in state_base.items():
                    if norm(key) == norm(surf):
                        old_base = max(0.0, float(value))
                        break
                accepted_total[surf] = old_base + factor * endpoint
                new_base[surf] = accepted_total[surf]

            l0_map = dict(state.get("original_L0_by_set", {}))
            l0_source = state_source
            required_length_sets = []
            for key in measured_length_sets.keys():
                if key not in required_length_sets:
                    required_length_sets.append(key)
            missing_l0_sets = [aset for aset in required_length_sets
                               if not any(norm(k) == norm(aset) for k in l0_map.keys())]
            if missing_l0_sets:
                inferred_l0, inferred_source = infer_original_l0_from_earliest_odb(
                    group_set, missing_l0_sets, current_odb=odb, current_odb_path=odb_path)
                for k, v in inferred_l0.items():
                    if not any(norm(oldk) == norm(k) for oldk in l0_map.keys()):
                        l0_map[k] = v
                if inferred_source:
                    l0_source = state_source + ";L0=" + inferred_source
                    print("V48 L0 fallback: original lengths measured from " + inferred_source)

            # Fill P_ref from the immutable original input copy if the selected log
            # schema did not provide it.
            if any(surf not in p_ref for surf in controlled):
                original_copy = find_original_input_copy()
                if original_copy:
                    orig_ds = parse_dsload_pressures(read_text(original_copy))
                    for surf in controlled:
                        if surf not in p_ref and surf in orig_ds:
                            p_ref[surf] = float(orig_ds[surf]["value"])
                    print("V48 P_ref fallback: " + os.path.abspath(original_copy))

            length_rows = []
            base_length_by_set = {}
            # Global rows remain first and keep the exact group names used by the
            # existing thickness and AZ-total-strain logic.
            for group in ["AZ", "PEDI_01", "PEDI_02", "TOP"]:
                aset = group_set[group]
                L = group_lengths[group]["L"]
                L0 = None
                for k, v in l0_map.items():
                    if norm(k) == norm(aset):
                        L0 = float(v)
                        break
                if L0 is None:
                    raise RuntimeError("Original L0 is missing for set " + aset)
                ratio = L / max(abs(L0), 1.0e-30)
                base_length_by_set[aset] = L
                length_rows.append({
                    "group": group, "set_name": aset, "L0": L0, "L": L,
                    "L_over_L0": ratio, "engineering_strain": ratio - 1.0,
                    "log_strain": math.log(max(ratio, 1.0e-30)),
                    "biaxial_thickness_scale": (1.0 / max(ratio, 1.0e-30)) ** 2,
                    "ordering": group_lengths[group]["ordering"],
                })
            # Add one explicit row per local AZ pressure surface.
            rx_local = re.compile(AZ_PRESSURE_REGEX, re.I)
            local_seen = set()
            for surf in sorted([s for s in controlled if rx_local.match(s)],
                               key=lambda s: int(rx_local.match(s).group(1))):
                aset = None
                for key, value in surface_length_state.items():
                    if norm(key) == norm(surf):
                        aset = value
                        break
                if aset is None or norm(aset) in local_seen:
                    continue
                local_seen.add(norm(aset))
                measured_key = next((k for k in measured_length_sets.keys() if norm(k) == norm(aset)), None)
                if measured_key is None:
                    raise RuntimeError("Missing measured local AZ set " + str(aset))
                L = float(measured_length_sets[measured_key]["L"])
                L0 = next((float(v) for k, v in l0_map.items() if norm(k) == norm(aset)), None)
                if L0 is None:
                    raise RuntimeError("Original local AZ L0 missing for " + str(aset))
                ratio = L / max(abs(L0), 1.0e-30)
                base_length_by_set[aset] = L
                idx = int(rx_local.match(surf).group(1))
                length_rows.append({
                    "group": "AZ_LOCAL_%02d" % idx, "set_name": aset,
                    "L0": L0, "L": L, "L_over_L0": ratio,
                    "engineering_strain": ratio - 1.0,
                    "log_strain": math.log(max(ratio, 1.0e-30)),
                    "biaxial_thickness_scale": (1.0 / max(ratio, 1.0e-30)) ** 2,
                    "ordering": measured_length_sets[measured_key]["ordering"],
                })

            # Finish all main-ODB geometry reads before opening/closing the
            # diagnostic ODB. Abaqus 2023 can invalidate cached field proxies
            # across that native handle transition (access violation, not Python).
            if policy_config.get('diagnostic_peeq_enabled', False):
                safe_close_odb(odb)
                odb = None
                diagnostic_source = diagnostic_peeq_source(
                    odb_path, inp_path, None, step_name, None, policy_config,
                    (state.get('v82_controller_state', {}) or {}).get('local_postyield_applied_groups', []),
                    main_snapshot=main_snapshot)
                peeq_rows = diagnostic_source['rows']
                peeq_by_material = diagnostic_source['by_material']
                plastic_tables = diagnostic_source['plastic_tables']

            # Write detailed PEEQ CSV.
            peeq_csv = "V48_AZ_PEEQ_LAST_CONVERGED.csv"
            with open(peeq_csv, "w") as f:
                w = csv.writer(f)
                w.writerow(["element", "section_point", "material", "PEEQ"])
                for row in peeq_rows:
                    w.writerow([row[0], row[1], row[2], "{0:.16e}".format(row[3])])

            length_csv = "V48_GROUP_LENGTH_LAST_CONVERGED.csv"
            with open(length_csv, "w") as f:
                w = csv.DictWriter(f, fieldnames=["group", "set_name", "L0", "L", "L_over_L0", "engineering_strain", "log_strain", "biaxial_thickness_scale", "ordering"])
                w.writeheader()
                for row in length_rows:
                    w.writerow(row)

            # Common AZ mean PEEQ is the only representative offset used by V48.
            # Cell wall and cuticle are bonded, so they share the same p0, while
            # each material keeps its own original stress-vs-PEEQ table.
            material_stats = dict((m, stats(vals)) for m, vals in peeq_by_material.items())
            overall_stats = stats([r[3] for r in peeq_rows])
            common_p0 = overall_stats["mean"]

            suggestion_lines = []
            suggestion_lines.append("V48 COMMON AZ-MEAN PEEQ OFFSET GUIDANCE")
            suggestion_lines.append("Source job/frame: {0}, {1}/{2}, t={3:.8e}".format(job, step_name, frame_index, frame_time_value))
            suggestion_lines.append("")
            suggestion_lines.append("Policy: one arithmetic-mean AZ PEEQ0 is shared by bonded cell-wall/cuticle.")
            suggestion_lines.append("Zero-valued AZ PEEQ points are included in the arithmetic mean.")
            suggestion_lines.append("PEEQ0_common = {0}".format(fmt(common_p0)))
            suggestion_lines.append("Definition: sigma_new(DeltaPEEQ) = sigma_floor + sigma_original(PEEQ0_common + DeltaPEEQ) - sigma_original(PEEQ0_common)")
            suggestion_lines.append("Do NOT also apply *Initial Conditions, type=HARDENING when using these shifted tables.")
            suggestion_lines.append("")
            for mat in sorted(peeq_by_material.keys()):
                st = material_stats[mat]
                suggestion_lines.append("MATERIAL: " + mat)
                suggestion_lines.append("  material PEEQ statistics for reference: n={0}, mean={1}, median={2}, P90={3}, max={4}".format(
                    st["n"], fmt(st["mean"]), fmt(st["median"]), fmt(st["p90"]), fmt(st["max"])))
                table = plastic_tables.get(mat)
                if table and common_p0 is not None:
                    sig0, slope0 = interpolate_table(table, common_p0)
                    suggestion_lines.append("  COMMON AZ MEAN used: PEEQ0={0:.8e}, current yield={1:.8e}, local slope={2:.8e}".format(common_p0, sig0, slope0))
                    suggestion_lines.append("  Suggested incremental stress-offset table for the SAME original material name (DeltaPEEQ axis):")
                    for sig, pe in shifted_table(table, common_p0):
                        suggestion_lines.append("    {0:.12e}, {1:.12e}".format(sig, pe))
                else:
                    suggestion_lines.append("  No *Plastic table was found for this material in " + inp_path)
                suggestion_lines.append("")
            write_text("V48_SUGGESTED_PLASTIC_TABLES.txt", "\n".join(suggestion_lines) + "\n")

            # Complete surface metadata if 31b state did not provide it.
            surface_group = state.get("surface_group", {})
            surface_length_set = dict(surface_length_state)
            rx = re.compile(AZ_PRESSURE_REGEX, re.I)
            for surf in controlled:
                if surf not in surface_group:
                    if rx.match(surf):
                        surface_group[surf] = "AZ_%02d" % int(rx.match(surf).group(1))
                    elif norm(surf) == norm("PEDI_p_surface_01"):
                        surface_group[surf] = "PEDI_01"
                    elif norm(surf) == norm("PEDI_p_surface_02"):
                        surface_group[surf] = "PEDI_02"
                    else:
                        surface_group[surf] = "TOP"
                if surf not in surface_length_set:
                    if rx.match(surf):
                        surface_length_set[surf] = local_az_length_set_for_surface(surf)
                    else:
                        surface_length_set[surf] = group_set[surface_group[surf]]

            accepted_group_lambda = {}
            accepted_equivalent_lambda = {}
            inherited_lambda_floor = state.get("group_lambda", {}) or {}
            target_lambda = float(state.get("target_lambda", 1.0))
            length_lookup = dict((norm(r["set_name"]), r) for r in length_rows)
            control_groups = sorted(set(surface_group.get(surf) for surf in controlled if surface_group.get(surf)))
            for group in control_groups:
                values = []
                for surf in controlled:
                    if surface_group.get(surf) != group:
                        continue
                    aset = surface_length_set.get(surf, _canonical_length_set(group))
                    row = length_lookup.get(norm(aset))
                    if row is None:
                        raise RuntimeError("No accepted-frame length row for %s -> %s" % (surf, aset))
                    pref = abs(float(p_ref.get(surf, 0.0)))
                    if pref <= 0.0:
                        continue
                    feedback = pressure_feedback_factor(group, float(row["L0"]), float(row["L"]))
                    values.append(float(accepted_total.get(surf, 0.0)) /
                                  max(pref * feedback, 1.0e-30))
                equivalent = percentile(values, 0.50) if values else 0.0
                floor_value = float(inherited_lambda_floor.get(group, inherited_lambda_floor.get('AZ', 0.0) if str(group).upper().startswith('AZ_') else 0.0))
                accepted_equivalent_lambda[group] = equivalent
                # V87 promotion is an explicit serial-controller decision made from
                # a converged final ODB frame.  This handoff report never performs a
                # second promotion from its diagnostic recomputation; it preserves
                # the already accepted lambda carried by the controller state.
                accepted_group_lambda[group] = min(
                    target_lambda, max(0.0, floor_value))

            handoff = {
                "format": "V48_MANUAL_REMESH_HANDOFF_1",
                "source_failed_job": job,
                "source_input": os.path.abspath(inp_path),
                "source_odb": os.path.abspath(odb_path),
                "source_step": step_name,
                "source_frame_index": frame_index,
                "source_frame_time": frame_time_value,
                "source_step_time_period": step_time_period_value,
                "accepted_load_factor": factor,
                "state_source": l0_source,
                "target_instance": _V58_REPORT_TARGET_INSTANCE,
                "original_L0_by_set": dict((r["set_name"], r["L0"]) for r in length_rows),
                "base_length_by_set": base_length_by_set,
                "p_ref_by_surface": p_ref,
                "base_pressure_by_surface": new_base,
                "physical_total_by_surface": accepted_total,
                "embedded_pressure_history_by_surface": accepted_total,
                "group_lambda": accepted_group_lambda,
                "accepted_equivalent_lambda_by_control": accepted_equivalent_lambda,
                "inherited_lambda_floor_by_control": inherited_lambda_floor,
                "lambda_handoff_rule": "V82 command lambda only: min(target,max(0,inherited_command)); equivalent lambda is diagnostic and never promoted",
                "v82_controller_state": state.get("v82_controller_state", {}),
                "previous_base_pressure_by_surface": state.get("base_pressure_by_surface", {}),
                "nonnegative_applied_pressure_only": True,
                "embedded_Pbase_memory_used_for_increment": True,
                "surface_group": surface_group,
                "surface_length_set": surface_length_set,
                "az_peeq_overall_stats": overall_stats,
                "az_peeq_by_material_stats": material_stats,
                "diagnostic_peeq_source": (diagnostic_source['provenance'] if diagnostic_source else None),
                "notes": [
                    "The deformed source frame is intended to become the new stress-free remeshed base geometry.",
                    "The companion V68 runner preserves inherited group lambda across remeshing.",
                    "The remeshed geometry is stress-free and associated with accepted Pbase history; Abaqus applies only nonnegative Papplied.",
                    "At failure the next Pbase memory is old Pbase memory plus accepted load factor times the failed Papplied endpoint.",
                    "Material and thickness edits are manual; this JSON does not modify them.",
                ],
            }
            if policy_config.get('diagnostic_element_history_enabled', False):
                accepted_history = diagnostic_source.get('accepted_element_history') if diagnostic_source else None
                if not accepted_history:
                    raise RuntimeError('Accepted report has no paired element history')
                handoff['v82_controller_state'] = dict(handoff['v82_controller_state'])
                handoff['v82_controller_state']['diagnostic_element_history'] = accepted_history
            with open("V48_HANDOFF.json", "w") as f:
                json.dump(handoff, f, indent=2, sort_keys=True, ensure_ascii=True)

            summary = []
            summary.append("V48 FAILED-STATE REPORT")
            summary.append("Source job/frame : {0}, {1}/{2}, t={3:.8e}".format(job, step_name, frame_index, frame_time_value))
            summary.append("Accepted factor  : {0:.8e} ({1})".format(factor, step_amp))
            summary.append("State source     : " + l0_source)
            summary.append("")
            summary.append("GROUP LENGTHS")
            for r in length_rows:
                summary.append("  {0:<8s} L0={1:.8e}, L={2:.8e}, L/L0={3:.8e}, eng={4:+.6e}, log={5:+.6e}, t/t0={6:.8e}".format(
                    r["group"], r["L0"], r["L"], r["L_over_L0"], r["engineering_strain"], r["log_strain"], r["biaxial_thickness_scale"]))
            summary.append("")
            summary.append("AZ DIAGNOSTIC-ONLY PEEQ STATISTICS; MAIN RESPONSE/GEOMETRY UNCHANGED" if diagnostic_source else
                           "AZ ACTUAL PEEQ STATISTICS (LEGACY DIAGNOSTIC; V81 LOCAL POLICY BELOW USES EACH AZ_LOCAL_XX INDEPENDENTLY)")
            summary.append("  overall: n={0}, mean={1}, median={2}, P90={3}, max={4}".format(
                overall_stats["n"], fmt(overall_stats["mean"]), fmt(overall_stats["median"]), fmt(overall_stats["p90"]), fmt(overall_stats["max"])))
            for mat in sorted(material_stats.keys()):
                st = material_stats[mat]
                summary.append("  {0}: n={1}, mean={2}, median={3}, P90={4}, max={5}".format(
                    mat, st["n"], fmt(st["mean"]), fmt(st["median"]), fmt(st["p90"]), fmt(st["max"])))
            summary.append("")
            summary.append("PRESSURE HANDOFF")
            previous_base_map = state.get("base_pressure_by_surface", {}) or {}
            for surf in sorted(new_base.keys()):
                previous_base = 0.0
                for key, value in previous_base_map.items():
                    if norm(key) == norm(surf):
                        previous_base = max(0.0, float(value))
                        break
                endpoint = max(0.0, float(ds[surf]["value"]))
                summary.append("  {0:<26s} previous_base={1:.8e}, endpoint_delta={2:.8e}, accepted_factor={3:.8e}, new_base={4:.8e}".format(
                    surf, previous_base, endpoint, factor, new_base[surf]))
            summary.append("")
            summary.append("Files:")
            summary.append("  V48_HANDOFF.json")
            summary.append("  V48_GROUP_LENGTH_LAST_CONVERGED.csv")
            summary.append("  V48_AZ_PEEQ_LAST_CONVERGED.csv")
            summary.append("  V48_SUGGESTED_PLASTIC_TABLES.txt")
            write_text("V48_FAILED_STATE_SUMMARY.txt", "\n".join(summary) + "\n")
            print("\n".join(summary))
        finally:
            if odb is not None:
                safe_close_odb(odb)


    if __name__ == "__main__":
        try:
            main()
        except Exception:
            text = traceback.format_exc()
            try:
                write_text("V48_REPORT_ERROR.txt", text)
            except Exception:
                pass
            print(text)
            sys.exit(1)

    _result = _Namespace()
    for _name, _value in locals().items():
        if not _name.startswith('_result'):
            setattr(_result, _name, _value)
    return _result

REPORT_CORE = _build_report_core()

def _build_extract_31():
    """
    az_open_boundary_length_batch_from_odb_field_only_win_v31.py

    Run with Abaqus Python only:
        abaqus python az_open_boundary_length_batch_from_odb_field_only_win_v31.py <odb> <set_list_txt> <csv_out>

    Field-only batch OPEN-boundary-length extractor.
    - Reads many sets in one ODB open.
    - Does NOT use history output.
    - For each set, computes first-frame and last-frame open polyline length.
    - Does NOT connect the last node back to the first node.
    - Intended for sets such as AZ_L_sur_01, PEDI_L_sur_01, top_L_sur that represent
      one active/open boundary curve rather than a closed chamber perimeter.
    - If an Elset is available, the node order is taken from element connectivity.
      Open paths with two endpoints are supported. Closed loops are also supported,
      but length is still evaluated as the ordered element path without an artificial
      extra closing segment.
    - If connectivity ordering fails, it falls back to angle sorting and reports this
      in the ordering column.

    CSV columns:
        set_name,first_area,last_area,area_ratio,
        first_boundary_length,last_boundary_length,boundary_length_ratio,
        centroid_x_last,centroid_y_last,ordering,source

    Note: area columns are placeholders for compatibility with the runner. Feedback
    uses first_boundary_length and last_boundary_length.

    V83.5 also exposes measure_boundary_lengths(inp_path).  That function measures
    the one immutable L0 map directly from PREPARED_SOURCE_Job-3.inp, without an
    ODB or a solved frame.  It includes AZ_L_sur_TOTAL for downstream
    strain/thickness bookkeeping in addition to the 18 feedback length sets.
    """

    import imp
    import os
    import sys
    import math

    try:
        from odbAccess import openOdb
    except Exception as e:
        # The reusable INP measurement API intentionally works without Abaqus.
        # Only the legacy ODB command-line entry point requires odbAccess.
        openOdb = None
        _ODB_IMPORT_ERROR = e
    else:
        _ODB_IMPORT_ERROR = None


    IMMUTABLE_L0_SET_NAMES = (
        ['AZ_L_sur_%02d' % i for i in range(1, 16)] +
        ['PEDI_L_sur_01', 'PEDI_L_sur_02', 'top_L_sur', 'AZ_L_sur_TOTAL']
    )
    INP_LENGTH_MODULE = 'v60_inp_assembly_elset_total_wire_length.py'


    def _load_inp_length_module():
        return INP_LENGTH

    def measure_boundary_lengths(inp_path):
        """Return the immutable L0-by-set map measured directly from an INP.

        No ODB is opened.  The exact Assembly-level Elsets are measured with the
        package's established unique two-node wire-edge geometry rule.
        """
        source = os.path.abspath(inp_path)
        if not os.path.isfile(source):
            raise RuntimeError('Immutable L0 source input was not found: ' + source)
        module = _load_inp_length_module()
        lengths, details = module.measure_open_boundary_lengths(
            source, list(IMMUTABLE_L0_SET_NAMES))
        missing = [name for name in IMMUTABLE_L0_SET_NAMES if name not in lengths]
        if missing:
            raise RuntimeError(
                'Immutable L0 measurement is missing required sets: ' + str(missing))
        return dict((name, float(lengths[name]))
                    for name in IMMUTABLE_L0_SET_NAMES)


    def norm_key(s):
        return str(s).upper()


    def get_set_region(assembly, set_name, element=True):
        key = norm_key(set_name)
        if element:
            if key in assembly.elementSets:
                return assembly.elementSets[key]
            for iname, inst in assembly.instances.items():
                if key in inst.elementSets:
                    return inst.elementSets[key]
        else:
            if key in assembly.nodeSets:
                return assembly.nodeSets[key]
            for iname, inst in assembly.instances.items():
                if key in inst.nodeSets:
                    return inst.nodeSets[key]
        return None


    def _unique_edges_from_elset(assembly, set_name):
        elem_region = get_set_region(assembly, set_name, element=True)
        if elem_region is None:
            return None
        edges = []
        seen = {}
        for elem_array in elem_region.elements:
            for elem in elem_array:
                conn = list(elem.connectivity)
                if len(conn) >= 2:
                    a = int(conn[0]); b = int(conn[1])
                    # Keep duplicates out, but preserve orientation as first seen.
                    key = (a, b) if a <= b else (b, a)
                    if key not in seen:
                        seen[key] = True
                        edges.append((a, b))
        if not edges:
            return None
        return edges


    def order_path_from_edges(edges):
        """Order a single open path or closed loop from 2-node edge connectivity.

        For open paths: exactly two nodes have degree 1 and all others degree 2.
        For closed loops: all nodes have degree 2.
        Branches / multiple components raise an error.
        """
        adjacency = {}
        for a, b in edges:
            adjacency.setdefault(a, []).append(b)
            adjacency.setdefault(b, []).append(a)

        deg1 = [k for k, v in adjacency.items() if len(v) == 1]
        bad = [k for k, v in adjacency.items() if len(v) not in (1, 2)]
        if bad:
            raise RuntimeError("Open boundary set has branch/duplicate nodes. Degree not 1 or 2: " + str(bad[:30]))

        if len(deg1) == 2:
            start = deg1[0]
            is_closed = False
        elif len(deg1) == 0:
            # Closed loop. Still do not add artificial closure later because the
            # element connectivity already contains all loop edges.
            start = edges[0][0]
            is_closed = True
        else:
            raise RuntimeError("Expected an open path with 2 endpoints or a closed loop. Endpoint nodes: " + str(deg1[:30]))

        ordered = []
        prev = None
        cur = start
        max_steps = len(adjacency) + 5
        for _ in range(max_steps):
            ordered.append(cur)
            nbrs = adjacency[cur]
            candidates = [n for n in nbrs if n != prev]
            if not candidates:
                break
            nxt = candidates[0]
            prev, cur = cur, nxt
            if is_closed and cur == start:
                break

        if is_closed:
            if cur != start:
                raise RuntimeError("Could not close loop from element connectivity.")
            if len(ordered) != len(adjacency):
                raise RuntimeError("Closed-loop ordering visited {0} nodes but expected {1}.".format(len(ordered), len(adjacency)))
            return ordered, True
        else:
            # For open path, we should end at the other endpoint and visit all nodes.
            if len(ordered) != len(adjacency):
                raise RuntimeError("Open-path ordering visited {0} nodes but expected {1}.".format(len(ordered), len(adjacency)))
            if ordered[-1] not in deg1:
                raise RuntimeError("Open-path ordering did not end at an endpoint.")
            return ordered, False


    def get_labels_from_elset_connectivity(assembly, set_name):
        edges = _unique_edges_from_elset(assembly, set_name)
        if edges is None:
            return None, False
        return order_path_from_edges(edges)


    def get_labels_from_region_nodes(assembly, set_name):
        labels = []
        node_region = get_set_region(assembly, set_name, element=False)
        if node_region is not None:
            for node_array in node_region.nodes:
                for node in node_array:
                    labels.append(int(node.label))
            if labels:
                return labels
        elem_region = get_set_region(assembly, set_name, element=True)
        if elem_region is not None:
            seen = {}
            for elem_array in elem_region.elements:
                for elem in elem_array:
                    for lab in elem.connectivity:
                        seen[int(lab)] = True
            labels = sorted(seen.keys())
            if labels:
                return labels
        return None


    def build_base_coords(assembly, labels, set_name):
        node_region = get_set_region(assembly, set_name, element=False)
        base = {}
        if node_region is not None:
            for node_array in node_region.nodes:
                for node in node_array:
                    lab = int(node.label)
                    if lab in labels:
                        base[lab] = node.coordinates
        if len(base) >= len(labels):
            return base
        want = dict((int(l), True) for l in labels)
        for iname, inst in assembly.instances.items():
            for node in inst.nodes:
                lab = int(node.label)
                if lab in want and lab not in base:
                    base[lab] = node.coordinates
        missing = [lab for lab in labels if lab not in base]
        if missing:
            raise RuntimeError("Could not find base coordinates for nodes: " + str(missing[:20]))
        return base


    def frame_coord_map(frame, assembly, set_name, labels, base_coords):
        node_region = get_set_region(assembly, set_name, element=False)
        coord_by_node = {}
        u_by_node = {}
        if node_region is not None and "COORD" in frame.fieldOutputs:
            try:
                cf = frame.fieldOutputs["COORD"].getSubset(region=node_region)
                for v in cf.values:
                    coord_by_node[int(v.nodeLabel)] = v.data
            except Exception:
                pass
        if node_region is not None and "U" in frame.fieldOutputs:
            try:
                uf = frame.fieldOutputs["U"].getSubset(region=node_region)
                for v in uf.values:
                    u_by_node[int(v.nodeLabel)] = v.data
            except Exception:
                pass
        want = dict((int(l), True) for l in labels)
        if "COORD" in frame.fieldOutputs and len(coord_by_node) < len(labels):
            for v in frame.fieldOutputs["COORD"].values:
                lab = int(v.nodeLabel)
                if lab in want:
                    coord_by_node[lab] = v.data
        if "U" in frame.fieldOutputs and len(u_by_node) < len(labels):
            for v in frame.fieldOutputs["U"].values:
                lab = int(v.nodeLabel)
                if lab in want:
                    u_by_node[lab] = v.data
        cmap = {}
        for lab in labels:
            if lab in coord_by_node:
                c = coord_by_node[lab]
                cmap[lab] = (c[0], c[1])
            else:
                b = base_coords[lab]
                u = u_by_node.get(lab, None)
                if u is None:
                    cmap[lab] = (b[0], b[1])
                else:
                    cmap[lab] = (b[0] + u[0], b[1] + u[1])
        return cmap


    def sort_labels_by_angle(labels, coord_map):
        pts = []
        for lab in labels:
            x, y = coord_map[lab]
            pts.append((x, y, lab))
        cx = sum([p[0] for p in pts]) / float(len(pts))
        cy = sum([p[1] for p in pts]) / float(len(pts))
        pts.sort(key=lambda p: math.atan2(p[1]-cy, p[0]-cx))
        return [p[2] for p in pts]


    def centroid(points):
        n = len(points)
        if n == 0:
            return 0.0, 0.0
        return sum([p[0] for p in points]) / float(n), sum([p[1] for p in points]) / float(n)


    def polyline_length(points, closed=False):
        n = len(points)
        if n < 2:
            raise RuntimeError("Need at least 2 points for boundary length.")
        length = 0.0
        last = n if closed else n - 1
        for i in range(last):
            x1, y1 = points[i]
            x2, y2 = points[(i+1) % n]
            dx = x2 - x1
            dy = y2 - y1
            length += math.sqrt(dx*dx + dy*dy)
        return length


    def find_first_last_usable_frames(odb):
        frames = []
        for step_name in list(odb.steps.keys()):
            step = odb.steps[step_name]
            for iframe, frame in enumerate(step.frames):
                if "U" in frame.fieldOutputs or "COORD" in frame.fieldOutputs:
                    frames.append((step_name, iframe, frame))
        if not frames:
            raise RuntimeError("No usable field frame with U or COORD found in ODB.")
        return frames[0], frames[-1]


    def compute_length_for_set(odb, set_name, first_frame_tuple, last_frame_tuple):
        assembly = odb.rootAssembly
        ordering = "angle_open"
        ordered_labels = None
        closed_by_conn = False
        try:
            ordered_labels, closed_by_conn = get_labels_from_elset_connectivity(assembly, set_name)
            if closed_by_conn:
                ordering = "elset_connectivity_closed"
            else:
                ordering = "elset_connectivity_open"
        except Exception as e:
            print("WARNING: elset connectivity ordering failed for {0}: {1}".format(set_name, str(e)))
            print("         Falling back to node angle sorting. For open boundaries, connectivity ordering is preferred.")
        labels = get_labels_from_region_nodes(assembly, set_name)
        if labels is None:
            raise RuntimeError("Could not find Nset or Elset named " + set_name)
        base_coords = build_base_coords(assembly, labels, set_name)

        # First frame
        step0, iframe0, frame0 = first_frame_tuple
        cmap0 = frame_coord_map(frame0, assembly, set_name, labels, base_coords)
        if ordered_labels is None:
            ordered0 = sort_labels_by_angle(labels, cmap0)
            closed0 = False
        else:
            ordered0 = ordered_labels
            closed0 = closed_by_conn
        pts0 = [cmap0[lab] for lab in ordered0]
        L0 = polyline_length(pts0, closed=closed0)

        # Last frame. Keep connectivity order fixed; angle fallback is re-sorted in current geometry.
        step1, iframe1, frame1 = last_frame_tuple
        cmap1 = frame_coord_map(frame1, assembly, set_name, labels, base_coords)
        if ordered_labels is None:
            ordered1 = sort_labels_by_angle(labels, cmap1)
            closed1 = False
        else:
            ordered1 = ordered_labels
            closed1 = closed_by_conn
        pts1 = [cmap1[lab] for lab in ordered1]
        L1 = polyline_length(pts1, closed=closed1)
        cx, cy = centroid(pts1)
        return L0, L1, cx, cy, ordering, len(ordered1), closed1


    def read_set_list(path):
        out = []
        with open(path, "r") as f:
            for line in f:
                s = line.strip()
                if s and not s.startswith("#"):
                    out.append(s)
        return out


    def main():
        if len(sys.argv) < 4:
            print("Usage:")
            print("  abaqus python az_open_boundary_length_batch_from_odb_field_only_win_v31.py <odb> <set_list_txt> <csv_out>")
            sys.exit(1)
        if openOdb is None:
            print("ERROR: The ODB command-line mode must be run with Abaqus Python.")
            print("Original error:", str(_ODB_IMPORT_ERROR))
            sys.exit(1)
        odb_path = sys.argv[1]
        set_list_txt = sys.argv[2]
        csv_out = sys.argv[3]
        set_names = read_set_list(set_list_txt)
        if not set_names:
            raise RuntimeError("No set names found in " + set_list_txt)

        odb = openOdb(odb_path, readOnly=True)
        try:
            first_frame_tuple, last_frame_tuple = find_first_last_usable_frames(odb)
            rows = []
            for set_name in set_names:
                print("Computing open boundary length for", set_name)
                L0, L1, cx, cy, ordering, n_nodes, closed = compute_length_for_set(odb, set_name, first_frame_tuple, last_frame_tuple)
                # area columns are placeholders for compatibility with existing runner.
                rows.append((set_name, 0.0, 0.0, 1.0, L0, L1, L1/max(L0, 1.0e-30), cx, cy, ordering, "field", n_nodes, closed))
        finally:
            odb.close()

        with open(csv_out, "w") as f:
            f.write("set_name,first_area,last_area,area_ratio,first_boundary_length,last_boundary_length,boundary_length_ratio,centroid_x_last,centroid_y_last,ordering,source,n_nodes,closed_path\n")
            for r in rows:
                f.write("{0},{1:.16e},{2:.16e},{3:.16e},{4:.16e},{5:.16e},{6:.16e},{7:.16e},{8:.16e},{9},{10},{11},{12}\n".format(*r))

        print("Wrote:", csv_out)
        print("Processed sets:", len(rows))


    if __name__ == "__main__":
        main()

    _result = _Namespace()
    for _name, _value in locals().items():
        if not _name.startswith('_result'):
            setattr(_result, _name, _value)
    return _result

EXTRACT_31 = _build_extract_31()

def _build_extract_60():
    """V60 exact Assembly-Elset total-wire-length ODB extractor.

    Run with Abaqus Python:
        abaqus python az_assembly_elset_total_wire_length_batch_from_odb_win_v60.py <odb> <set_list_txt> <csv_out>

    For every exact set name supplied by the runner:
    - require the set to exist as rootAssembly.elementSets[SET_NAME];
    - use every unique two-node wire element in that Assembly-level Elset;
    - calculate total set length as the sum of the actual element-edge lengths;
    - allow disconnected components and sum them;
    - never connect components by angle sorting;
    - never invent, alias, or rename a set.

    The CSV layout remains compatible with the continuation runner.
    """

    import sys
    import math

    try:
        from odbAccess import openOdb
    except Exception as e:
        print("ERROR: This script must be run with Abaqus Python, not normal Python.")
        print("Original error:", str(e))
        sys.exit(1)


    def norm_key(s):
        return str(s).upper()


    def get_set_region(assembly, set_name, element=True):
        key = norm_key(set_name)
        if element:
            if key in assembly.elementSets:
                return assembly.elementSets[key]
            for iname, inst in assembly.instances.items():
                if key in inst.elementSets:
                    return inst.elementSets[key]
        else:
            if key in assembly.nodeSets:
                return assembly.nodeSets[key]
            for iname, inst in assembly.instances.items():
                if key in inst.nodeSets:
                    return inst.nodeSets[key]
        return None


    def _unique_edges_from_elset(assembly, set_name):
        key = norm_key(set_name)
        if key not in assembly.elementSets:
            raise RuntimeError(
                "Exact Assembly-level Elset not found in ODB rootAssembly: " + str(set_name))
        elem_region = assembly.elementSets[key]
        edges = []
        seen = {}
        for elem_array in elem_region.elements:
            for elem in elem_array:
                conn = list(elem.connectivity)
                if len(conn) >= 2:
                    a = int(conn[0]); b = int(conn[1])
                    edge_key = (a, b) if a <= b else (b, a)
                    if edge_key not in seen:
                        seen[edge_key] = True
                        edges.append((a, b))
        if not edges:
            raise RuntimeError("No unique two-node wire edges found in Assembly Elset " + str(set_name))
        return edges


    def order_path_from_edges(edges):
        """Order a single open path or closed loop from 2-node edge connectivity.

        For open paths: exactly two nodes have degree 1 and all others degree 2.
        For closed loops: all nodes have degree 2.
        Branches / multiple components raise an error.
        """
        adjacency = {}
        for a, b in edges:
            adjacency.setdefault(a, []).append(b)
            adjacency.setdefault(b, []).append(a)

        deg1 = [k for k, v in adjacency.items() if len(v) == 1]
        bad = [k for k, v in adjacency.items() if len(v) not in (1, 2)]
        if bad:
            raise RuntimeError("Open boundary set has branch/duplicate nodes. Degree not 1 or 2: " + str(bad[:30]))

        if len(deg1) == 2:
            start = deg1[0]
            is_closed = False
        elif len(deg1) == 0:
            # Closed loop. Still do not add artificial closure later because the
            # element connectivity already contains all loop edges.
            start = edges[0][0]
            is_closed = True
        else:
            raise RuntimeError("Expected an open path with 2 endpoints or a closed loop. Endpoint nodes: " + str(deg1[:30]))

        ordered = []
        prev = None
        cur = start
        max_steps = len(adjacency) + 5
        for _ in range(max_steps):
            ordered.append(cur)
            nbrs = adjacency[cur]
            candidates = [n for n in nbrs if n != prev]
            if not candidates:
                break
            nxt = candidates[0]
            prev, cur = cur, nxt
            if is_closed and cur == start:
                break

        if is_closed:
            if cur != start:
                raise RuntimeError("Could not close loop from element connectivity.")
            if len(ordered) != len(adjacency):
                raise RuntimeError("Closed-loop ordering visited {0} nodes but expected {1}.".format(len(ordered), len(adjacency)))
            return ordered, True
        else:
            # For open path, we should end at the other endpoint and visit all nodes.
            if len(ordered) != len(adjacency):
                raise RuntimeError("Open-path ordering visited {0} nodes but expected {1}.".format(len(ordered), len(adjacency)))
            if ordered[-1] not in deg1:
                raise RuntimeError("Open-path ordering did not end at an endpoint.")
            return ordered, False


    def get_labels_from_elset_connectivity(assembly, set_name):
        edges = _unique_edges_from_elset(assembly, set_name)
        if edges is None:
            return None, False
        return order_path_from_edges(edges)


    def get_labels_from_region_nodes(assembly, set_name):
        labels = []
        node_region = get_set_region(assembly, set_name, element=False)
        if node_region is not None:
            for node_array in node_region.nodes:
                for node in node_array:
                    labels.append(int(node.label))
            if labels:
                return labels
        elem_region = get_set_region(assembly, set_name, element=True)
        if elem_region is not None:
            seen = {}
            for elem_array in elem_region.elements:
                for elem in elem_array:
                    for lab in elem.connectivity:
                        seen[int(lab)] = True
            labels = sorted(seen.keys())
            if labels:
                return labels
        return None


    def build_base_coords(assembly, labels, set_name):
        node_region = get_set_region(assembly, set_name, element=False)
        base = {}
        if node_region is not None:
            for node_array in node_region.nodes:
                for node in node_array:
                    lab = int(node.label)
                    if lab in labels:
                        base[lab] = node.coordinates
        if len(base) >= len(labels):
            return base
        want = dict((int(l), True) for l in labels)
        for iname, inst in assembly.instances.items():
            for node in inst.nodes:
                lab = int(node.label)
                if lab in want and lab not in base:
                    base[lab] = node.coordinates
        missing = [lab for lab in labels if lab not in base]
        if missing:
            raise RuntimeError("Could not find base coordinates for nodes: " + str(missing[:20]))
        return base


    def frame_coord_map(frame, assembly, set_name, labels, base_coords):
        node_region = get_set_region(assembly, set_name, element=False)
        coord_by_node = {}
        u_by_node = {}
        if node_region is not None and "COORD" in frame.fieldOutputs:
            try:
                cf = frame.fieldOutputs["COORD"].getSubset(region=node_region)
                for v in cf.values:
                    coord_by_node[int(v.nodeLabel)] = v.data
            except Exception:
                pass
        if node_region is not None and "U" in frame.fieldOutputs:
            try:
                uf = frame.fieldOutputs["U"].getSubset(region=node_region)
                for v in uf.values:
                    u_by_node[int(v.nodeLabel)] = v.data
            except Exception:
                pass
        want = dict((int(l), True) for l in labels)
        if "COORD" in frame.fieldOutputs and len(coord_by_node) < len(labels):
            for v in frame.fieldOutputs["COORD"].values:
                lab = int(v.nodeLabel)
                if lab in want:
                    coord_by_node[lab] = v.data
        if "U" in frame.fieldOutputs and len(u_by_node) < len(labels):
            for v in frame.fieldOutputs["U"].values:
                lab = int(v.nodeLabel)
                if lab in want:
                    u_by_node[lab] = v.data
        cmap = {}
        for lab in labels:
            if lab in coord_by_node:
                c = coord_by_node[lab]
                cmap[lab] = (c[0], c[1])
            else:
                b = base_coords[lab]
                u = u_by_node.get(lab, None)
                if u is None:
                    cmap[lab] = (b[0], b[1])
                else:
                    cmap[lab] = (b[0] + u[0], b[1] + u[1])
        return cmap


    def sort_labels_by_angle(labels, coord_map):
        pts = []
        for lab in labels:
            x, y = coord_map[lab]
            pts.append((x, y, lab))
        cx = sum([p[0] for p in pts]) / float(len(pts))
        cy = sum([p[1] for p in pts]) / float(len(pts))
        pts.sort(key=lambda p: math.atan2(p[1]-cy, p[0]-cx))
        return [p[2] for p in pts]


    def centroid(points):
        n = len(points)
        if n == 0:
            return 0.0, 0.0
        return sum([p[0] for p in points]) / float(n), sum([p[1] for p in points]) / float(n)


    def polyline_length(points, closed=False):
        n = len(points)
        if n < 2:
            raise RuntimeError("Need at least 2 points for boundary length.")
        length = 0.0
        last = n if closed else n - 1
        for i in range(last):
            x1, y1 = points[i]
            x2, y2 = points[(i+1) % n]
            dx = x2 - x1
            dy = y2 - y1
            length += math.sqrt(dx*dx + dy*dy)
        return length


    def find_first_last_usable_frames(odb):
        frames = []
        for step_name in list(odb.steps.keys()):
            step = odb.steps[step_name]
            for iframe, frame in enumerate(step.frames):
                if "U" in frame.fieldOutputs or "COORD" in frame.fieldOutputs:
                    frames.append((step_name, iframe, frame))
        if not frames:
            raise RuntimeError("No usable field frame with U or COORD found in ODB.")
        return frames[0], frames[-1]


    def _edge_sum(edges, coord_map):
        total = 0.0
        for a, b in edges:
            x1, y1 = coord_map[int(a)]
            x2, y2 = coord_map[int(b)]
            dx = x2 - x1
            dy = y2 - y1
            total += math.sqrt(dx * dx + dy * dy)
        return total


    def _component_count(edges):
        node_to_edges = {}
        for i, (a, b) in enumerate(edges):
            node_to_edges.setdefault(int(a), []).append(i)
            node_to_edges.setdefault(int(b), []).append(i)
        unseen = dict((i, True) for i in range(len(edges)))
        count = 0
        while unseen:
            count += 1
            start = next(iter(unseen))
            stack = [start]
            while stack:
                ei = stack.pop()
                if ei not in unseen:
                    continue
                del unseen[ei]
                a, b = edges[ei]
                stack.extend(node_to_edges.get(int(a), []))
                stack.extend(node_to_edges.get(int(b), []))
        return count


    def compute_length_for_set(odb, set_name, first_frame_tuple, last_frame_tuple):
        assembly = odb.rootAssembly
        edges = _unique_edges_from_elset(assembly, set_name)
        labels = []
        seen = {}
        for a, b in edges:
            for lab in (int(a), int(b)):
                if lab not in seen:
                    seen[lab] = True
                    labels.append(lab)
        base_coords = build_base_coords(assembly, labels, set_name)

        step0, iframe0, frame0 = first_frame_tuple
        cmap0 = frame_coord_map(frame0, assembly, set_name, labels, base_coords)
        L0 = _edge_sum(edges, cmap0)

        step1, iframe1, frame1 = last_frame_tuple
        cmap1 = frame_coord_map(frame1, assembly, set_name, labels, base_coords)
        L1 = _edge_sum(edges, cmap1)

        pts1 = [cmap1[lab] for lab in labels]
        cx, cy = centroid(pts1)
        ordering = "assembly_elset_total_wire_length_components_{0}".format(_component_count(edges))
        return L0, L1, cx, cy, ordering, len(labels), False


    def read_set_list(path):
        out = []
        with open(path, "r") as f:
            for line in f:
                s = line.strip()
                if s and not s.startswith("#"):
                    out.append(s)
        return out


    def main():
        if len(sys.argv) < 4:
            print("Usage:")
            print("  abaqus python az_assembly_elset_total_wire_length_batch_from_odb_win_v60.py <odb> <set_list_txt> <csv_out>")
            sys.exit(1)
        odb_path = sys.argv[1]
        set_list_txt = sys.argv[2]
        csv_out = sys.argv[3]
        set_names = read_set_list(set_list_txt)
        if not set_names:
            raise RuntimeError("No set names found in " + set_list_txt)

        odb = openOdb(odb_path, readOnly=True)
        try:
            first_frame_tuple, last_frame_tuple = find_first_last_usable_frames(odb)
            rows = []
            for set_name in set_names:
                print("Computing exact Assembly-Elset total wire length for", set_name)
                L0, L1, cx, cy, ordering, n_nodes, closed = compute_length_for_set(odb, set_name, first_frame_tuple, last_frame_tuple)
                # area columns are placeholders for compatibility with existing runner.
                rows.append((set_name, 0.0, 0.0, 1.0, L0, L1, L1/max(L0, 1.0e-30), cx, cy, ordering, "field", n_nodes, closed))
        finally:
            odb.close()

        with open(csv_out, "w") as f:
            f.write("set_name,first_area,last_area,area_ratio,first_boundary_length,last_boundary_length,boundary_length_ratio,centroid_x_last,centroid_y_last,ordering,source,n_nodes,closed_path\n")
            for r in rows:
                f.write("{0},{1:.16e},{2:.16e},{3:.16e},{4:.16e},{5:.16e},{6:.16e},{7:.16e},{8:.16e},{9},{10},{11},{12}\n".format(*r))

        print("Wrote:", csv_out)
        print("Processed sets:", len(rows))


    if __name__ == "__main__":
        main()

    _result = _Namespace()
    for _name, _value in locals().items():
        if not _name.startswith('_result'):
            setattr(_result, _name, _value)
    return _result

EXTRACT_60 = _build_extract_60()

def _build_apply_thickness():
    import os
    import sys
    import traceback

    read_text = THICKNESS.read_text
    write_text = THICKNESS.write_text
    load_thickness_table = THICKNESS.load_thickness_table
    apply_thickness_table = THICKNESS.apply_thickness_table
    norm = THICKNESS.norm


    def main():
        if len(sys.argv) < 4:
            print('Usage: abaqus python v60_apply_job3_thickness.py input.inp V60_JOB3_BASED_THICKNESS.csv output.inp [strict]')
            return 1
        input_path, table_path, output_path = sys.argv[1:4]
        strict = len(sys.argv) > 4 and str(sys.argv[4]).strip().upper() in ('1', 'TRUE', 'YES', 'STRICT')
        mapping = load_thickness_table(table_path)
        if not mapping:
            if strict:
                raise RuntimeError('Strict thickness update requested but the Job-3 thickness table is empty')
            write_text(output_path, read_text(input_path))
            print('V60 Job-3-based thickness table empty; input copied unchanged')
            return 0

        text, changed = apply_thickness_table(read_text(input_path), mapping)
        matched_counts = {}
        for elset, layer, value in changed:
            key = (norm(elset), int(layer))
            matched_counts[key] = matched_counts.get(key, 0) + 1

        expected = set(mapping.keys())
        matched = set(matched_counts.keys())
        missing = sorted(expected - matched)
        duplicate = sorted([key for key, count in matched_counts.items() if count != 1])
        unexpected = sorted(matched - expected)

        if strict and (missing or duplicate or unexpected or len(changed) != len(mapping)):
            raise RuntimeError(
                'Strict thickness lineage failure: expected_rows=%d changed_rows=%d missing=%s duplicate=%s unexpected=%s' %
                (len(mapping), len(changed), repr(missing), repr(duplicate), repr(unexpected)))

        if strict and not changed:
            raise RuntimeError('No exact Shell Section rows matched the Job-3 thickness table')

        write_text(output_path, text)
        lines = [
            'strict=%s' % strict,
            'expected_rows=%d' % len(mapping),
            'changed_rows=%d' % len(changed),
            'missing=' + repr(missing),
            'duplicate=' + repr(duplicate),
            'unexpected=' + repr(unexpected),
        ]
        for elset, layer, value in changed:
            lines.append('%s layer=%d new_thickness=%.16e' % (elset, layer, value))
        write_text(output_path + '.thickness_audit.txt', '\n'.join(lines) + '\n')
        print('V60 Job-3-based thickness applied:', len(changed), 'rows')
        print('Strict exact-row audit:', 'PASS' if not (missing or duplicate or unexpected) else 'WARNING')
        print('Output:', os.path.abspath(output_path))
        return 0


    if __name__ == '__main__':
        try:
            sys.exit(main() or 0)
        except Exception:
            text = traceback.format_exc()
            print(text)
            try:
                write_text('V60_APPLY_THICKNESS_ERROR.txt', text)
            except Exception:
                pass
            sys.exit(1)

    _result = _Namespace()
    for _name, _value in locals().items():
        if not _name.startswith('_result'):
            setattr(_result, _name, _value)
    return _result

APPLY_THICKNESS = _build_apply_thickness()

def _build_apply_plastic():
    import os, sys, csv, json, traceback, re


    def read_text(path):
        with open(path, 'r') as f:
            return f.read()


    def write_text(path, text):
        with open(path, 'w') as f:
            f.write(text)


    def is_keyword(line):
        s = line.lstrip()
        return s.startswith('*') and not s.startswith('**')


    def parse_attrs(header):
        out = {}
        parts = [x.strip() for x in header.split(',')]
        out['__keyword__'] = parts[0].upper()
        for p in parts[1:]:
            if '=' in p:
                k, v = p.split('=', 1)
                out[k.strip().lower()] = v.strip()
            elif p:
                out[p.lower()] = True
        return out


    POSTYIELD_LINEAR_MODE = 'LOCAL_LINEAR_ELASTIC_AFTER_PEEQ_ONSET'
    GLOBAL_POSTYIELD_LINEAR_MODE = \
        'GLOBAL_LINEAR_ELASTIC_AFTER_ALL_AZ_PEEQ_ONSET'
    SOFT_CONSTITUTIVE_LINEAR = 'LINEAR_ELASTIC'
    SOFT_CONSTITUTIVE_NEO_HOOKEAN = 'NEO_HOOKEAN'


    def norm(value):
        return str(value).strip().upper()


    def load_tables(csv_path, include_metadata=False, allow_empty=False):
        tables = {}
        metadata = {}
        with open(csv_path, 'r') as f:
            for r in csv.DictReader(f):
                mat = r['material_name_preserved']
                tables.setdefault(mat, []).append((float(r['new_yield_stress']), float(r['new_plastic_strain'])))
                meta = metadata.setdefault(mat, {})
                meta['group'] = str(r.get('group', '')).strip()
                meta['source_material'] = str(r.get('source_material', '')).strip()
                if r.get('effective_modulus_E') not in (None, ''):
                    meta['effective_modulus_E'] = float(r['effective_modulus_E'])
        if not tables and not allow_empty:
            raise RuntimeError('No Plastic rows in ' + csv_path)
        for mat in tables:
            rows = sorted(set(tables[mat]), key=lambda x: x[1])
            if not rows or abs(rows[0][1]) > 1e-12 or rows[0][0] <= 0.0:
                raise RuntimeError('Invalid rebased Plastic table for ' + mat)
            tables[mat] = rows
        if include_metadata:
            return tables, metadata
        return tables


    def load_json(path):
        with open(path, 'r') as f:
            return json.load(f)


    def load_transition_policy(csv_path):
        """Return (enabled, ratio, poisson, transitioned_groups, sources).

        The table CSV and V48 handoff are written in the same failed-stage folder.
        Controller memory is authoritative and is OR-ed with the current local
        decision.  LOCAL mode switches each accepted region immediately.  GLOBAL
        mode keeps every AZ elastoplastic until all configured plastic AZ groups
        have latched accepted PEEQ onset, then switches the whole AZ set together.
        """
        folder = os.path.abspath(os.path.dirname(csv_path) or os.getcwd())
        config_path = os.path.join(folder, 'V58_CONFIG.json')
        handoff_path = os.path.join(folder, 'V48_HANDOFF.json')
        if not os.path.isfile(config_path):
            config_path = os.path.join(os.getcwd(), 'V58_CONFIG.json')
        if not os.path.isfile(handoff_path):
            handoff_path = os.path.join(os.getcwd(), 'V48_HANDOFF.json')
        config = load_json(config_path) if os.path.isfile(config_path) else {}
        mode = norm(config.get('postyield_material_mode', ''))
        enabled = mode in (POSTYIELD_LINEAR_MODE,
                           GLOBAL_POSTYIELD_LINEAR_MODE)
        ratio = float(config.get('postyield_linear_elastic_modulus_ratio', 0.3))
        ratio_by_source_material = {}
        for material, value in (config.get(
                'postyield_modulus_ratio_by_source_material', {}) or {}).items():
            material_key = norm(material)
            material_ratio = float(value)
            if not (material_ratio > 0.0 and material_ratio <= 1.0):
                raise RuntimeError(
                    'postyield material-specific modulus ratio must be in (0,1]: ' +
                    str(material))
            ratio_by_source_material[material_key] = material_ratio
        poisson = float(config.get('postyield_linear_elastic_poisson_ratio', 0.49))
        constitutive = norm(config.get(
            'postyield_softened_constitutive_model',
            SOFT_CONSTITUTIVE_LINEAR))
        if enabled and not (ratio > 0.0 and ratio <= 1.0):
            raise RuntimeError('postyield_linear_elastic_modulus_ratio must be in (0,1]')
        if enabled and not (-1.0 < poisson < 0.5):
            raise RuntimeError('postyield_linear_elastic_poisson_ratio must be in (-1,0.5)')
        if enabled and constitutive not in (
                SOFT_CONSTITUTIVE_LINEAR, SOFT_CONSTITUTIVE_NEO_HOOKEAN):
            raise RuntimeError(
                'postyield_softened_constitutive_model must be LINEAR_ELASTIC or NEO_HOOKEAN')
        groups = set()
        started_by_region = {}
        all_ready = False
        plastic_groups = []
        explicit_transition_groups = []
        transition_exempt_groups = []
        if enabled:
            if not os.path.isfile(handoff_path):
                raise RuntimeError('Post-yield linear mode requires V48_HANDOFF.json beside the table CSV')
            handoff = load_json(handoff_path)
            controller = handoff.get('v82_controller_state', {}) or {}
            plastic_groups = list((config.get('v82_serial_controller', {}) or {}).get(
                'plastic_groups', ['AZ_%02d' % index for index in range(1, 16)]))
            plastic_groups = [norm(group) for group in plastic_groups]
            for group, started in (controller.get('plastic_started_by_region', {}) or {}).items():
                started_by_region[norm(group)] = bool(started)
            for group, decision in (handoff.get('v80_local_plastic_state_by_region', {}) or {}).items():
                if bool((decision or {}).get('plastic_started_after', False)):
                    started_by_region[norm(group)] = True
            if mode == POSTYIELD_LINEAR_MODE:
                groups = set(group for group, started in started_by_region.items()
                             if started and group in plastic_groups)
            else:
                all_ready = bool(plastic_groups) and all(
                    bool(started_by_region.get(group, False))
                    for group in plastic_groups)
                transition_requested = bool(controller.get(
                    'global_postyield_transition_requested', False))
                explicit_transition_groups = [
                    norm(group) for group in (controller.get(
                        'global_postyield_transition_groups', []) or [])]
                transition_exempt_groups = [
                    norm(group) for group in (controller.get(
                        'global_postyield_transition_exempt_groups', []) or [])]
                if transition_requested and explicit_transition_groups:
                    invalid = set(explicit_transition_groups).difference(
                        plastic_groups)
                    overlap = set(explicit_transition_groups).intersection(
                        transition_exempt_groups)
                    not_started = set(explicit_transition_groups).difference(
                        group for group, started in started_by_region.items()
                        if started)
                    uncovered = set(plastic_groups).difference(
                        set(explicit_transition_groups).union(
                            transition_exempt_groups))
                    if invalid or overlap or not_started or uncovered:
                        raise RuntimeError(
                            'Invalid explicit global postyield transition policy: '
                            'invalid={0}, overlap={1}, not_started={2}, uncovered={3}'.format(
                                sorted(invalid), sorted(overlap),
                                sorted(not_started), sorted(uncovered)))
                    groups = set(explicit_transition_groups)
                elif all_ready:
                    groups = set(plastic_groups)
        return enabled, ratio, poisson, groups, {
            'config': os.path.abspath(config_path) if os.path.isfile(config_path) else None,
            'handoff': os.path.abspath(handoff_path) if os.path.isfile(handoff_path) else None,
            'mode': mode,
            'plastic_groups': plastic_groups,
            'started_by_region': started_by_region,
            'all_ready': bool(all_ready),
            'explicit_transition_groups': sorted(
                set(explicit_transition_groups)),
            'transition_exempt_groups': sorted(
                set(transition_exempt_groups)),
            'softened_constitutive_model': constitutive,
            'modulus_ratio_by_source_material': ratio_by_source_material,
        }


    def strip_state_initial_conditions(lines):
        out = []
        i = 0
        while i < len(lines):
            if is_keyword(lines[i]):
                a = parse_attrs(lines[i])
                if a['__keyword__'] == '*INITIAL CONDITIONS' and str(a.get('type', '')).upper() in ('HARDENING', 'PLASTIC STRAIN', 'STRESS'):
                    i += 1
                    while i < len(lines) and not is_keyword(lines[i]):
                        i += 1
                    continue
            out.append(lines[i])
            i += 1
        return out


    def _scale_elastic_rows(rows, ratio, reference_modulus=None):
        out = []
        original = []
        softened = []
        numeric = []
        for row in rows:
            st = row.strip()
            if st and not st.startswith('**'):
                parts = [x.strip() for x in row.split(',')]
                try:
                    numeric.append(float(parts[0]))
                except Exception:
                    raise RuntimeError('Could not parse *Elastic modulus row: ' + row)
        if not numeric:
            raise RuntimeError('Post-yield material has an empty *Elastic table')
        current_first = numeric[0]
        desired_first = (float(reference_modulus) * float(ratio)
                         if reference_modulus is not None else
                         current_first * float(ratio))
        if current_first <= 0.0 or desired_first <= 0.0:
            raise RuntimeError('Post-yield Elastic modulus must stay positive')
        # Remeshed inputs can already contain the softened material.  Normalize to
        # the immutable source target instead of multiplying 0.3 repeatedly.
        scale = desired_first / current_first
        for row in rows:
            st = row.strip()
            if not st or st.startswith('**'):
                out.append(row)
                continue
            parts = [x.strip() for x in row.split(',')]
            try:
                modulus = float(parts[0])
            except Exception:
                raise RuntimeError('Could not parse *Elastic modulus row: ' + row)
            new_modulus = modulus * scale
            original.append(modulus)
            softened.append(new_modulus)
            parts[0] = '%.12e' % new_modulus
            out.append(', '.join(parts))
        return out, original, softened, abs(current_first - desired_first) <= max(
            1.0e-12, abs(desired_first) * 1.0e-10)


    def neo_hookean_from_young_poisson(young, poisson):
        """Return Abaqus Neo-Hookean C10,D1 matching small-strain E,nu."""
        young = float(young)
        poisson = float(poisson)
        if young <= 0.0 or not (-1.0 < poisson < 0.5):
            raise RuntimeError('Invalid E,nu for post-yield Neo-Hookean conversion')
        c10 = young / (4.0 * (1.0 + poisson))
        d1 = 6.0 * (1.0 - 2.0 * poisson) / young
        if c10 <= 0.0 or d1 <= 0.0:
            raise RuntimeError('Post-yield Neo-Hookean C10,D1 must stay positive')
        return c10, d1


    def _neo_hookean_rows(reference_modulus, ratio, poisson):
        if reference_modulus is None or float(reference_modulus) <= 0.0:
            raise RuntimeError(
                'Neo-Hookean transition requires immutable effective_modulus_E')
        target_e = float(reference_modulus) * float(ratio)
        c10, d1 = neo_hookean_from_young_poisson(target_e, poisson)
        return target_e, c10, d1


    def replace_tables(inp_text, tables, metadata=None, transitioned_groups=None,
                       soft_ratio=None, soft_poisson=0.49,
                       soft_ratio_by_source_material=None,
                       soft_constitutive_model=SOFT_CONSTITUTIVE_LINEAR,
                       return_transition_audit=False, restore_missing_plastic=False):
        metadata = metadata or {}
        transitioned_groups = set(norm(x) for x in (transitioned_groups or []))
        soft_ratio_by_source_material = dict(
            (norm(material), float(ratio))
            for material, ratio in (soft_ratio_by_source_material or {}).items())
        soft_enabled = soft_ratio is not None or bool(soft_ratio_by_source_material)
        soft_constitutive_model = norm(soft_constitutive_model)
        if soft_constitutive_model not in (
                SOFT_CONSTITUTIVE_LINEAR, SOFT_CONSTITUTIVE_NEO_HOOKEAN):
            raise RuntimeError('Unsupported post-yield softened constitutive model: ' +
                               str(soft_constitutive_model))
        transitioned_materials = set()
        if soft_enabled:
            for material in tables:
                group = norm((metadata.get(material, {}) or {}).get('group', ''))
                if group and group in transitioned_groups:
                    transitioned_materials.add(material)

        def material_soft_ratio(material):
            source_material = norm((metadata.get(material, {}) or {}).get(
                'source_material', ''))
            value = soft_ratio_by_source_material.get(source_material, soft_ratio)
            if value is None:
                raise RuntimeError(
                    'No post-yield modulus ratio for source material: ' +
                    str(source_material))
            value = float(value)
            if not (value > 0.0 and value <= 1.0):
                raise RuntimeError(
                    'Post-yield modulus ratio must be in (0,1] for source material: ' +
                    str(source_material))
            return value
        lines = inp_text.replace('\r\n', '\n').replace('\r', '\n').split('\n')
        lines = strip_state_initial_conditions(lines)
        restore_materials = set()
        if restore_missing_plastic:
            material_db = LOCAL_SECTION.parse_material_database('\n'.join(lines))[0]
            for material in tables:
                if material in transitioned_materials:
                    continue
                meta = metadata.get(material, {}) or {}
                group = norm(meta.get('group', ''))
                match = re.match(r'^V81_AZ(\d{2})_', norm(material))
                if not match or group != 'AZ_' + match.group(1):
                    raise RuntimeError('Diagnostic Plastic restoration requires an exact AZ clone: ' + material)
                record = material_db.get(norm(material))
                if record is not None and not record['has_plastic']:
                    restore_materials.add(material)
        out = []
        current = None
        material_counts = {}
        replacement_counts = dict((m, 0) for m in tables)
        removed_plastic_counts = dict((m, 0) for m in transitioned_materials)
        elastic_replacement_counts = dict((m, 0) for m in transitioned_materials)
        elastic_audit = {}
        i = 0
        while i < len(lines):
            line = lines[i]
            if not is_keyword(line):
                out.append(line)
                i += 1
                continue
            a = parse_attrs(line)
            kw = a['__keyword__']
            j = i + 1
            while j < len(lines) and not is_keyword(lines[j]):
                j += 1
            data = lines[i + 1:j]
            if kw == '*MATERIAL':
                current = a.get('name')
                if current is not None:
                    material_counts[current] = material_counts.get(current, 0) + 1
                out.append(line)
                out.extend(data)
            elif kw == '*ELASTIC' and current in transitioned_materials:
                current_soft_ratio = material_soft_ratio(current)
                reference_e = (metadata.get(current, {}) or {}).get(
                    'effective_modulus_E')
                if soft_constitutive_model == SOFT_CONSTITUTIVE_NEO_HOOKEAN:
                    target_e, c10, d1 = _neo_hookean_rows(
                        reference_e, current_soft_ratio, soft_poisson)
                    out.append('*Hyperelastic, neo hooke')
                    out.append(' %.12e, %.12e' % (c10, d1))
                    old_e = [float(reference_e)]
                    new_e = [target_e]
                    already_soft = False
                else:
                    scaled, old_e, new_e, already_soft = _scale_elastic_rows(
                        data, current_soft_ratio, reference_modulus=reference_e)
                    out.append(line)
                    out.extend(scaled)
                elastic_replacement_counts[current] += 1
                elastic_audit[current] = {
                    'group': (metadata.get(current, {}) or {}).get('group'),
                    'original_modulus_rows': old_e,
                    'soft_modulus_rows': new_e,
                    'ratio': float(current_soft_ratio),
                    'already_soft_before_apply': already_soft,
                    'source_keyword': '*Elastic',
                    'constitutive_model': soft_constitutive_model,
                }
                if soft_constitutive_model == SOFT_CONSTITUTIVE_NEO_HOOKEAN:
                    elastic_audit[current]['neo_hookean_C10'] = c10
                    elastic_audit[current]['neo_hookean_D1'] = d1
            elif kw == '*HYPERELASTIC' and current in transitioned_materials:
                current_soft_ratio = material_soft_ratio(current)
                reference_e = (metadata.get(current, {}) or {}).get(
                    'effective_modulus_E')
                if reference_e is None or float(reference_e) <= 0.0:
                    raise RuntimeError(
                        'Hyperelastic transition requires immutable effective_modulus_E for ' +
                        str(current))
                target_e = float(reference_e) * float(current_soft_ratio)
                if soft_constitutive_model == SOFT_CONSTITUTIVE_NEO_HOOKEAN:
                    target_e, c10, d1 = _neo_hookean_rows(
                        reference_e, current_soft_ratio, soft_poisson)
                    out.append('*Hyperelastic, neo hooke')
                    out.append(' %.12e, %.12e' % (c10, d1))
                else:
                    out.append('*Elastic')
                    out.append(' %.12e, %.12e' % (target_e, float(soft_poisson)))
                elastic_replacement_counts[current] += 1
                elastic_audit[current] = {
                    'group': (metadata.get(current, {}) or {}).get('group'),
                    'original_modulus_rows': [float(reference_e)],
                    'soft_modulus_rows': [target_e],
                    'ratio': float(current_soft_ratio),
                    'poisson_ratio': float(soft_poisson),
                    'already_soft_before_apply': False,
                    'source_keyword': line.strip(),
                    'constitutive_model': soft_constitutive_model,
                }
                if soft_constitutive_model == SOFT_CONSTITUTIVE_NEO_HOOKEAN:
                    elastic_audit[current]['neo_hookean_C10'] = c10
                    elastic_audit[current]['neo_hookean_D1'] = d1
            elif kw == '*ELASTIC' and current in restore_materials:
                out.append(line)
                out.extend(data)
                out.append('*Plastic, extrapolation=LINEAR')
                for sig, pe in tables[current]:
                    out.append(' %.12e, %.12e' % (sig, pe))
                replacement_counts[current] += 1
            elif kw == '*PLASTIC' and current in tables:
                if current in transitioned_materials:
                    removed_plastic_counts[current] += 1
                else:
                    out.append('*Plastic, extrapolation=LINEAR')
                    for sig, pe in tables[current]:
                        out.append(' %.12e, %.12e' % (sig, pe))
                    replacement_counts[current] += 1
            else:
                out.append(line)
                out.extend(data)
            i = j

        missing_material = [m for m in tables if material_counts.get(m, 0) == 0]
        duplicate_material = [m for m in tables if material_counts.get(m, 0) != 1]
        retained_materials = [m for m in tables if m not in transitioned_materials]
        missing_plastic = [m for m in retained_materials if replacement_counts.get(m, 0) == 0]
        duplicate_plastic = [m for m in retained_materials if replacement_counts.get(m, 0) != 1]
        bad_removed_plastic = [m for m in transitioned_materials if removed_plastic_counts.get(m, 0) > 1]
        bad_soft_elastic = [m for m in transitioned_materials if elastic_replacement_counts.get(m, 0) != 1]
        if (missing_material or duplicate_material or missing_plastic or
                duplicate_plastic or bad_removed_plastic or bad_soft_elastic):
            raise RuntimeError(
                'Exact material-model lineage failure: missing_material=%s duplicate_material=%s missing_plastic=%s duplicate_plastic=%s bad_removed_plastic=%s bad_soft_elastic=%s' %
                (repr(missing_material), repr(duplicate_material), repr(missing_plastic),
                 repr(duplicate_plastic), repr(bad_removed_plastic), repr(bad_soft_elastic)))
        transition_audit = {
            'transitioned_groups': sorted(transitioned_groups),
            'transitioned_materials': sorted(transitioned_materials),
            'plastic_removed_counts': removed_plastic_counts,
            'restored_missing_plastic_materials': sorted(restore_materials),
            'elastic_replacement_counts': elastic_replacement_counts,
            'elastic_modulus': elastic_audit,
            'modulus_ratio_by_source_material': soft_ratio_by_source_material,
            'softened_constitutive_model': soft_constitutive_model,
        }
        result = ('\n'.join(out).rstrip() + '\n', replacement_counts, material_counts)
        if return_transition_audit:
            return result + (transition_audit,)
        return result


    def main():
        if len(sys.argv) < 4:
            print('Usage: abaqus python v60_apply_plastic_tables.py input.inp tables.csv output.inp')
            return 1
        inp, csv_path, outp = sys.argv[1:4]
        text = read_text(inp)
        enabled, soft_ratio, soft_poisson, transitioned_groups, policy_sources = load_transition_policy(csv_path)
        policy_config = load_json(policy_sources['config']) if policy_sources.get('config') else {}
        diagnostic = bool(policy_config.get('diagnostic_peeq_enabled', False))
        assert_linear_ep_input(
            text, policy_config, label='before remesh material transfer',
            role='MAIN_ELASTIC' if diagnostic else 'SOURCE_EP')
        no_plastic_reference = no_plastic_material_model({'postyield_material_mode': policy_sources.get('mode')})
        tables, metadata = load_tables(
            csv_path, include_metadata=True, allow_empty=no_plastic_reference)
        if no_plastic_reference and (tables or any(
                is_keyword(line) and parse_attrs(line)['__keyword__'] == '*PLASTIC'
                for line in text.splitlines())):
            raise RuntimeError('No-plastic remesh must not contain Plastic tables')
        new, replaced, material_counts, transition_audit = replace_tables(
            text, tables, metadata=metadata,
            transitioned_groups=transitioned_groups,
            soft_ratio=soft_ratio if enabled else None,
            soft_poisson=soft_poisson,
            soft_ratio_by_source_material=policy_sources.get(
                'modulus_ratio_by_source_material', {}),
            soft_constitutive_model=policy_sources.get(
                'softened_constitutive_model', SOFT_CONSTITUTIVE_LINEAR),
            return_transition_audit=True, restore_missing_plastic=diagnostic)
        assert_linear_ep_input(
            new, policy_config, transitioned_groups, 'after remesh material transfer',
            role='DIAGNOSTIC_EP' if diagnostic else 'SOURCE_EP')
        write_text(outp, new)
        audit = [
            'requested_exact_material_names=' + repr(sorted(tables.keys())),
            'material_block_counts=' + repr(material_counts),
            'plastic_replacement_counts=' + repr(replaced),
            'postyield_softened_material_enabled=' + repr(enabled),
            'postyield_policy_sources=' + repr(policy_sources),
            'postyield_transition_audit=' + repr(transition_audit),
            'initial_state_stress_hardening_removed=True',
            'status=PASS',
        ]
        write_text(outp + '.plastic_audit.txt', '\n'.join(audit) + '\n')
        if local_postyield_enabled(policy_config):
            handoff = load_json(policy_sources['handoff'])
            controller = CONTROLLER.normalize_state(handoff.get('v82_controller_state', {}), policy_config)
            ready = set(g for g, started in controller['plastic_started_by_region'].items() if started)
            if ready != set(transitioned_groups):
                raise RuntimeError('Regional material transfer differs from accepted readiness')
            controller['local_postyield_applied_groups'] = sorted(transitioned_groups)
            controller['local_postyield_pending_groups'] = []
            controller['local_postyield_last_material_input'] = os.path.abspath(outp)
            handoff['v82_controller_state'] = controller
            write_text(policy_sources['handoff'], json.dumps(handoff, indent=2, sort_keys=True) + '\n')
        print('V60 material models applied to exact material names:', sorted(tables.keys()))
        if enabled:
            print('Post-yield softened groups:', transition_audit['transitioned_groups'])
            print('Post-yield softened materials:', transition_audit['transitioned_materials'])
            print('Post-yield constitutive model:', transition_audit['softened_constitutive_model'])
            print('Post-yield modulus ratio:', soft_ratio)
            print('Post-yield material-specific ratios:',
                  transition_audit['modulus_ratio_by_source_material'])
            print('Post-yield Poisson ratio:', soft_poisson)
        print('Exact material-model block count audit: PASS')
        print('Output:', os.path.abspath(outp))
        return 0


    if __name__ == '__main__':
        try:
            sys.exit(main() or 0)
        except Exception:
            text = traceback.format_exc()
            print(text)
            try:
                write_text('V60_APPLY_PLASTIC_ERROR.txt', text)
            except Exception:
                pass
            sys.exit(1)

    _result = _Namespace()
    for _name, _value in locals().items():
        if not _name.startswith('_result'):
            setattr(_result, _name, _value)
    return _result

APPLY_PLASTIC = _build_apply_plastic()

def _build_audit_input():
    import os,sys,json,re,traceback
    measure_open_boundary_lengths = INP_LENGTH.measure_open_boundary_lengths
    assembly_elset_case_map = INP_LENGTH.assembly_elset_case_map
    EXACT=['AZ_L_sur_TOTAL','PEDI_L_sur_01','PEDI_L_sur_02','top_L_sur']
    SURF=['AZ_p_surface_%02d'%i for i in range(1,16)]+['PEDI_p_surface_01','PEDI_p_surface_02','top_surface_p']
    def main():
        inp=sys.argv[1] if len(sys.argv)>1 else 'Job-3new.inp'
        if not os.path.exists(inp):raise RuntimeError('Missing '+inp)
        text=open(inp).read(); cm=assembly_elset_case_map(inp); errors=[]
        for s in EXACT:
            if s.upper() not in cm:errors.append('missing exact Assembly Elset '+s)
        found=[]
        for line in text.splitlines():
            if line.strip().lower().startswith('*surface'):
                m=re.search(r'(?i)\bname\s*=\s*([^,\s]+)',line)
                if m:found.append(m.group(1).upper())
        for s in SURF:
            if s.upper() not in found:errors.append('missing exact surface '+s)
        if not errors:
            lengths, details = measure_open_boundary_lengths(inp,EXACT)
        else:
            lengths, details = {}, {}
        print('V60 INPUT AUDIT')
        for s in EXACT:
            if s in lengths: print('  %-18s %.12e source=%s'%(s,lengths[s],details[s].get('source')))
        for e in errors:print('ERROR:',e)
        print('STATUS:', 'PASS' if not errors else 'FAIL')
        return 0 if not errors else 2
    if __name__=='__main__':
        try:sys.exit(main() or 0)
        except Exception:
            print(traceback.format_exc());sys.exit(1)

    _result = _Namespace()
    for _name, _value in locals().items():
        if not _name.startswith('_result'):
            setattr(_result, _name, _value)
    return _result

AUDIT_INPUT = _build_audit_input()

def _build_audit_remesh():
    import os, sys, csv, json, re, traceback
    measure_open_boundary_lengths = INP_LENGTH.measure_open_boundary_lengths
    read_expanded_inp_text = INP_LENGTH.read_expanded_inp_text
    assembly_elset_case_map = INP_LENGTH.assembly_elset_case_map

    EXACT = ['AZ_L_sur_TOTAL', 'PEDI_L_sur_01', 'PEDI_L_sur_02', 'top_L_sur']


    def canonical_exact_requested_names(csv_names):
        # Canonical package names win over case-normalized measurement CSV rows.
        # Append only genuinely additional names case-insensitively.
        requested = list(EXACT)
        seen = set(name.upper() for name in requested)
        for raw in csv_names:
            name = str(raw)
            key = name.upper()
            if key not in seen:
                requested.append(name)
                seen.add(key)
        return requested


    def write_text(path, text):
        with open(path, 'w') as f:
            f.write(text)


    def is_keyword(line):
        s = line.lstrip()
        return s.startswith('*') and not s.startswith('**')


    def parse_attrs(header):
        out = {}
        parts = [x.strip() for x in header.split(',')]
        out['__keyword__'] = parts[0].upper()
        for part in parts[1:]:
            if '=' in part:
                key, value = part.split('=', 1)
                out[key.strip().lower()] = value.strip()
            elif part:
                out[part.lower()] = True
        return out


    def keyword_blocks(text):
        lines = text.replace('\r\n', '\n').replace('\r', '\n').split('\n')
        out = []
        i = 0
        while i < len(lines):
            if not is_keyword(lines[i]):
                i += 1
                continue
            j = i + 1
            while j < len(lines) and not is_keyword(lines[j]):
                j += 1
            out.append((lines[i], parse_attrs(lines[i]), lines[i + 1:j]))
            i = j
        return out


    def parse_ints(header, rows):
        a = parse_attrs(header)
        nums = []
        for row in rows:
            st = row.strip()
            if not st or st.startswith('**'):
                continue
            for tok in row.split(','):
                tok = tok.strip()
                if not tok:
                    continue
                try:
                    nums.append(int(tok))
                except Exception:
                    pass
        if 'generate' not in a:
            return nums
        vals = []
        i = 0
        while i + 2 < len(nums):
            start, end, inc = nums[i:i + 3]
            if inc == 0:
                raise RuntimeError('Zero increment in generated Elset: ' + header)
            stop = end + (1 if inc > 0 else -1)
            vals.extend(range(start, stop, inc))
            i += 3
        return vals


    def collect_materials(text):
        exact = []
        for header, a, rows in keyword_blocks(text):
            if a['__keyword__'] == '*MATERIAL' and a.get('name') is not None:
                exact.append(a['name'])
        return exact


    def collect_elsets(text):
        out = {}
        exact = {}
        for header, a, rows in keyword_blocks(text):
            if a['__keyword__'] != '*ELSET' or a.get('elset') is None:
                continue
            name = a['elset']
            key = name.upper()
            exact.setdefault(key, set()).add(name)
            out.setdefault(key, set()).update(parse_ints(header, rows))
        return out, exact


    def collect_nsets(text):
        out = {}
        exact = {}
        for header, a, rows in keyword_blocks(text):
            if a['__keyword__'] != '*NSET' or a.get('nset') is None:
                continue
            name = a['nset']
            key = name.upper()
            exact.setdefault(key, set()).add(name)
            out.setdefault(key, set()).update(parse_ints(header, rows))
        return out, exact


    def clean_row_tokens(row):
        return tuple([x.strip() for x in row.split(',')])


    def collect_sections(text):
        out = {}
        for header, a, rows in keyword_blocks(text):
            if a['__keyword__'] != '*SHELL SECTION' or a.get('elset') is None:
                continue
            elset = a['elset']
            key = elset.upper()
            if key in out:
                raise RuntimeError('Duplicate Shell Section elset: ' + elset)
            composite = 'composite' in a
            structure_rows = []
            referenced_materials = []
            if composite:
                for row in rows:
                    st = row.strip()
                    if not st or st.startswith('**'):
                        continue
                    parts = [x.strip() for x in row.split(',')]
                    try:
                        float(parts[0].replace('D', 'E').replace('d', 'e'))
                    except Exception:
                        continue
                    tail = tuple(parts[1:])
                    structure_rows.append(tail)
                    if len(parts) >= 3 and parts[2]:
                        referenced_materials.append(parts[2])
            else:
                mat = a.get('material', '')
                if mat:
                    referenced_materials.append(mat)
                for row in rows:
                    st = row.strip()
                    if not st or st.startswith('**'):
                        continue
                    parts = [x.strip() for x in row.split(',')]
                    try:
                        float(parts[0].replace('D', 'E').replace('d', 'e'))
                    except Exception:
                        continue
                    structure_rows.append(tuple(parts[1:]))
                    break
            header_signature = []
            for k in sorted(a.keys()):
                if k in ('__keyword__', 'elset'):
                    continue
                header_signature.append((k, a[k]))
            out[key] = {
                'exact_elset': elset,
                'composite': composite,
                'header_signature': tuple(header_signature),
                'structure_rows_without_thickness': tuple(structure_rows),
                'referenced_materials': tuple(referenced_materials),
            }
        return out


    def collect_surfaces(text):
        out = {}
        for header, a, rows in keyword_blocks(text):
            if a['__keyword__'] != '*SURFACE' or a.get('name') is None:
                continue
            name = a['name']
            key = name.upper()
            if key in out:
                raise RuntimeError('Duplicate Surface name: ' + name)
            header_signature = []
            for k in sorted(a.keys()):
                if k in ('__keyword__', 'name'):
                    continue
                header_signature.append((k, a[k]))
            data = []
            for row in rows:
                st = row.strip()
                if not st or st.startswith('**'):
                    continue
                data.append(clean_row_tokens(row))
            out[key] = {
                'exact_name': name,
                'header_signature': tuple(header_signature),
                'rows': tuple(data),
            }
        return out


    def duplicate_case_names(values):
        groups = {}
        for value in values:
            groups.setdefault(str(value).upper(), set()).add(str(value))
        return dict((k, sorted(v)) for k, v in groups.items() if len(v) > 1)


    def compare_named_structures(label, old, new, report, exact_field):
        old_keys = set(old.keys())
        new_keys = set(new.keys())
        if old_keys != new_keys:
            report['errors'].append(label + ' changed: missing=' + repr(sorted(old_keys - new_keys)) + ' added=' + repr(sorted(new_keys - old_keys)))
        for key in sorted(old_keys & new_keys):
            if old[key].get(exact_field) != new[key].get(exact_field):
                report['errors'].append(label + ' exact name/case changed for ' + key + ': old=' + repr(old[key].get(exact_field)) + ' new=' + repr(new[key].get(exact_field)))
            old_struct = dict(old[key])
            new_struct = dict(new[key])
            old_struct.pop(exact_field, None)
            new_struct.pop(exact_field, None)
            if old_struct != new_struct:
                report['errors'].append(label + ' structure changed for ' + key + ': old=' + repr(old_struct) + ' new=' + repr(new_struct))



    def find_instance_part(text, target_instance):
        for header, a, rows in keyword_blocks(text):
            if a['__keyword__'] == '*INSTANCE' and str(a.get('name', '')).upper() == str(target_instance).upper():
                return a.get('part')
        return None


    def collect_part_elements(text, target_part):
        lines = text.replace('\r\n', '\n').replace('\r', '\n').split('\n')
        out = {}
        current_part = None
        i = 0
        while i < len(lines):
            st = lines[i].strip()
            if st.upper().startswith('*PART'):
                current_part = parse_attrs(st).get('name')
                i += 1
                continue
            if st.upper().startswith('*END PART'):
                current_part = None
                i += 1
                continue
            if st.upper().startswith('*ELEMENT') and current_part is not None and str(current_part).upper() == str(target_part).upper():
                j = i + 1
                while j < len(lines) and not is_keyword(lines[j]):
                    row = lines[j].strip()
                    if row and not row.startswith('**'):
                        parts = [x.strip() for x in row.split(',') if x.strip()]
                        try:
                            eid = int(parts[0])
                            out[eid] = tuple([int(x) for x in parts[1:]])
                        except Exception:
                            pass
                    j += 1
                i = j
                continue
            i += 1
        return out


    def is_controlled_pressure_surface(name):
        up = str(name).upper()
        return (re.match(r'^AZ_P_SURFACE_\d+$', up) is not None or
                up in ('PEDI_P_SURFACE_01', 'PEDI_P_SURFACE_02', 'TOP_SURFACE_P'))


    def audit_parent_child_direction_map(oldtxt, newtxt, old_elsets, new_elsets, old_surfaces, new_surfaces, map_path, report):
        if not map_path or not os.path.isfile(map_path):
            report['errors'].append('V77 remesh orientation map missing: ' + str(map_path))
            return
        with open(map_path, 'r') as f:
            mapping = json.load(f)
        target_instance = mapping.get('target_instance')
        target_part_old = find_instance_part(oldtxt, target_instance)
        target_part_new = find_instance_part(newtxt, target_instance)
        if target_part_old is None or target_part_new is None:
            report['errors'].append('Could not resolve target part for remesh direction map instance ' + str(target_instance))
            return
        if str(target_part_old).upper() != str(target_part_new).upper():
            report['errors'].append('Target part changed across remesh: old=%s new=%s' % (target_part_old, target_part_new))
        old_elements = collect_part_elements(oldtxt, target_part_old)
        new_elements = collect_part_elements(newtxt, target_part_new)
        parent_conn = dict((int(k), tuple(v)) for k, v in mapping.get('parent_connectivity', {}).items())
        parent_children = dict((int(k), [int(x) for x in v]) for k, v in mapping.get('parent_to_children', {}).items())
        child_conn = dict((int(k), tuple(v)) for k, v in mapping.get('child_connectivity', {}).items())
        direction_errors = []
        uniform_spans = mapping.get('uniform_az_spans', []) or []
        uniform_parents = set()
        for span in uniform_spans:
            uniform_parents.update([int(x) for x in span.get('source_parent_elements', [])])
        checked_uniform_spans = 0
        for span in uniform_spans:
            anchors = [int(x) for x in span.get('source_anchor_nodes', [])]
            children = [int(x) for x in span.get('children', [])]
            if len(anchors) != 2 or not children:
                direction_errors.append('invalid uniform AZ span map: ' + repr(span))
                continue
            checked_uniform_spans += 1
            expected_node = anchors[0]
            for child in children:
                conn = child_conn.get(child)
                actual = new_elements.get(child)
                if conn is None or len(conn) != 2:
                    direction_errors.append('missing/invalid uniform AZ child connectivity %d' % child)
                    continue
                if actual is None or tuple(actual) != tuple(conn):
                    direction_errors.append('uniform AZ child connectivity mismatch child %d: input=%r map=%r' % (child, actual, conn))
                if conn[0] != expected_node:
                    direction_errors.append('uniform AZ directed chain reversed/broken child %d: expected start %d actual %d' % (child, expected_node, conn[0]))
                expected_node = conn[1]
            if expected_node != anchors[1]:
                direction_errors.append('uniform AZ span does not end at preserved anchor: expected %d actual %d' % (anchors[1], expected_node))
        checked_parents = 0
        for parent in sorted(parent_children.keys()):
            if parent in uniform_parents:
                continue
            source = parent_conn.get(parent)
            children = parent_children.get(parent, [])
            if source is None or len(source) != 2 or not children:
                continue
            checked_parents += 1
            if parent in old_elements and tuple(old_elements[parent]) != tuple(source):
                direction_errors.append('old parent connectivity mismatch %d: input=%r map=%r' % (parent, old_elements[parent], source))
            chain_start = source[0]
            expected_node = chain_start
            for child in children:
                conn = child_conn.get(child)
                actual = new_elements.get(child)
                if conn is None or len(conn) != 2:
                    direction_errors.append('missing/invalid child connectivity for parent %d child %d' % (parent, child))
                    continue
                if actual is None or tuple(actual) != tuple(conn):
                    direction_errors.append('new child connectivity mismatch parent %d child %d: input=%r map=%r' % (parent, child, actual, conn))
                if conn[0] != expected_node:
                    direction_errors.append('directed chain reversed/broken parent %d child %d: expected start %d actual %d' % (parent, child, expected_node, conn[0]))
                expected_node = conn[1]
            if expected_node != source[1]:
                direction_errors.append('directed chain does not end at original n2 for parent %d: expected %d actual %d' % (parent, source[1], expected_node))

        surface_audit = {}
        for key, old_surface in sorted(old_surfaces.items()):
            if not is_controlled_pressure_surface(old_surface.get('exact_name')):
                continue
            new_surface = new_surfaces.get(key)
            if new_surface is None:
                continue
            rows = old_surface.get('rows', ())
            if len(rows) != 1 or len(rows[0]) < 2:
                direction_errors.append('controlled surface %s does not have exactly one region/side row' % old_surface.get('exact_name'))
                continue
            region = rows[0][0]
            side = rows[0][1].upper()
            old_parent_ids = set(old_elsets.get(region.upper(), set()))
            expected_children = set()
            for parent in old_parent_ids:
                expected_children.update(parent_children.get(parent, [parent]))
            actual_children = set(new_elsets.get(region.upper(), set()))
            missing = sorted(expected_children - actual_children)
            extra = sorted(actual_children - expected_children)
            surface_audit[old_surface.get('exact_name')] = {
                'region_elset': region,
                'side': side,
                'old_parent_count': len(old_parent_ids),
                'expected_child_count': len(expected_children),
                'actual_child_count': len(actual_children),
                'missing_children': missing,
                'extra_children': extra,
            }
            if side not in ('SPOS', 'SNEG'):
                direction_errors.append('unexpected controlled surface side %s for %s' % (side, old_surface.get('exact_name')))
            if missing or extra:
                direction_errors.append('pressure surface child expansion mismatch for %s: missing=%r extra=%r' % (
                    old_surface.get('exact_name'), missing[:20], extra[:20]))

        report['remesh_direction_lineage'] = {
            'map_path': os.path.abspath(map_path),
            'target_instance': target_instance,
            'target_part': target_part_new,
            'checked_parent_count': checked_parents,
            'checked_uniform_az_span_count': checked_uniform_spans,
            'controlled_surfaces': surface_audit,
            'direction_error_count': len(direction_errors),
        }
        for error in direction_errors:
            report['errors'].append(error)


    def main():
        if len(sys.argv) < 5:
            print('Usage: abaqus python v60_audit_remesh_transfer.py old.inp new.inp failed_length.csv report.json [remesh_map.json]')
            return 1
        oldp, newp, len_csv, outj = sys.argv[1:5]
        map_path = sys.argv[5] if len(sys.argv) > 5 else None
        oldtxt = read_expanded_inp_text(oldp)
        newtxt = read_expanded_inp_text(newp)
        report = {'status': 'PASS', 'errors': [], 'warnings': [], 'length_transfer_relative_tolerance': 2.0e-5}

        old_materials = collect_materials(oldtxt)
        new_materials = collect_materials(newtxt)
        old_material_map = dict((x.upper(), x) for x in old_materials)
        new_material_map = dict((x.upper(), x) for x in new_materials)
        if set(old_material_map.keys()) != set(new_material_map.keys()):
            report['errors'].append('materials changed: missing=' + repr(sorted(set(old_material_map) - set(new_material_map))) + ' added=' + repr(sorted(set(new_material_map) - set(old_material_map))))
        for key in sorted(set(old_material_map) & set(new_material_map)):
            if old_material_map[key] != new_material_map[key]:
                report['errors'].append('material exact name/case changed for %s: old=%s new=%s' % (key, old_material_map[key], new_material_map[key]))
        dup_old = duplicate_case_names(old_materials)
        dup_new = duplicate_case_names(new_materials)
        if dup_old:
            report['errors'].append('duplicate/case-colliding materials in old input: ' + repr(dup_old))
        if dup_new:
            report['errors'].append('duplicate/case-colliding materials in new input: ' + repr(dup_new))

        old_sections = collect_sections(oldtxt)
        new_sections = collect_sections(newtxt)
        compare_named_structures('Shell Section', old_sections, new_sections, report, 'exact_elset')

        old_surfaces = collect_surfaces(oldtxt)
        new_surfaces = collect_surfaces(newtxt)
        compare_named_structures('Surface', old_surfaces, new_surfaces, report, 'exact_name')

        old_elsets, old_elset_exact = collect_elsets(oldtxt)
        new_elsets, new_elset_exact = collect_elsets(newtxt)
        old_nsets, old_nset_exact = collect_nsets(oldtxt)
        new_nsets, new_nset_exact = collect_nsets(newtxt)
        audit_parent_child_direction_map(
            oldtxt, newtxt, old_elsets, new_elsets, old_surfaces, new_surfaces, map_path, report)
        for key, section in sorted(new_sections.items()):
            if key not in new_elsets:
                report['errors'].append('Shell Section elset definition missing in new input: ' + section['exact_elset'])
            elif len(new_elsets[key]) == 0:
                report['errors'].append('Shell Section elset is empty in new input: ' + section['exact_elset'])
            variants = new_elset_exact.get(key, set())
            if len(variants) != 1 or section['exact_elset'] not in variants:
                report['errors'].append('Shell Section elset exact-name lineage mismatch for %s: definitions=%s' % (section['exact_elset'], repr(sorted(variants))))
            for material in section['referenced_materials']:
                if material not in new_materials:
                    report['errors'].append('Shell Section %s references missing or renamed material %s' % (section['exact_elset'], material))

        for key, surface in sorted(new_surfaces.items()):
            header_meta = dict(surface.get('header_signature', ()))
            is_node_surface = str(header_meta.get('type', '')).upper() == 'NODE'
            for row in surface['rows']:
                if not row:
                    continue
                region = row[0]
                try:
                    int(region)
                    numeric = True
                except Exception:
                    numeric = False
                if numeric:
                    continue
                region_key = region.upper()
                if is_node_surface:
                    # Assembly node surfaces may qualify a part/instance NSET as INSTANCE.NSET.
                    nset_key = region_key.rsplit('.', 1)[-1]
                    if region_key not in new_nsets and nset_key not in new_nsets:
                        report['errors'].append('Node surface %s references missing or renamed region nset %s' % (surface['exact_name'], region))
                elif region_key not in new_elsets:
                    report['errors'].append('Element surface %s references missing or renamed region elset %s' % (surface['exact_name'], region))

        expected = {}
        csv_requested = []
        with open(len_csv, 'r') as f:
            for r in csv.DictReader(f):
                name = str(r['set_name'])
                expected[name.upper()] = float(r['L'])
                csv_requested.append(name)
        exact_requested = canonical_exact_requested_names(csv_requested)
        cm = assembly_elset_case_map(newp)
        for s in exact_requested:
            if s.upper() not in cm:
                report['errors'].append('exact Assembly Elset missing: ' + s)
            elif cm[s.upper()] != s:
                report['errors'].append('exact Assembly Elset case/name changed: expected=%s actual=%s' % (s, cm[s.upper()]))

        measured, measured_details = measure_open_boundary_lengths(newp, exact_requested)
        transfer = {}
        for s in exact_requested:
            Lnew = float(measured[s])
            row = measured_details[s]
            Lold = expected.get(s.upper())
            if Lold is None:
                report['warnings'].append('failed-frame length CSV has no row for required global set ' + s)
                continue
            rel = abs(Lnew - Lold) / max(abs(Lold), 1.0e-30)
            transfer[s] = {
                'failed_frame_length': Lold,
                'remeshed_input_length': Lnew,
                'relative_error': rel,
                'source': row.get('source'),
            }
            if rel > report['length_transfer_relative_tolerance']:
                report['errors'].append('length transfer error for %s: %.6e' % (s, rel))

        report['material_lineage'] = {'old': old_materials, 'new': new_materials}
        report['section_lineage'] = new_sections
        report['surface_lineage_count'] = len(new_surfaces)
        report['length_transfer'] = transfer
        if report['errors']:
            report['status'] = 'FAIL'
        with open(outj, 'w') as f:
            json.dump(report, f, indent=2, sort_keys=True)

        lines = ['V78 LOCAL-AZ PREVIOUS-FAILED-FRAME TO NEW-STAGE LENGTH / NAME / DIRECTION AUDIT', 'STATUS: ' + report['status']]
        lines.append('materials=%d sections=%d surfaces=%d' % (len(new_materials), len(new_sections), len(new_surfaces)))
        for s in exact_requested:
            if s in transfer:
                r = transfer[s]
                lines.append('%-18s failed=% .12e new=% .12e rel=% .3e' % (s, r['failed_frame_length'], r['remeshed_input_length'], r['relative_error']))
        for e in report['errors']:
            lines.append('ERROR: ' + e)
        text_path = os.path.splitext(outj)[0] + '.txt'
        write_text(text_path, '\n'.join(lines) + '\n')
        print('\n'.join(lines))
        return 0 if report['status'] == 'PASS' else 2


    if __name__ == '__main__':
        try:
            sys.exit(main() or 0)
        except Exception:
            t = traceback.format_exc()
            print(t)
            try:
                write_text('V60_AUDIT_ERROR.txt', t)
            except Exception:
                pass
            sys.exit(1)

    _result = _Namespace()
    for _name, _value in locals().items():
        if not _name.startswith('_result'):
            setattr(_result, _name, _value)
    return _result

AUDIT_REMESH = _build_audit_remesh()

def _build_remesh():
    """
    v60_auto_remesh_from_failed_odb.py

    Approximate no-restart fallback for a strongly distorted SAX1 axisymmetric-shell
    model.  It uses the last converged field frame of a failed Abaqus/Standard job,
    turns that deformed mesh into a new reference configuration, locally refines the
    2-node line elements, preserves sets/surfaces/sections, optionally maps PEEQ
    (hardening) and initial stress from the source ODB, and writes a new full input.

    Run with Abaqus Python 2.7:
        abaqus python v60_auto_remesh_from_failed_odb.py \
            <source_job> <template_inp> <output_job> [refine_factor] [state_mode] [instance]

    state_mode:
        RESET_ONLY          : deformed geometry, zero stress and zero hardening
        HARDENING_ONLY      : deformed geometry + mapped PEEQ hardening (default)
        STRESS_HARDENING    : deformed geometry + mapped S and PEEQ (approximate)

    Important physical meaning
    --------------------------
    The deformed geometry becomes a NEW reference configuration.  This is not an
    exact continuation of the old built-in plasticity history.  HARDENING_ONLY is
    intended as a growth/remodeling-style reset: the permanent shape and work-
    hardening level are retained approximately, while residual stress is released.
    STRESS_HARDENING is more continuation-like, but the mapped stress field may not
    be self-equilibrated on the new mesh and must settle in the first step.

    Displacement alone is never used to infer stress or plastic strain.  Geometry is
    obtained from U/COORD; stress and PEEQ are read directly from ODB field output.
    """

    import os
    import re
    import sys
    import math
    import json
    load_policy_config = GROUP_POLICY.load_policy_config
    remesh_spec = GROUP_POLICY.remesh_spec
    order_open_line_chain = GROUP_POLICY.order_open_line_chain
    uniform_positions_on_polyline = GROUP_POLICY.uniform_positions_on_polyline
    target_uniform_element_count = GROUP_POLICY.target_uniform_element_count
    element_length_statistics = GROUP_POLICY.element_length_statistics

    try:
        from odbAccess import openOdb
    except Exception as exc:
        print("ERROR: Run this script with Abaqus Python.")
        print(str(exc))
        sys.exit(2)

    # -----------------------------------------------------------------------------
    # Defaults
    # -----------------------------------------------------------------------------
    DEFAULT_TARGET_INSTANCE = "AUTO"
    DEFAULT_REFINE_FACTOR = 2
    DEFAULT_STATE_MODE = "RESET_ONLY"

    # Refine only the elements near nodes/elements mentioned in the .msg file.
    # If no hotspot can be identified, all 2-node target elements are refined.
    HOTSPOT_ONLY = True
    HOTSPOT_ADJACENCY_RINGS = 2
    HOTSPOT_REFINE_FACTOR = 2
    GLOBAL_FALLBACK_REFINE_FACTOR = 1
    # Never let hotspot refinement create a child shorter than the shortest
    # currently solvable two-node line element.  This is a scale-free guard
    # against re-splitting already-short support/junction elements.
    MIN_REFINED_CHILD_TO_EXISTING_MIN_RATIO = 1.0

    # Target line element families.  Only two-node connectivity is refined.
    TARGET_ELEMENT_TYPES = ["SAX1"]

    # Small values are omitted from initial-state tables to keep input size down.
    PEEQ_WRITE_TOL = 1.0e-12
    STRESS_WRITE_TOL = 1.0e-12

    # If True, assembly elsets are created per old parent element.  This is verbose
    # but avoids ambiguity when element labels repeat across instances.
    USE_PARENT_STATE_ELSETS = True
    STATE_ELSET_PREFIX = "V60P"

    # -----------------------------------------------------------------------------
    # Basic utilities
    # -----------------------------------------------------------------------------
    def read_text(path):
        with open(path, "r") as f:
            return f.read()


    def resolve_reference_input_path(configured_path):
        """Resolve the immutable Job-3 reference used only for AZ mesh size.

        V81's first 31b analysis uses a pre-split local base, so the nested 31b
        work folder may not contain a generic Job-3.inp.  In that one phase the
        immutable source is deliberately stored as IMMUTABLE_SOURCE_Job-3.inp.
        Later continuation stages still carry Job-3.inp normally.  This resolver
        preserves both layouts without changing any remesh/control equations.
        """
        raw = str(configured_path or 'Job-3.inp')
        candidates = []
        if os.path.isabs(raw):
            candidates.append(raw)
        else:
            candidates.append(os.path.join(os.getcwd(), raw))
        base = os.path.basename(raw).upper()
        if base == 'JOB-3.INP':
            candidates.append(os.path.join(os.getcwd(), 'IMMUTABLE_SOURCE_Job-3.inp'))
            candidates.append(os.path.join(os.getcwd(), 'IMMUTABLE_Job-3.inp'))
        seen = set()
        ordered = []
        for cand in candidates:
            key = os.path.normcase(os.path.abspath(cand))
            if key in seen:
                continue
            seen.add(key)
            ordered.append(os.path.abspath(cand))
        for cand in ordered:
            if os.path.exists(cand):
                return cand
        raise RuntimeError(
            'AZ remesh immutable reference input was not found. configured=%s; tried=%s' %
            (raw, repr(ordered)))


    def write_text(path, text):
        with open(path, "w") as f:
            f.write(text)


    def normalize_newlines(text):
        return text.replace("\r\n", "\n").replace("\r", "\n")


    def is_keyword_line(line):
        s = line.lstrip()
        return s.startswith("*") and not s.startswith("**")


    def parse_attrs(header):
        out = {}
        parts = [p.strip() for p in header.split(",")]
        out["__keyword__"] = parts[0].strip().upper()
        for p in parts[1:]:
            if "=" in p:
                k, v = p.split("=", 1)
                out[k.strip().lower()] = v.strip()
            else:
                out[p.strip().lower()] = True
        return out


    def remove_generate_from_header(header):
        parts = [p.strip() for p in header.split(",")]
        kept = [parts[0]]
        for p in parts[1:]:
            if p.strip().lower() == "generate":
                continue
            kept.append(p)
        return ", ".join(kept)


    def float_token(x):
        return float(str(x).strip().replace("D", "E").replace("d", "e"))


    def format_int_list(values, per_line=16):
        vals = [int(v) for v in values]
        lines = []
        for i in range(0, len(vals), per_line):
            lines.append(", ".join([str(v) for v in vals[i:i + per_line]]))
        return lines


    def parse_int_set_data(header, data_lines):
        attrs = parse_attrs(header)
        vals = []
        for line in data_lines:
            s = line.strip()
            if not s or s.startswith("**"):
                continue
            for token in s.replace(" ", "").split(","):
                if token:
                    vals.append(int(token))
        if "generate" in attrs:
            if len(vals) < 2:
                return []
            start = vals[0]
            end = vals[1]
            inc = vals[2] if len(vals) > 2 else 1
            return list(range(start, end + (1 if inc > 0 else -1), inc))
        return vals


    def average_vectors(vectors):
        if not vectors:
            return None
        n = max([len(v) for v in vectors])
        sums = [0.0] * n
        counts = [0] * n
        for vec in vectors:
            for i, value in enumerate(vec):
                sums[i] += float(value)
                counts[i] += 1
        return tuple([sums[i] / float(max(counts[i], 1)) for i in range(n)])


    def safe_scalar(data):
        try:
            if hasattr(data, "__len__") and not isinstance(data, (str, bytes)):
                return float(data[0])
        except Exception:
            pass
        return float(data)

    # -----------------------------------------------------------------------------
    # Message parsing / source frame selection
    # -----------------------------------------------------------------------------
    def parse_message_progress(msg_path):
        text = normalize_newlines(read_text(msg_path))
        lines = text.split("\n")
        current_step = None
        current_increment = None
        last_success_step = None
        last_success_increment = None
        last_success_dt = None
        step_dt_sums = {}

        re_step = re.compile(r"\bSTEP\s+(\d+)\s+INCREMENT\s+(\d+)\s+STEP TIME", re.I)
        re_inc = re.compile(r"INCREMENT\s+(\d+)\s+STARTS\.\s+ATTEMPT NUMBER\s+(\d+),\s+TIME INCREMENT\s+([+\-0-9.Ee]+)", re.I)
        re_done = re.compile(r"TIME INCREMENT COMPLETED\s+([+\-0-9.Ee]+)", re.I)

        for line in lines:
            m = re_step.search(line)
            if m:
                current_step = int(m.group(1))
            m = re_inc.search(line)
            if m:
                current_increment = int(m.group(1))
            m = re_done.search(line)
            if m and current_step is not None and current_increment is not None:
                dt = float(m.group(1))
                last_success_step = current_step
                last_success_increment = current_increment
                last_success_dt = dt
                step_dt_sums[current_step] = step_dt_sums.get(current_step, 0.0) + dt

        if last_success_step is None:
            return None
        return {
            "last_success_step": last_success_step,
            "last_success_increment": last_success_increment,
            "last_success_dt": last_success_dt,
            "summed_step_time": step_dt_sums.get(last_success_step, None),
        }


    def choose_source_step_frame(odb, source_job):
        # V82 writes the authoritative safe/accepted frame for controlled remesh,
        # overshoot rejection, and retry lineage.  The report/handoff path already
        # honors this file; remesh must use the same frame or it can silently reset
        # geometry from an earlier converged frame when the .msg time sum differs
        # from the ODB frame time (for example after automatic time incrementation).
        source_dir = os.path.dirname(os.path.abspath(source_job))
        selection_path = os.path.join(source_dir, "V82_FRAME_SELECTION.json")
        if os.path.exists(selection_path):
            with open(selection_path, "r") as selection_file:
                selection = json.load(selection_file)
            requested_job = os.path.basename(str(selection.get("job", "")))
            actual_job = os.path.basename(str(source_job))
            if requested_job.upper() == actual_job.upper():
                requested_step = str(selection.get("step_name", ""))
                step_name = None
                for available in list(odb.steps.keys()):
                    if str(available).upper() == requested_step.upper():
                        step_name = available
                        break
                if step_name is None:
                    raise RuntimeError(
                        "V82 selected step is absent from remesh source ODB: " +
                        requested_step)
                step = odb.steps[step_name]
                chosen_index = int(selection.get("frame_index"))
                if chosen_index < 0 or chosen_index >= len(step.frames):
                    raise RuntimeError(
                        "V82 selected remesh frame is out of range: " +
                        str(chosen_index))
                return step_name, chosen_index, step.frames[chosen_index], {
                    "source": "V82_FRAME_SELECTION",
                    "selection": selection,
                }

        progress = None
        msg_path = source_job + ".msg"
        if os.path.exists(msg_path):
            try:
                progress = parse_message_progress(msg_path)
            except Exception:
                progress = None

        step_names = list(odb.steps.keys())
        if not step_names:
            raise RuntimeError("ODB has no analysis steps: " + source_job + ".odb")

        if progress is not None:
            idx = max(0, min(progress["last_success_step"] - 1, len(step_names) - 1))
        else:
            idx = len(step_names) - 1
        step_name = step_names[idx]
        step = odb.steps[step_name]
        if not step.frames:
            raise RuntimeError("Selected ODB step has no frames: " + step_name)

        target_time = progress.get("summed_step_time", None) if progress else None
        chosen_index = None
        if target_time is not None:
            for i, frame in enumerate(step.frames):
                if frame.frameValue <= target_time + max(1.0e-10, abs(target_time) * 1.0e-8):
                    chosen_index = i
        if chosen_index is None:
            chosen_index = len(step.frames) - 1
            # Fatal runs frequently append a special non-equilibrium frame.  Prefer
            # the previous regular frame when possible.
            desc = str(getattr(step.frames[chosen_index], "description", "")).upper()
            if ("SPECIAL" in desc or "FATAL" in desc) and chosen_index > 0:
                chosen_index -= 1

        return step_name, chosen_index, step.frames[chosen_index], progress

    # -----------------------------------------------------------------------------
    # Input model parsing
    # -----------------------------------------------------------------------------

    def infer_target_instance(lines):
        exact = ["AZ_L_sur_TOTAL", "PEDI_L_sur_01", "PEDI_L_sur_02", "top_L_sur"]
        in_assembly = False
        for wanted in exact:
            for line in lines:
                if not is_keyword_line(line):
                    continue
                attrs = parse_attrs(line)
                kw = attrs.get("__keyword__", "")
                if kw == "*ASSEMBLY":
                    in_assembly = True
                    continue
                if kw == "*END ASSEMBLY":
                    in_assembly = False
                    continue
                if in_assembly and kw == "*ELSET" and str(attrs.get("elset", "")).upper() == wanted.upper():
                    inst = attrs.get("instance")
                    if inst:
                        return inst
        raise RuntimeError("Could not infer target instance from exact Assembly length Elsets")


    def select_stretch_fallback(nodes, elements, element_types, deformed_coords, max_count=24, threshold=1.35):
        rows = []
        for eid, conn in elements.items():
            if element_types.get(eid, "").upper() not in TARGET_ELEMENT_TYPES or len(conn) != 2:
                continue
            n1, n2 = conn
            x1, y1 = nodes[n1]; x2, y2 = nodes[n2]
            X1, Y1 = deformed_coords[n1]; X2, Y2 = deformed_coords[n2]
            L0 = math.sqrt((x2-x1)*(x2-x1)+(y2-y1)*(y2-y1))
            L1 = math.sqrt((X2-X1)*(X2-X1)+(Y2-Y1)*(Y2-Y1))
            if L0 <= 1.0e-30:
                score = 1.0e30
            else:
                ratio = max(L1/L0, 1.0e-30)
                score = abs(math.log(ratio))
            rows.append((score, eid, L0, L1))
        rows.sort(reverse=True)
        selected = set()
        for score, eid, L0, L1 in rows:
            ratio = L1/max(L0, 1.0e-30)
            if ratio >= threshold or ratio <= 1.0/max(threshold,1.0e-30):
                selected.add(eid)
            if len(selected) >= int(max_count):
                break
        if not selected:
            for score, eid, L0, L1 in rows[:min(int(max_count), len(rows))]:
                if score > 1.0e-6:
                    selected.add(eid)
        return selected


    def find_target_part_and_instance(lines, target_instance_upper):
        in_assembly = False
        for line in lines:
            if not is_keyword_line(line):
                continue
            attrs = parse_attrs(line)
            kw = attrs["__keyword__"]
            if kw == "*ASSEMBLY":
                in_assembly = True
            elif kw == "*END ASSEMBLY":
                in_assembly = False
            elif in_assembly and kw == "*INSTANCE":
                name = attrs.get("name", "")
                part = attrs.get("part", "")
                if name.upper() == target_instance_upper:
                    return part, name
        raise RuntimeError("Could not find target instance in input: " + target_instance_upper)


    def collect_target_model(text, target_part, target_instance):
        lines = normalize_newlines(text).split("\n")
        nodes = {}
        elements = {}
        element_types = {}
        element_headers = {}
        elsets = {}
        nsets = {}

        current_part = None
        in_assembly = False
        i = 0
        while i < len(lines):
            line = lines[i]
            if not is_keyword_line(line):
                i += 1
                continue
            attrs = parse_attrs(line)
            kw = attrs["__keyword__"]
            j = i + 1
            while j < len(lines) and not is_keyword_line(lines[j]):
                j += 1
            data = lines[i + 1:j]

            if kw == "*PART":
                current_part = attrs.get("name", "")
            elif kw == "*END PART":
                current_part = None
            elif kw == "*ASSEMBLY":
                in_assembly = True
            elif kw == "*END ASSEMBLY":
                in_assembly = False
            elif kw == "*NODE" and current_part and current_part.upper() == target_part.upper():
                for row in data:
                    s = row.strip()
                    if not s or s.startswith("**"):
                        continue
                    parts = [p.strip() for p in row.split(",")]
                    if len(parts) >= 3:
                        lab = int(parts[0])
                        nodes[lab] = (float_token(parts[1]), float_token(parts[2]))
            elif kw == "*ELEMENT" and current_part and current_part.upper() == target_part.upper():
                etype = attrs.get("type", "").upper()
                for row in data:
                    s = row.strip()
                    if not s or s.startswith("**"):
                        continue
                    parts = [p.strip() for p in row.split(")")]
                    # Correct for ordinary comma-separated lines.
                    parts = [p.strip() for p in row.split(",") if p.strip()]
                    if len(parts) >= 3:
                        eid = int(parts[0])
                        conn = tuple([int(p) for p in parts[1:]])
                        elements[eid] = conn
                        element_types[eid] = etype
                        element_headers[eid] = line
            elif kw == "*ELSET":
                inst = attrs.get("instance", "")
                applies = False
                if current_part and current_part.upper() == target_part.upper():
                    applies = True
                elif in_assembly and inst and inst.upper() == target_instance.upper():
                    applies = True
                if applies:
                    name = attrs.get("elset", "")
                    if name:
                        elsets[name.upper()] = set(parse_int_set_data(line, data))
            elif kw == "*NSET":
                inst = attrs.get("instance", "")
                applies = False
                if current_part and current_part.upper() == target_part.upper():
                    applies = True
                elif in_assembly and inst and inst.upper() == target_instance.upper():
                    applies = True
                if applies:
                    name = attrs.get("nset", "")
                    if name:
                        nsets[name.upper()] = set(parse_int_set_data(line, data))
            i = j

        if not nodes:
            raise RuntimeError("No target-part nodes were parsed.")
        if not elements:
            raise RuntimeError("No target-part elements were parsed.")
        return lines, nodes, elements, element_types, element_headers, elsets, nsets

    # -----------------------------------------------------------------------------
    # Hotspot detection and remesh generation
    # -----------------------------------------------------------------------------
    def parse_hotspots(msg_path, instance_upper):
        nodes = set()
        elements = set()
        if not os.path.exists(msg_path):
            return nodes, elements
        text = normalize_newlines(read_text(msg_path))
        inst_re = re.escape(instance_upper)

        for m in re.finditer(r"(?:NODE|node)\s+(?:NUMBER\s+)?(\d+)(?:\s+OF\s+INSTANCE\s+([A-Za-z0-9_\-]+))?", text):
            lab = int(m.group(1))
            inst = m.group(2)
            if inst is None or inst.upper() == instance_upper:
                nodes.add(lab)
        for m in re.finditer(r"(?:ELEMENT|element)(?:\s+NUMBER)?\s+(\d+)(?:\s+OF\s+INSTANCE\s+([A-Za-z0-9_\-]+))?", text):
            lab = int(m.group(1))
            inst = m.group(2)
            if inst is None or inst.upper() == instance_upper:
                elements.add(lab)
        return nodes, elements


    def build_adjacency(elements):
        node_to_elems = {}
        elem_neighbors = dict((eid, set()) for eid in elements)
        for eid, conn in elements.items():
            for n in conn:
                node_to_elems.setdefault(n, set()).add(eid)
        for eids in node_to_elems.values():
            eids_list = list(eids)
            for e in eids_list:
                elem_neighbors[e].update(eids)
                if e in elem_neighbors[e]:
                    elem_neighbors[e].remove(e)
        return node_to_elems, elem_neighbors


    def select_refine_elements(elements, element_types, hotspot_nodes, hotspot_elements,
                               hotspot_only, rings):
        line_elems = set()
        for eid, conn in elements.items():
            if element_types.get(eid, "").upper() in TARGET_ELEMENT_TYPES and len(conn) == 2:
                line_elems.add(eid)
        if not line_elems:
            raise RuntimeError("No two-node SAX1 elements were found in target part.")

        if not hotspot_only:
            return line_elems, False

        node_to_elems, neighbors = build_adjacency(elements)
        selected = set([e for e in hotspot_elements if e in line_elems])
        for n in hotspot_nodes:
            selected.update([e for e in node_to_elems.get(n, set()) if e in line_elems])
        if not selected:
            return line_elems, True

        frontier = set(selected)
        for _ in range(int(max(rings, 0))):
            nxt = set()
            for eid in frontier:
                nxt.update([e for e in neighbors.get(eid, set()) if e in line_elems])
            nxt -= selected
            selected.update(nxt)
            frontier = nxt
            if not frontier:
                break
        return selected, False


    def build_refined_mesh(nodes, elements, element_types, deformed_coords,
                           selected_refine, refine_factor, fallback_factor, fallback_all):
        new_nodes = dict(deformed_coords)
        parent_to_children = {}
        parent_to_midnodes = {}
        child_connectivity = {}

        next_node = max(nodes.keys()) + 1
        next_elem = max(elements.keys()) + 1

        for eid in sorted(elements.keys()):
            conn = elements[eid]
            etype = element_types.get(eid, "").upper()
            if etype in TARGET_ELEMENT_TYPES and len(conn) == 2:
                if fallback_all:
                    factor = int(max(fallback_factor, 1))
                elif eid in selected_refine:
                    factor = int(max(refine_factor, 1))
                else:
                    factor = 1
                n1, n2 = conn
                x1, y1 = deformed_coords[n1]
                x2, y2 = deformed_coords[n2]
                chain = [n1]
                mids = []
                for k in range(1, factor):
                    a = float(k) / float(factor)
                    lab = next_node
                    next_node += 1
                    new_nodes[lab] = ((1.0 - a) * x1 + a * x2, (1.0 - a) * y1 + a * y2)
                    chain.append(lab)
                    mids.append(lab)
                chain.append(n2)
                children = []
                for k in range(factor):
                    ceid = eid if k == 0 else next_elem
                    if k > 0:
                        next_elem += 1
                    children.append(ceid)
                    child_connectivity[ceid] = (chain[k], chain[k + 1])
                parent_to_children[eid] = children
                parent_to_midnodes[eid] = mids
            else:
                parent_to_children[eid] = [eid]
                parent_to_midnodes[eid] = []
                child_connectivity[eid] = conn

        return new_nodes, parent_to_children, parent_to_midnodes, child_connectivity


    def filter_short_parent_refinement(elements, element_types, deformed_coords,
                                       selected_refine, refine_factor,
                                       minimum_child_ratio=1.0):
        lengths = {}
        for eid, conn in elements.items():
            if (element_types.get(eid, '').upper() not in TARGET_ELEMENT_TYPES or
                    len(conn) != 2):
                continue
            n1, n2 = conn
            x1, y1 = deformed_coords[n1]
            x2, y2 = deformed_coords[n2]
            lengths[eid] = math.sqrt((x2 - x1) * (x2 - x1) +
                                     (y2 - y1) * (y2 - y1))
        if not lengths:
            raise RuntimeError('Cannot apply minimum-child remesh guard without SAX1 lengths')
        existing_minimum = min(lengths.values())
        minimum_child = existing_minimum * float(minimum_child_ratio)
        factor = int(max(refine_factor, 1))
        retained = set()
        skipped = []
        for eid in sorted(selected_refine):
            parent_length = lengths.get(eid)
            if parent_length is None or factor <= 1:
                retained.add(eid)
                continue
            prospective_child = parent_length / float(factor)
            if prospective_child + 1.0e-15 < minimum_child:
                skipped.append({
                    'parent_element': int(eid),
                    'parent_length': parent_length,
                    'prospective_child_length': prospective_child,
                })
            else:
                retained.add(eid)
        audit = {
            'policy': 'NO_CHILD_SHORTER_THAN_EXISTING_SOLVABLE_MINIMUM',
            'minimum_child_to_existing_minimum_ratio': float(minimum_child_ratio),
            'existing_minimum_line_element_length': existing_minimum,
            'minimum_allowed_refined_child_length': minimum_child,
            'requested_parent_count': len(selected_refine),
            'retained_parent_count': len(retained),
            'skipped_parent_count': len(skipped),
            'skipped_parents': skipped,
        }
        return retained, audit

    # -----------------------------------------------------------------------------
    # ODB field extraction
    # -----------------------------------------------------------------------------
    def get_deformed_coordinates(odb, frame, instance_name):
        inst = odb.rootAssembly.instances[instance_name.upper()]
        base = dict((int(n.label), tuple(n.coordinates)) for n in inst.nodes)
        out = {}

        if "COORD" in frame.fieldOutputs:
            coord_field = frame.fieldOutputs["COORD"]
            coord_subset = coord_field.getSubset(region=inst)
            for value in coord_subset.values:
                d = value.data
                out[int(value.nodeLabel)] = (float(d[0]), float(d[1]))

        u_map = {}
        if "U" in frame.fieldOutputs:
            displacement_field = frame.fieldOutputs["U"]
            displacement_subset = displacement_field.getSubset(region=inst)
            for value in displacement_subset.values:
                d = value.data
                u_map[int(value.nodeLabel)] = (float(d[0]), float(d[1]))

        for lab, coord in base.items():
            if lab in out:
                continue
            u = u_map.get(lab, (0.0, 0.0))
            out[lab] = (float(coord[0]) + u[0], float(coord[1]) + u[1])
        return out


    def collect_element_field(frame, field_name, instance_name, vector=False):
        result = {}
        if field_name not in frame.fieldOutputs:
            return result
        temp = {}
        field = frame.fieldOutputs[field_name]
        for value in field.values:
            try:
                if value.instance.name.upper() != instance_name.upper():
                    continue
            except Exception:
                pass
            if not hasattr(value, "elementLabel"):
                continue
            eid = int(value.elementLabel)
            sp = 1
            try:
                if value.sectionPoint is not None:
                    sp = int(value.sectionPoint.number)
            except Exception:
                sp = 1
            key = (eid, sp)
            if vector:
                data = tuple([float(x) for x in value.data])
            else:
                data = (safe_scalar(value.data),)
            temp.setdefault(key, []).append(data)
        for key, vals in temp.items():
            avg = average_vectors(vals)
            result[key] = avg if vector else avg[0]
        return result

    # -----------------------------------------------------------------------------
    # Input transformation
    # -----------------------------------------------------------------------------
    def expanded_elset(original, parent_to_children):
        out = []
        for eid in sorted(original):
            out.extend(parent_to_children.get(eid, [eid]))
        return sorted(set(out))


    def expanded_nset(original, elements, parent_to_midnodes, expanded_same_name_eids, child_connectivity):
        out = set(original)
        # If both endpoints of a refined old element were in the set, include all
        # new intermediate nodes so continuous BC/measurement sets remain continuous.
        for eid, mids in parent_to_midnodes.items():
            conn = elements[eid]
            if len(conn) >= 2 and conn[0] in original and conn[1] in original:
                out.update(mids)
        if expanded_same_name_eids is not None:
            for eid in expanded_same_name_eids:
                out.update(child_connectivity.get(eid, ()))
        return sorted(out)


    def strip_existing_state_initial_conditions(lines):
        out = []
        i = 0
        while i < len(lines):
            line = lines[i]
            if is_keyword_line(line):
                attrs = parse_attrs(line)
                if attrs["__keyword__"] == "*INITIAL CONDITIONS":
                    typ = str(attrs.get("type", "")).upper()
                    if typ in ["STRESS", "HARDENING", "PLASTIC STRAIN"]:
                        i += 1
                        while i < len(lines) and not is_keyword_line(lines[i]):
                            i += 1
                        continue
            out.append(line)
            i += 1
        return out


    def transform_input(template_text, target_part, target_instance,
                        new_nodes, elements, element_types, parent_to_children,
                        parent_to_midnodes, child_connectivity, original_elsets,
                        state_elset_defs, initial_condition_lines,
                        nset_additions=None, exact_nset_names=None):
        lines = normalize_newlines(template_text).split("\n")
        lines = strip_existing_state_initial_conditions(lines)
        out = []
        current_part = None
        in_assembly = False
        node_written = False

        # Precompute expanded elsets by name for matching nsets.
        expanded_sets = {}
        for name, vals in original_elsets.items():
            expanded_sets[name] = expanded_elset(vals, parent_to_children)
        exact_nset_names = set(str(name).upper() for name in (exact_nset_names or []))

        i = 0
        while i < len(lines):
            line = lines[i]
            if not is_keyword_line(line):
                out.append(line)
                i += 1
                continue
            attrs = parse_attrs(line)
            kw = attrs["__keyword__"]
            j = i + 1
            while j < len(lines) and not is_keyword_line(lines[j]):
                j += 1
            data = lines[i + 1:j]

            if kw == "*PART":
                current_part = attrs.get("name", "")
                out.append(line)
                out.extend(data)
            elif kw == "*END PART":
                out.append(line)
                out.extend(data)
                current_part = None
            elif kw == "*ASSEMBLY":
                in_assembly = True
                out.append(line)
                out.extend(data)
            elif kw == "*END ASSEMBLY":
                # Insert per-parent assembly elsets before closing the assembly.
                out.extend(state_elset_defs)
                out.append(line)
                out.extend(data)
                in_assembly = False
            elif kw == "*NODE" and current_part and current_part.upper() == target_part.upper():
                if not node_written:
                    out.append(line)
                    for lab in sorted(new_nodes.keys()):
                        x, y = new_nodes[lab]
                        out.append("{0}, {1:.16e}, {2:.16e}".format(lab, x, y))
                    node_written = True
                # Skip any additional target-part node blocks.
            elif kw == "*ELEMENT" and current_part and current_part.upper() == target_part.upper():
                etype = attrs.get("type", "").upper()
                out.append(line)
                for row in data:
                    s = row.strip()
                    if not s or s.startswith("**"):
                        if s.startswith("**"):
                            out.append(row)
                        continue
                    parts = [p.strip() for p in row.split(",") if p.strip()]
                    if len(parts) < 3:
                        out.append(row)
                        continue
                    eid = int(parts[0])
                    if eid not in parent_to_children:
                        out.append(row)
                        continue
                    for child in parent_to_children[eid]:
                        conn = child_connectivity[child]
                        out.append("{0}, {1}".format(child, ", ".join([str(n) for n in conn])))
            elif kw == "*ELSET":
                inst = attrs.get("instance", "")
                applies = ((current_part and current_part.upper() == target_part.upper()) or
                           (in_assembly and inst and inst.upper() == target_instance.upper()))
                if applies:
                    name = attrs.get("elset", "")
                    original = parse_int_set_data(line, data)
                    vals = expanded_elset(set(original), parent_to_children)
                    out.append(remove_generate_from_header(line))
                    out.extend(format_int_list(vals))
                else:
                    out.append(line)
                    out.extend(data)
            elif kw == "*NSET":
                inst = attrs.get("instance", "")
                applies = ((current_part and current_part.upper() == target_part.upper()) or
                           (in_assembly and inst and inst.upper() == target_instance.upper()))
                if applies:
                    name = attrs.get("nset", "")
                    original = set(parse_int_set_data(line, data))
                    if str(name).upper() in exact_nset_names:
                        vals = sorted(original)
                    else:
                        same = expanded_sets.get(name.upper(), None)
                        vals = expanded_nset(original, elements, parent_to_midnodes, same, child_connectivity)
                        if nset_additions is not None:
                            vals = sorted(set(vals) | set(nset_additions.get(str(name).upper(), set())))
                    out.append(remove_generate_from_header(line))
                    out.extend(format_int_list(vals))
                else:
                    out.append(line)
                    out.extend(data)
            else:
                out.append(line)
                out.extend(data)
            i = j

        # Insert initial conditions immediately before the first step.
        first_step = None
        for idx, line in enumerate(out):
            if is_keyword_line(line) and parse_attrs(line)["__keyword__"] == "*STEP":
                first_step = idx
                break
        if first_step is None:
            raise RuntimeError("No *STEP was found in transformed input.")
        if initial_condition_lines:
            out[first_step:first_step] = initial_condition_lines

        return "\n".join(out) + "\n"


    def nearest_section_value(table, parent, sp, default):
        available = sorted([ksp for (eid, ksp) in table.keys() if eid == parent])
        if not available:
            return default
        if (parent, sp) in table:
            return table[(parent, sp)]
        nearest = min(available, key=lambda x: abs(x - sp))
        return table[(parent, nearest)]


    def build_state_tables(parent_to_children, peeq, stress, instance_name, state_mode):
        state_elsets = []
        hardening_lines = []
        stress_lines = []

        parent_ids = sorted(parent_to_children.keys())
        for parent in parent_ids:
            peeq_sps = sorted([sp for (eid, sp) in peeq.keys() if eid == parent])
            stress_sps = sorted([sp for (eid, sp) in stress.keys() if eid == parent])
            peeq_max = max([abs(float(peeq[(parent, sp)])) for sp in peeq_sps]) if peeq_sps else 0.0
            stress_max = 0.0
            for sp in stress_sps:
                vec = tuple(stress[(parent, sp)])
                if vec:
                    stress_max = max(stress_max, max([abs(float(v)) for v in vec]))

            use_peeq = state_mode in ["HARDENING_ONLY", "STRESS_HARDENING"] and peeq_max > PEEQ_WRITE_TOL
            use_stress = state_mode == "STRESS_HARDENING" and stress_max > STRESS_WRITE_TOL
            if not use_peeq and not use_stress:
                continue

            set_name = "{0}{1}".format(STATE_ELSET_PREFIX, str(parent))
            state_elsets.append("*Elset, elset={0}, instance={1}".format(set_name, instance_name))
            state_elsets.extend(format_int_list(parent_to_children[parent]))

            # For shell SECTION POINTS, Abaqus expects values at all section points
            # within an element once this initial condition is used.  Use the largest
            # section-point number present in S/PEEQ and fill absent points from the
            # nearest available source section point.
            max_sp = max(peeq_sps + stress_sps) if (peeq_sps or stress_sps) else 1
            if use_peeq:
                for sp in range(1, max_sp + 1):
                    val = float(nearest_section_value(peeq, parent, sp, 0.0))
                    hardening_lines.append("{0}, {1}, {2:.16e}".format(set_name, sp, val))
            if use_stress:
                for sp in range(1, max_sp + 1):
                    vec = nearest_section_value(stress, parent, sp, (0.0, 0.0, 0.0))
                    vals = list(tuple(vec)[:3])
                    while len(vals) < 3:
                        vals.append(0.0)
                    stress_lines.append("{0}, {1}, {2:.16e}, {3:.16e}, {4:.16e}".format(
                        set_name, sp, vals[0], vals[1], vals[2]))

        initial = []
        if hardening_lines:
            initial.append("** V60 actual ODB PEEQ mapped as initial hardening")
            initial.append("*Initial Conditions, type=HARDENING, section points")
            initial.extend(hardening_lines)
        if stress_lines:
            initial.append("** V60 mapped initial stress state")
            initial.append("*Initial Conditions, type=STRESS, section points")
            initial.extend(stress_lines)
        return state_elsets, initial, len(hardening_lines), len(stress_lines)

    # -----------------------------------------------------------------------------
    # JSON-controlled AZ uniform arc-length remesh
    # -----------------------------------------------------------------------------
    def element_set_signature(eid, elsets):
        return tuple(sorted([name for name, values in elsets.items() if int(eid) in values]))


    def orient_chain_to_source_element_connectivity(ordered_elements, ordered_nodes,
                                                     elements):
        """Orient a continuous line chain to the source SAX1 connectivity.

        ``order_open_line_chain`` starts from the numerically smaller endpoint,
        which is deterministic but unrelated to the shell SPOS/SNEG orientation.
        Reusing that arbitrary traversal for remeshed child connectivity can flip
        the physical pressure normal while leaving the surface side token
        unchanged.  A valid pressure chain must have one consistent source-element
        direction; reverse the whole traversal when necessary and reject mixed
        source orientations instead of guessing.
        """
        aligned = 0
        reversed_count = 0
        for index, eid in enumerate(ordered_elements):
            traversal = (int(ordered_nodes[index]), int(ordered_nodes[index + 1]))
            source = tuple(int(value) for value in elements[int(eid)])
            if source == traversal:
                aligned += 1
            elif source == (traversal[1], traversal[0]):
                reversed_count += 1
            else:
                raise RuntimeError(
                    'Ordered AZ chain connectivity does not match source element %s: traversal=%r source=%r' %
                    (eid, traversal, source))
        if aligned and reversed_count:
            raise RuntimeError(
                'AZ source element connectivity is mixed along one open chain: aligned=%d reversed=%d' %
                (aligned, reversed_count))
        was_reversed = bool(reversed_count)
        if was_reversed:
            ordered_elements = list(reversed(ordered_elements))
            ordered_nodes = list(reversed(ordered_nodes))
        audit = {
            'policy': 'MATCH_SOURCE_SAX1_CONNECTIVITY_FOR_PHYSICAL_SURFACE_NORMAL',
            'initial_aligned_element_count': int(aligned),
            'initial_reversed_element_count': int(reversed_count),
            'whole_chain_reversed': was_reversed,
            'final_aligned_element_count': len(ordered_elements),
        }
        return ordered_elements, ordered_nodes, audit


    def split_az_chain_into_preserved_spans(ordered_elements, ordered_nodes,
                                            elements, all_elements, elsets):
        az_ids = set(ordered_elements)
        node_to_all = {}
        for eid, conn in all_elements.items():
            for node in conn:
                node_to_all.setdefault(node, set()).add(eid)
        boundary_indices = set([0, len(ordered_elements)])
        # Preserve endpoints and every node connected to a non-AZ element.
        for idx, node in enumerate(ordered_nodes):
            if idx == 0 or idx == len(ordered_nodes) - 1:
                boundary_indices.add(idx)
            elif any(eid not in az_ids for eid in node_to_all.get(node, set())):
                boundary_indices.add(idx)
        # Preserve every element-set membership boundary so sections, surfaces,
        # and named regions remain exact after redistribution.
        previous = element_set_signature(ordered_elements[0], elsets)
        for idx in range(1, len(ordered_elements)):
            current = element_set_signature(ordered_elements[idx], elsets)
            if current != previous:
                boundary_indices.add(idx)
            previous = current
        cuts = sorted(boundary_indices)
        spans = []
        for i in range(len(cuts) - 1):
            a = cuts[i]
            b = cuts[i + 1]
            parent_elements = ordered_elements[a:b]
            span_nodes = ordered_nodes[a:b + 1]
            if not parent_elements:
                continue
            signatures = set([element_set_signature(eid, elsets) for eid in parent_elements])
            if len(signatures) != 1:
                raise RuntimeError('AZ preserved span still contains mixed Elset signatures')
            spans.append({
                'start_index': a,
                'end_index': b,
                'parent_elements': list(parent_elements),
                'source_nodes': list(span_nodes),
                'signature': list(next(iter(signatures))),
            })
        return spans


    def build_uniform_az_overrides(new_nodes, elements, element_types,
                                   child_connectivity, parent_to_children,
                                   parent_to_midnodes, deformed_coords, elsets,
                                   az_element_ids, reference_size, az_spec):
        ordered_elements, ordered_nodes = order_open_line_chain(elements, az_element_ids)
        ordered_elements, ordered_nodes, chain_orientation_audit = (
            orient_chain_to_source_element_connectivity(
                ordered_elements, ordered_nodes, elements))
        spans = split_az_chain_into_preserved_spans(
            ordered_elements, ordered_nodes, elements, elements, elsets)
        for span in spans:
            span['source_chain_orientation'] = dict(chain_orientation_audit)
        # Remove legacy unchanged AZ elements before inserting redistributed spans.
        for eid in az_element_ids:
            child_connectivity.pop(int(eid), None)
        next_node = max(new_nodes.keys()) + 1
        next_elem = max(max(elements.keys()), max(child_connectivity.keys()) if child_connectivity else 0) + 1
        scale = float(az_spec.get('target_size_scale', 1.0))
        target_size = float(reference_size) * scale
        allow_coarsening = bool(az_spec.get('allow_coarsening_below_job3_count', False))
        preserve_vertices = bool(az_spec.get(
            'preserve_source_polyline_vertices', True))
        uniform_map = []
        all_az_children = []
        added_nodes_by_span = []
        for span_index, span in enumerate(spans):
            parents = list(span['parent_elements'])
            source_nodes = list(span['source_nodes'])
            source_points = [deformed_coords[node] for node in source_nodes]
            cumulative = [0.0]
            for i in range(1, len(source_points)):
                x0, y0 = source_points[i - 1]
                x1, y1 = source_points[i]
                cumulative.append(cumulative[-1] + math.sqrt((x1 - x0) ** 2 + (y1 - y0) ** 2))
            span_length = cumulative[-1]
            new_count = target_uniform_element_count(
                span_length, target_size, len(parents), allow_coarsening)
            if new_count < len(parents):
                raise RuntimeError('AZ uniform remesh attempted to coarsen a preserved span')
            added = []
            if preserve_vertices:
                # Moving existing polyline vertices to globally uniform arc-length
                # stations shortcuts curved accepted geometry.  Preserve every
                # accepted source vertex exactly and distribute only newly required
                # nodes inside existing straight parent segments.  Allocate each
                # extra split to the currently longest prospective child.
                segment_lengths = [
                    cumulative[i + 1] - cumulative[i]
                    for i in range(len(source_points) - 1)
                ]
                subdivisions = [1] * len(segment_lengths)
                while sum(subdivisions) < new_count:
                    split_index = max(
                        range(len(segment_lengths)),
                        key=lambda idx: segment_lengths[idx] /
                        float(subdivisions[idx]))
                    subdivisions[split_index] += 1
                labels = [source_nodes[0]]
                positions = [source_points[0]]
                for segment_index, count in enumerate(subdivisions):
                    x0, y0 = source_points[segment_index]
                    x1, y1 = source_points[segment_index + 1]
                    for local_index in range(1, count + 1):
                        fraction = local_index / float(count)
                        if local_index == count:
                            label = source_nodes[segment_index + 1]
                        else:
                            label = next_node
                            added.append(next_node)
                            next_node += 1
                        labels.append(label)
                        positions.append((
                            x0 + fraction * (x1 - x0),
                            y0 + fraction * (y1 - y0)))
            else:
                positions = uniform_positions_on_polyline(source_points, new_count)
                old_internal = source_nodes[1:-1]
                needed_internal = new_count - 1
                labels = [source_nodes[0]] + list(old_internal)
                while len(labels) - 1 < needed_internal:
                    labels.append(next_node)
                    added.append(next_node)
                    next_node += 1
                labels.append(source_nodes[-1])
            if len(labels) != new_count + 1:
                raise RuntimeError('AZ uniform node-label allocation mismatch')
            for label, xy in zip(labels, positions):
                new_nodes[int(label)] = tuple(xy)
            child_ids = list(parents)
            while len(child_ids) < new_count:
                child_ids.append(next_elem)
                next_elem += 1
            representative = parents[0]
            parent_to_children[representative] = list(child_ids)
            parent_to_midnodes[representative] = list(labels[1:-1])
            for parent in parents[1:]:
                parent_to_children[parent] = []
                parent_to_midnodes[parent] = []
            for child, a, b in zip(child_ids, labels[:-1], labels[1:]):
                child_connectivity[int(child)] = (int(a), int(b))
            all_az_children.extend(child_ids)
            added_nodes_by_span.append(added)
            uniform_map.append({
                'span_index': span_index,
                'source_anchor_nodes': [int(source_nodes[0]), int(source_nodes[-1])],
                'source_parent_elements': [int(x) for x in parents],
                'source_node_labels': [int(x) for x in source_nodes],
                'representative_parent': int(representative),
                'children': [int(x) for x in child_ids],
                'new_node_labels': [int(x) for x in labels],
                'added_node_labels': [int(x) for x in added],
                'source_arc_length': float(span_length),
                'old_element_count': len(parents),
                'new_element_count': int(new_count),
                'source_polyline_vertices_preserved': preserve_vertices,
                'element_set_signature': list(span['signature']),
            })
        return uniform_map, all_az_children, added_nodes_by_span


    def az_pressure_region_elsets_from_input(inp_text, expected_count=15):
        lines = normalize_newlines(inp_text).split('\n')
        found = {}
        i = 0
        rx = re.compile(r'^AZ_p_surface_(\d+)$', re.I)
        while i < len(lines):
            st = lines[i].strip()
            if not st.lower().startswith('*surface'):
                i += 1
                continue
            attrs = parse_attrs(st)
            name = attrs.get('name')
            rows = []
            j = i + 1
            while j < len(lines) and not lines[j].lstrip().startswith('*'):
                row = lines[j].strip()
                if row and not row.startswith('**'):
                    parts = [x.strip() for x in row.split(',')]
                    if len(parts) >= 2 and parts[0]:
                        rows.append((parts[0], parts[1].upper()))
                j += 1
            m = rx.match(str(name or ''))
            if m:
                if len(rows) != 1:
                    raise RuntimeError('AZ local pressure surface must have one region row: %s %r' % (name, rows))
                found[int(m.group(1))] = rows[0][0]
            i = j
        expected = list(range(1, int(expected_count) + 1))
        if sorted(found.keys()) != expected:
            raise RuntimeError('AZ pressure-surface sequence mismatch for uniform remesh: expected=%r found=%r' % (expected, sorted(found.keys())))
        return [found[i] for i in expected]


    def job3_az_reference_size_from_region_union(job3_path, target_instance, region_names):
        text = read_text(job3_path)
        lines = normalize_newlines(text).split('\n')
        try:
            target_part, target_instance_exact = find_target_part_and_instance(
                lines, str(target_instance).upper())
        except Exception:
            inferred = infer_target_instance(lines)
            target_part, target_instance_exact = find_target_part_and_instance(
                lines, str(inferred).upper())
        _, nodes, elements, element_types, element_headers, elsets, nsets = collect_target_model(
            text, target_part, target_instance_exact)
        ids = set()
        exact_regions = []
        for name in region_names:
            key = str(name).upper()
            vals = elsets.get(key)
            if not vals:
                raise RuntimeError('Immutable Job-3 local AZ region Elset missing: ' + str(name))
            ids.update(vals)
            exact_regions.append(name)
        ordered_elements, ordered_nodes = order_open_line_chain(elements, ids)
        total = 0.0
        for eid in ordered_elements:
            a, b = elements[eid]
            x0, y0 = nodes[a]
            x1, y1 = nodes[b]
            total += math.sqrt((x1 - x0) ** 2 + (y1 - y0) ** 2)
        return {
            'reference_input': os.path.abspath(job3_path),
            'reference_region_elsets': exact_regions,
            'reference_element_count': len(ordered_elements),
            'reference_total_length': total,
            'reference_mean_element_length': total / float(len(ordered_elements)),
        }


    def job3_az_reference_size(job3_path, target_instance, az_set_name):
        text = read_text(job3_path)
        lines = normalize_newlines(text).split('\n')
        try:
            target_part, target_instance_exact = find_target_part_and_instance(
                lines, str(target_instance).upper())
        except Exception:
            inferred = infer_target_instance(lines)
            target_part, target_instance_exact = find_target_part_and_instance(
                lines, str(inferred).upper())
        _, nodes, elements, element_types, element_headers, elsets, nsets = collect_target_model(
            text, target_part, target_instance_exact)
        az_ids = elsets.get(str(az_set_name).upper())
        if not az_ids:
            raise RuntimeError('Immutable Job-3 AZ reference Elset missing: ' + str(az_set_name))
        ordered_elements, ordered_nodes = order_open_line_chain(elements, az_ids)
        total = 0.0
        for eid in ordered_elements:
            a, b = elements[eid]
            x0, y0 = nodes[a]
            x1, y1 = nodes[b]
            total += math.sqrt((x1 - x0) ** 2 + (y1 - y0) ** 2)
        return {
            'reference_input': os.path.abspath(job3_path),
            'reference_length_set': az_set_name,
            'reference_total_length': total,
            'reference_element_count': len(ordered_elements),
            'reference_mean_element_length': total / float(len(ordered_elements)),
        }


    def nset_uniform_additions(nsets, uniform_spans):
        additions = dict((name, set()) for name in nsets.keys())
        for span in uniform_spans:
            old_nodes = set(span['source_node_labels'])
            new_nodes = set(span['new_node_labels'])
            for name, original in nsets.items():
                if old_nodes.issubset(set(original)):
                    additions.setdefault(name, set()).update(new_nodes)
        return additions

    # -----------------------------------------------------------------------------
    # Main
    # -----------------------------------------------------------------------------
    def write_result(path, values):
        lines = []
        for key in sorted(values.keys()):
            lines.append("{0}={1}".format(key, values[key]))
        write_text(path, "\n".join(lines) + "\n")


    def main():
        if len(sys.argv) < 4:
            print("Usage:")
            print("  abaqus python v60_auto_remesh_from_failed_odb.py source_job template_inp output_job [refine_factor] [state_mode] [instance]")
            sys.exit(1)

        source_job = sys.argv[1]
        template_inp = sys.argv[2]
        output_job = sys.argv[3]
        refine_factor = int(sys.argv[4]) if len(sys.argv) > 4 else DEFAULT_REFINE_FACTOR
        state_mode = sys.argv[5].upper() if len(sys.argv) > 5 else DEFAULT_STATE_MODE
        target_instance_arg = sys.argv[6] if len(sys.argv) > 6 else DEFAULT_TARGET_INSTANCE

        if state_mode not in ["RESET_ONLY", "HARDENING_ONLY", "STRESS_HARDENING"]:
            raise RuntimeError("Unknown state_mode: " + state_mode)
        odb_path = source_job + ".odb"
        msg_path = source_job + ".msg"
        if not os.path.exists(odb_path):
            raise RuntimeError("Source ODB not found: " + odb_path)
        if not os.path.exists(template_inp):
            raise RuntimeError("Template input not found: " + template_inp)

        # OXH is solver-only and stage-local. Strip its complete blocks before
        # remesh keyword reconstruction; reconstruction may otherwise discard
        # BEGIN comments while retaining END comments and corrupt the next stage.
        template_text = outer_x_hold_strip(read_text(template_inp))
        template_lines = normalize_newlines(template_text).split("\n")
        if str(target_instance_arg).upper() == "AUTO":
            target_instance_arg = infer_target_instance(template_lines)
        target_instance_upper = str(target_instance_arg).upper()
        target_part, target_instance_input = find_target_part_and_instance(template_lines, target_instance_upper)
        policy_config = load_policy_config()
        assert_strict_frame_files(source_job, policy_config)
        exact_nset_names = set(str(name).upper() for name in policy_config.get(
            'remesh_exact_nset_names', ['SET-23']))
        if 'SET-23' not in exact_nset_names:
            raise RuntimeError('R41 requires SET-23 in remesh_exact_nset_names')
        az_remesh_spec = remesh_spec('AZ', policy_config)
        lines, nodes, elements, element_types, element_headers, elsets, nsets = collect_target_model(
            template_text, target_part, target_instance_input)

        odb = openOdb(odb_path, readOnly=True)
        try:
            step_name, frame_index, frame, progress = choose_source_step_frame(odb, source_job)
            frame_value = float(frame.frameValue)
            deformed = get_deformed_coordinates(odb, frame, target_instance_input)
            stress = collect_element_field(frame, "S", target_instance_input, vector=True)
            peeq = collect_element_field(frame, "PEEQ", target_instance_input, vector=False)
        finally:
            odb.close()

        hotspot_nodes, hotspot_elements = parse_hotspots(msg_path, target_instance_upper)
        selected, fallback_all = select_refine_elements(
            elements, element_types, hotspot_nodes, hotspot_elements,
            HOTSPOT_ONLY, HOTSPOT_ADJACENCY_RINGS)
        # The legacy fallback refined the entire model when no explicit error label
        # was present. V60 instead resets all coordinates but refines only the most
        # stretched parent elements, avoiding exponential mesh growth.
        if fallback_all:
            selected = select_stretch_fallback(nodes, elements, element_types, deformed)
            fallback_all = False
        # Cap hotspot expansion so convergence-residual node mentions in the .msg
        # cannot accidentally refine most of the model. Keep the most stretched
        # selected parents when the cap is exceeded.
        MAX_REFINED_PARENTS = 160
        if len(selected) > MAX_REFINED_PARENTS:
            ranked = []
            for eid in selected:
                conn = elements.get(eid, ())
                if len(conn) != 2:
                    continue
                n1, n2 = conn
                x1, y1 = nodes[n1]; x2, y2 = nodes[n2]
                X1, Y1 = deformed[n1]; X2, Y2 = deformed[n2]
                L0 = math.sqrt((x2-x1)*(x2-x1)+(y2-y1)*(y2-y1))
                L1 = math.sqrt((X2-X1)*(X2-X1)+(Y2-Y1)*(Y2-Y1))
                score = abs(math.log(max(L1/max(L0,1.0e-30),1.0e-30)))
                ranked.append((score,eid))
            ranked.sort(reverse=True)
            selected = set([eid for score,eid in ranked[:MAX_REFINED_PARENTS]])
        factor_local = max(refine_factor, HOTSPOT_REFINE_FACTOR)
        az_set_name = str(az_remesh_spec.get('reference_length_set', 'AZ_L_sur_TOTAL'))
        az_source_mode = str(az_remesh_spec.get('reference_length_source_mode', 'SINGLE_ELSET')).upper()
        local_az_regions = []
        if az_source_mode == 'UNION_OF_AZ_PRESSURE_SURFACE_REGIONS':
            local_az_regions = az_pressure_region_elsets_from_input(
                template_text, int(az_remesh_spec.get('expected_local_surface_count', 15)))
            az_element_ids = set()
            for region in local_az_regions:
                vals = elsets.get(str(region).upper(), set())
                if not vals:
                    raise RuntimeError('Current continuation input is missing local AZ region Elset: ' + str(region))
                az_element_ids.update(vals)
        else:
            az_element_ids = set(elsets.get(az_set_name.upper(), set()))
            if not az_element_ids:
                raise RuntimeError('Current continuation input is missing AZ remesh Elset: ' + az_set_name)
        selected_nonaz = set(selected) - az_element_ids
        selected_nonaz, minimum_child_guard = filter_short_parent_refinement(
            elements, element_types, deformed, selected_nonaz, factor_local,
            MIN_REFINED_CHILD_TO_EXISTING_MIN_RATIO)
        new_nodes, parent_to_children, parent_to_midnodes, child_connectivity = build_refined_mesh(
            nodes, elements, element_types, deformed, selected_nonaz,
            factor_local, GLOBAL_FALLBACK_REFINE_FACTOR, fallback_all)
        uniform_spans = []
        az_children = []
        nset_additions = {}
        reference_info = None
        if str(az_remesh_spec.get('mode', '')).upper() == 'UNIFORM_ARC_LENGTH_REFERENCE_SIZE':
            reference_input = resolve_reference_input_path(
                az_remesh_spec.get('reference_input', 'Job-3.inp'))
            if az_source_mode == 'UNION_OF_AZ_PRESSURE_SURFACE_REGIONS':
                job3_regions = az_pressure_region_elsets_from_input(
                    read_text(reference_input), int(az_remesh_spec.get('expected_local_surface_count', 15)))
                reference_info = job3_az_reference_size_from_region_union(
                    reference_input, target_instance_input, job3_regions)
            else:
                reference_info = job3_az_reference_size(
                    reference_input, target_instance_input, az_set_name)
            uniform_spans, az_children, added_nodes_by_span = build_uniform_az_overrides(
                new_nodes, elements, element_types, child_connectivity,
                parent_to_children, parent_to_midnodes, deformed, elsets,
                az_element_ids, reference_info['reference_mean_element_length'],
                az_remesh_spec)
            nset_additions = nset_uniform_additions(nsets, uniform_spans)
        elif str(az_remesh_spec.get('mode', '')).upper() != 'LEGACY_V77':
            raise RuntimeError('Unknown AZ remesh mode: ' + str(az_remesh_spec.get('mode')))
        if len(child_connectivity) > 50000:
            raise RuntimeError("Automatic remesh element limit exceeded: " + str(len(child_connectivity)))
        for lab, xy in new_nodes.items():
            if float(xy[0]) < -1.0e-8:
                raise RuntimeError("Negative axisymmetric radial coordinate after remesh at node {0}: {1}".format(lab,xy[0]))
        for eid, conn in child_connectivity.items():
            if len(conn) != 2:
                continue
            a,b=conn; x1,y1=new_nodes[a]; x2,y2=new_nodes[b]
            L=math.sqrt((x2-x1)*(x2-x1)+(y2-y1)*(y2-y1))
            if L <= 1.0e-12:
                raise RuntimeError("Zero/near-zero remeshed SAX1 element {0}: L={1}".format(eid,L))

        actual_mode = "RESET_ONLY"
        if actual_mode in ["HARDENING_ONLY", "STRESS_HARDENING"] and not peeq:
            print("WARNING: PEEQ was not available in selected frame; switching to RESET_ONLY.")
            actual_mode = "RESET_ONLY"
        if actual_mode == "STRESS_HARDENING" and not stress:
            print("WARNING: S was not available; switching to HARDENING_ONLY.")
            actual_mode = "HARDENING_ONLY" if peeq else "RESET_ONLY"

        state_elsets, initial_lines, n_hard, n_stress = build_state_tables(
            parent_to_children, peeq, stress, target_instance_input, actual_mode)

        output_text = transform_input(
            template_text, target_part, target_instance_input,
            new_nodes, elements, element_types, parent_to_children,
            parent_to_midnodes, child_connectivity, elsets,
            state_elsets, initial_lines, nset_additions, exact_nset_names)

        _, _, _, _, _, _, output_nsets = collect_target_model(
            output_text, target_part, target_instance_input)
        protected_nset_audit = {
            'status': 'PASS',
            'exact_nset_names': sorted(exact_nset_names),
            'sets': {},
        }
        for protected_name in sorted(exact_nset_names):
            source_labels = sorted(nsets.get(protected_name, set()))
            output_labels = sorted(output_nsets.get(protected_name, set()))
            row = {
                'source_labels': source_labels,
                'output_labels': output_labels,
                'identical': source_labels == output_labels,
            }
            protected_nset_audit['sets'][protected_name] = row
            if not row['identical']:
                protected_nset_audit['status'] = 'FAIL'
        protected_nset_audit_path = output_job + '_PROTECTED_NSET_AUDIT.json'
        with open(protected_nset_audit_path, 'w') as protected_stream:
            json.dump(protected_nset_audit, protected_stream, indent=2, sort_keys=True)
        if protected_nset_audit['status'] != 'PASS':
            raise RuntimeError('Protected remesh Nset changed: ' + repr(protected_nset_audit))

        output_inp = output_job + ".inp"
        write_text(output_inp, output_text)
        uniform_audit_path = output_job + "_AZ_UNIFORM_REMESH_AUDIT.json"
        uniform_audit = {
            'status': 'NOT_REQUESTED',
            'mode': az_remesh_spec.get('mode'),
            'reference': reference_info,
            'spans': uniform_spans,
        }
        if uniform_spans:
            global_stats = element_length_statistics(new_nodes, child_connectivity, az_children)
            maximum_ratio = float(az_remesh_spec.get('maximum_element_length_ratio', 1.05))
            preserve_vertices = all(bool(span.get(
                'source_polyline_vertices_preserved', False))
                for span in uniform_spans)
            span_stats = []
            worst_span_ratio = 1.0
            for span in uniform_spans:
                stats = element_length_statistics(new_nodes, child_connectivity, span['children'])
                row = {
                    'span_index': span['span_index'],
                    'source_anchor_nodes': span['source_anchor_nodes'],
                    'statistics': stats,
                }
                span_stats.append(row)
                worst_span_ratio = max(worst_span_ratio, stats['maximum_over_minimum'])
            uniform_audit.update({
                'status': ('PASS' if preserve_vertices or
                           worst_span_ratio <= maximum_ratio + 1.0e-12
                           else 'FAIL'),
                'quality_policy': (
                    'SOURCE_POLYLINE_VERTICES_PRESERVED_SPLIT_ONLY'
                    if preserve_vertices else
                    'GLOBAL_UNIFORM_ARC_LENGTH_REDISTRIBUTION'),
                'source_polyline_vertices_preserved': preserve_vertices,
                'global_element_length_statistics_diagnostic_only': global_stats,
                'span_element_length_statistics': span_stats,
                'worst_within_span_maximum_over_minimum': worst_span_ratio,
                'maximum_allowed_within_span_element_length_ratio': maximum_ratio,
                'current_az_element_count': len(az_children),
                'preserved_span_count': len(uniform_spans),
            })
            if uniform_audit['status'] != 'PASS':
                with open(uniform_audit_path, 'w') as f:
                    json.dump(uniform_audit, f, indent=2, sort_keys=True)
                raise RuntimeError('AZ uniform remesh within-span element-length ratio exceeded limit: ' + repr(worst_span_ratio))
        with open(uniform_audit_path, 'w') as f:
            json.dump(uniform_audit, f, indent=2, sort_keys=True)
        map_path = output_job + "_REMESH_MAP.json"
        mapping = {
            "format": "V77_REMESH_PARENT_CHILD_DIRECTION_MAP_1",
            "target_instance": target_instance_input,
            "parent_connectivity": dict((str(eid), list(elements[eid])) for eid in sorted(elements.keys())),
            "parent_to_children": dict((str(eid), list(parent_to_children[eid])) for eid in sorted(parent_to_children.keys())),
            "child_connectivity": dict((str(eid), list(child_connectivity[eid])) for eid in sorted(child_connectivity.keys())),
            "uniform_az_spans": uniform_spans,
            "az_reference_mesh": reference_info,
            "nonaz_minimum_child_length_guard": minimum_child_guard,
            "protected_nset_audit": protected_nset_audit,
        }
        with open(map_path, 'w') as f:
            json.dump(mapping, f, indent=2, sort_keys=True)
        if policy_config.get('diagnostic_element_history_enabled', False):
            history_path = os.path.abspath(policy_config.get('handoff', 'V48_HANDOFF.json'))
            with open(history_path, 'r') as stream:
                history_handoff = json.load(stream)
            if (os.path.normcase(os.path.abspath(history_handoff.get('source_odb', ''))) !=
                    os.path.normcase(os.path.abspath(odb_path)) or
                    int(history_handoff.get('source_frame_index', -1)) != int(frame_index) or
                    abs(float(history_handoff.get('source_frame_time', -1)) - frame_value) > 1.0e-10):
                raise RuntimeError('Remesh history handoff is not the selected main frame')
            history_controller = history_handoff.get('v82_controller_state', {})
            accepted_history = history_controller.get('diagnostic_element_history', {})
            if accepted_history.get('mesh_role') == 'BASELINE':
                accepted_history = history_handoff.get('diagnostic_element_history_accepted_before_remesh', {})
            mapped_history = element_history_remap(accepted_history, elements, deformed,
                child_connectivity, new_nodes, uniform_spans, parent_to_children)
            history_handoff['diagnostic_element_history_accepted_before_remesh'] = accepted_history
            history_controller['diagnostic_element_history'] = mapped_history
            history_handoff['v82_controller_state'] = history_controller
            diagnostic_write_json(history_path, history_handoff)
        result_path = output_job + "_REMESH_RESULT.txt"
        values = {
            "status": "generated",
            "source_job": source_job,
            "source_odb": os.path.abspath(odb_path),
            "source_step": step_name,
            "source_frame_index": frame_index,
            "source_frame_time": "{0:.16e}".format(frame_value),
            "template_inp": os.path.abspath(template_inp),
            "output_job": output_job,
            "output_inp": os.path.abspath(output_inp),
            "remesh_map": os.path.abspath(map_path),
            "az_uniform_remesh_audit": os.path.abspath(uniform_audit_path),
            "protected_nset_audit": os.path.abspath(protected_nset_audit_path),
            "az_uniform_span_count": len(uniform_spans),
            "az_uniform_element_count": len(az_children),
            "target_part": target_part,
            "target_instance": target_instance_input,
            "state_mode_requested": state_mode,
            "state_mode_used": actual_mode,
            "old_node_count": len(nodes),
            "new_node_count": len(new_nodes),
            "old_element_count": len(elements),
            "new_element_count": len(child_connectivity),
            "refined_parent_count": len([e for e in selected if len(parent_to_children.get(e, [])) > 1]),
            "hotspot_node_count": len(hotspot_nodes),
            "hotspot_element_count": len(hotspot_elements),
            "fallback_refined_all": fallback_all,
            "minimum_child_guard_skipped_parent_count": minimum_child_guard['skipped_parent_count'],
            "minimum_allowed_refined_child_length": minimum_child_guard['minimum_allowed_refined_child_length'],
            "hardening_state_lines": n_hard,
            "stress_state_lines": n_stress,
        }
        write_result(result_path, values)

        print("=" * 72)
        print("V60 SAX1 remesh/state input generated")
        print("Source job       :", source_job)
        print("Source step/frame:", step_name, frame_index, "time=", frame_value)
        print("Target instance  :", target_instance_input)
        print("State mode       :", actual_mode)
        print("Nodes            : {0} -> {1}".format(len(nodes), len(new_nodes)))
        print("Elements         : {0} -> {1}".format(len(elements), len(child_connectivity)))
        print("Refined parents  :", values["refined_parent_count"])
        print("Output input     :", os.path.abspath(output_inp))
        print("Result file      :", os.path.abspath(result_path))
        print("Direction map    :", os.path.abspath(map_path))
        print("=" * 72)


    if __name__ == "__main__":
        main()

    _result = _Namespace()
    for _name, _value in locals().items():
        if not _name.startswith('_result'):
            setattr(_result, _name, _value)
    return _result

REMESH = _build_remesh()

def _build_report_failed():
    import csv
    import hashlib
    import json
    import math
    import os
    import re
    import shutil
    import sys
    import traceback

    core = REPORT_CORE
    read_text = PEEQ_POLICY.read_text
    write_text = PEEQ_POLICY.write_text
    read_json = PEEQ_POLICY.read_json
    write_json = PEEQ_POLICY.write_json
    parse_job3_material_database = PEEQ_POLICY.parse_job3_material_database
    parse_shell_sections = THICKNESS.parse_shell_sections
    normalize_state = CONTROLLER.normalize_state
    PHASE_COUPLED = CONTROLLER.PHASE_COUPLED
    PHASE_SUPPORT = CONTROLLER.PHASE_SUPPORT
    PHASE_SERIAL_PRE = CONTROLLER.PHASE_SERIAL_PRE
    PHASE_SERIAL_ALL = CONTROLLER.PHASE_SERIAL_ALL
    build_local_policy = LOCAL_FAILED.build_local_policy
    write_element_csv = LOCAL_FAILED.write_element_csv
    write_plastic_tables = LOCAL_FAILED.write_plastic_tables
    write_thickness = LOCAL_FAILED.write_thickness

    DEFAULT_JOB3 = 'Job-3.inp'
    DEFAULT_HANDOFF = 'V48_HANDOFF.json'
    DEFAULT_CONFIG = 'V58_CONFIG.json'
    EXACT_LENGTH_SETS = ['AZ_L_sur_TOTAL', 'PEDI_L_sur_01', 'PEDI_L_sur_02', 'top_L_sur'] + [
        'AZ_L_sur_%02d' % i for i in range(1, 16)]
    IMMUTABLE_L0_SOURCE_NAME = 'PREPARED_SOURCE_Job-3.inp'


    def _file_sha256(path):
        digest = hashlib.sha256()
        with open(path, 'rb') as stream:
            while True:
                chunk = stream.read(1024 * 1024)
                if not chunk:
                    break
                digest.update(chunk)
        return digest.hexdigest()


    def _accepted_state_identity(handoff, fallback_job):
        """Return an idempotence key unique to one selected accepted ODB frame.

        Abaqus job basenames repeat after every controlled remesh.  Using only the
        basename makes distinct stages look like duplicate reports and silently
        drops preceding cumulative PEEQ.  ODB content plus frame selection is
        stable for a rerun of one report and distinct across remesh stages.
        """
        source_odb = os.path.abspath(str(
            handoff.get('source_odb', str(fallback_job) + '.odb')))
        if not os.path.exists(source_odb):
            raise RuntimeError(
                'Accepted-state ODB for plastic lineage was not found: ' + source_odb)
        identity = 'ODB_SHA256:%s:FRAME:%s:TIME:%.16e' % (
            _file_sha256(source_odb),
            str(handoff.get('source_frame_index')),
            float(handoff.get('source_frame_time')))
        diagnostic = handoff.get('diagnostic_peeq_source')
        if diagnostic:
            identity += ':DIAGNOSTIC_ODB_SHA256:%s:FRAME:%s:TIME:%.16e' % (
                str(diagnostic['diagnostic_odb_sha256']),
                str(diagnostic['diagnostic_frame_index']),
                float(diagnostic['diagnostic_frame_time']))
        return identity


    def _load_optional_json(path):
        if path and os.path.exists(path):
            return read_json(path)
        return {}


    def _support_failed_trial_lambda_interval(failed_job, config):
        """Recover the authoritative SUPPORT accepted-start/failed-command pair.

        SUPPORT can advance several successful feedback iterations inside one
        remesh stage.  Its controller trial maps then describe the older stage
        plan, not necessarily the failed in-stage command.  The immutable V85
        pretrial records provide the current failed command and the immediately
        preceding successfully solved command.
        """
        match = re.match(r'^(.*)_iter_(\d+)$', str(failed_job or ''))
        if not match or int(match.group(2)) <= 1:
            return None
        current_index = int(match.group(2))
        previous_job = '%s_iter_%03d' % (match.group(1), current_index - 1)
        current_path = os.path.abspath(
            'V85_PRETRIAL_STATE_%s.json' % str(failed_job))
        previous_path = os.path.abspath(
            'V85_PRETRIAL_STATE_%s.json' % previous_job)
        previous_sta = os.path.abspath(previous_job + '.sta')
        if not (os.path.isfile(current_path) and os.path.isfile(previous_path) and
                os.path.isfile(previous_sta)):
            return None
        if 'THE ANALYSIS HAS COMPLETED SUCCESSFULLY' not in read_text(
                previous_sta).upper():
            return None
        current_state = read_json(current_path)
        previous_state = read_json(previous_path)
        current_map = dict(current_state.get('group_lambda', {}) or {})
        previous_map_all = dict(previous_state.get('group_lambda', {}) or {})
        support_groups = list(dict((config or {}).get(
            'v82_serial_controller', {}) or {}).get('support_groups', []) or [])
        previous_map = {}
        command_map = {}
        for group in support_groups:
            if group not in current_map or group not in previous_map_all:
                continue
            previous_map[group] = float(previous_map_all[group])
            command_map[group] = float(current_map[group])
        if not previous_map:
            return None
        return {
            'previous_map': previous_map,
            'command_map': command_map,
            'current_pretrial_state': current_path,
            'previous_successful_pretrial_state': previous_path,
            'previous_successful_sta': previous_sta,
        }


    def _apply_postyield_fractional_safe_frame_lambda(
            handoff, controller_state, config, failed_job=None):
        """Commit only the converged fraction of a softened failed trial.

        v60_report_core correctly rebases pressure with accepted_load_factor, but
        its legacy command-lambda handoff preserves the trial endpoint.  For the
        new post-yield safe-frame recovery path that would overstate accepted
        progress.  Interpolate every actually advanced command from its accepted
        start to the trial endpoint by the selected safe-frame factor, then clear
        the failed trial selectors so the next remeshed stage plans from that
        fractional accepted state.
        """
        serial_cfg = dict((config or {}).get('v82_serial_controller', {}) or {})
        enabled = bool(serial_cfg.get(
            'postyield_failed_solver_safe_frame_remesh_enabled', False))
        factor = min(1.0, max(0.0, float(
            handoff.get('accepted_load_factor', 0.0) or 0.0)))
        previous_map = dict(controller_state.get(
            'trial_previous_lambda_by_region', {}) or {})
        command_map = dict(controller_state.get(
            'trial_command_lambda_by_region', {}) or {})
        local_mode = local_postyield_enabled(config)
        local_applied = list(controller_state.get('local_postyield_applied_groups', []) or [])
        transition_complete = (bool(local_applied) if local_mode else bool(controller_state.get(
            'global_postyield_transition_requested', False)))
        phase = controller_state.get('phase')
        postyield_phase = phase in (PHASE_SERIAL_ALL, PHASE_SUPPORT) or (local_mode and phase == PHASE_SERIAL_PRE)
        interval = None
        if phase == PHASE_SUPPORT:
            interval = _support_failed_trial_lambda_interval(failed_job, config)
            if interval:
                previous_map = dict(interval['previous_map'])
                command_map = dict(interval['command_map'])
        waiting = set(controller_state.get(
            'global_postyield_transition_waiting_groups', []) or [])
        exempt = set(controller_state.get(
            'global_postyield_transition_exempt_groups', []) or [])
        all_settled = local_mode or not waiting or waiting.issubset(exempt)
        selected_nonzero = int(handoff.get('source_frame_index', 0) or 0) > 0
        audit = {
            'format': 'V95_POSTYIELD_FRACTIONAL_COMMAND_LAMBDA_1',
            'applied': False,
            'enabled': enabled,
            'phase': controller_state.get('phase'),
            'global_postyield_transition_requested': bool(controller_state.get('global_postyield_transition_requested', False)),
            'postyield_material_recovery_eligible': transition_complete,
            'local_postyield_applied_groups': local_applied,
            'all_postyield_AZ_settled': all_settled,
            'transition_waiting_groups': sorted(waiting),
            'transition_exempt_groups': sorted(exempt),
            'selected_frame_index': handoff.get('source_frame_index'),
            'selected_frame_time': handoff.get('source_frame_time'),
            'accepted_load_factor': factor,
            'by_group': {},
            'failed_final_frame_committed': False,
            'lambda_interval_source': (
                'V85_PRETRIAL_CURRENT_AND_PREVIOUS_SUCCESS'
                if interval else 'CONTROLLER_TRIAL_MAPS'),
        }
        if interval:
            audit['current_pretrial_state'] = interval['current_pretrial_state']
            audit['previous_successful_pretrial_state'] = interval[
                'previous_successful_pretrial_state']
            audit['previous_successful_sta'] = interval['previous_successful_sta']
        if not (enabled and transition_complete and postyield_phase and all_settled and
                selected_nonzero and factor > 0.0 and factor < 1.0):
            audit['reason'] = 'POLICY_GATE_NOT_SATISFIED'
            return audit

        lambdas = dict(handoff.get('group_lambda', {}) or {})
        inherited = dict(handoff.get(
            'inherited_lambda_floor_by_control', {}) or {})
        step_map = dict(controller_state.get(
            'serial_increment_by_region', {}) or {})
        reduction = float(serial_cfg.get('serial_retry_reduction_factor', 0.5))
        if reduction <= 0.0 or reduction >= 1.0:
            reduction = 0.5
        minimum_step = max(0.0, float(serial_cfg.get(
            'serial_min_lambda_increment', 0.00125)))
        target = float((config or {}).get('target_lambda', 1.0))
        progressed = []
        for group in sorted(command_map.keys()):
            if group not in previous_map:
                continue
            previous = max(0.0, float(previous_map[group]))
            command = max(0.0, float(command_map[group]))
            if command <= previous + 1.0e-15:
                continue
            accepted = previous + factor * (command - previous)
            accepted = min(target, max(previous, accepted))
            lambdas[group] = accepted
            inherited[group] = accepted
            old_step = float(step_map.get(
                group, serial_cfg.get('serial_lambda_increment', 0.1)))
            new_step = max(minimum_step, old_step * reduction)
            step_map[group] = new_step
            progressed.append(group)
            audit['by_group'][group] = {
                'previous_accepted_lambda': previous,
                'failed_trial_command_lambda': command,
                'accepted_fractional_lambda': accepted,
                'accepted_lambda_increment': accepted - previous,
                'previous_planned_increment': old_step,
                'next_planned_increment': new_step,
            }
        if not progressed:
            audit['reason'] = 'NO_POSITIVE_TRIAL_COMMAND_DELTA'
            return audit

        # SUPPORT may inherit a stale serial active selector from the transition.
        # It must never create a second, contradictory continuation mode.
        active = (None if phase == PHASE_SUPPORT else
                  controller_state.get('trial_active_group'))
        handoff['group_lambda'] = lambdas
        handoff['inherited_lambda_floor_by_control'] = inherited
        handoff['lambda_handoff_rule'] = (
            'POSTYIELD_FAILED_SAFE_FRAME: previous + accepted_load_factor * '
            '(trial_command - previous); failed final frame rejected')
        controller_state['serial_increment_by_region'] = step_map
        if active in step_map:
            controller_state['serial_increment_current'] = step_map[active]
        controller_state['postyield_safe_frame_accept_count'] = int(
            controller_state.get('postyield_safe_frame_accept_count', 0)) + 1
        controller_state['postyield_safe_frame_accept_last'] = dict(audit)
        controller_state['serial_retry_pending'] = False
        controller_state['serial_retry_active_group'] = None
        controller_state['serial_retry_count_current'] = 0
        controller_state['serial_retry_reason'] = None
        controller_state['serial_continue_same_active'] = bool(active)
        controller_state['serial_continue_active_group'] = active
        controller_state['resume_trial_on_next_stage'] = False
        controller_state['trial_active_group'] = None
        controller_state['trial_active_groups'] = []
        controller_state['trial_previous_lambda'] = None
        controller_state['trial_command_lambda'] = None
        controller_state['trial_previous_lambda_by_region'] = {}
        controller_state['trial_command_lambda_by_region'] = {}
        controller_state['last_transition_reason'] = (
            'POSTYIELD_FAILED_SAFE_FRAME_FRACTIONAL_PROGRESS_ACCEPTED')
        audit['applied'] = True
        audit['reason'] = 'SAFE_CONVERGED_FRACTION_ACCEPTED_FAILED_REMAINDER_REJECTED'
        audit['progressed_groups'] = progressed
        audit['next_active_group'] = active
        return audit


    def _l0_value(lengths, set_name):
        wanted = str(set_name).upper()
        for name, value in lengths.items():
            if str(name).upper() == wanted:
                return float(value)
        raise RuntimeError('IMMUTABLE_L0 is missing set ' + str(set_name))


    def _canonical_immutable_l0(lengths):
        return dict((name, _l0_value(lengths, name)) for name in EXACT_LENGTH_SETS)


    def _immutable_l0_sha256(lengths):
        canonical = _canonical_immutable_l0(lengths)
        payload = '\n'.join(
            '{0}={1:.17e}'.format(name.upper(), canonical[name])
            for name in sorted(canonical.keys(), key=lambda value: value.upper()))
        return hashlib.sha256(payload.encode('ascii')).hexdigest()


    def _assert_same_immutable_l0(expected, actual, actual_source):
        for name in EXACT_LENGTH_SETS:
            left = _l0_value(expected, name)
            right = _l0_value(actual, name)
            if left != right:
                raise RuntimeError(
                    'IMMUTABLE_L0 changed for {0}: expected={1:.17e}, {2}={3:.17e}'.format(
                        name, left, actual_source, right))


    def _load_immutable_l0(previous_handoff):
        candidates = [('previous handoff', previous_handoff)]
        for path in ['V60_CURRENT_STATE.json', 'V48_CURRENT_STATE.json']:
            if os.path.isfile(path):
                candidates.append((path, read_json(path)))

        selected = None
        selected_source = None
        for source, payload in candidates:
            if not payload:
                continue
            values = payload.get('immutable_L0_by_set') or payload.get('original_L0_by_set') or {}
            if not values:
                continue
            canonical = _canonical_immutable_l0(values)
            digest = _immutable_l0_sha256(canonical)
            recorded_digest = payload.get('immutable_l0_sha256')
            if recorded_digest and str(recorded_digest) != digest:
                raise RuntimeError(
                    'IMMUTABLE_L0 checksum mismatch in {0}: recorded={1}, actual={2}'.format(
                        source, recorded_digest, digest))
            recorded_source = payload.get('immutable_l0_source')
            if recorded_source and os.path.basename(str(recorded_source)) != IMMUTABLE_L0_SOURCE_NAME:
                raise RuntimeError(
                    'Unexpected immutable L0 source in {0}: {1}'.format(
                        source, recorded_source))
            if selected is None:
                selected = canonical
                selected_source = source
            else:
                _assert_same_immutable_l0(selected, canonical, source)
        if selected is None:
            raise RuntimeError(
                'IMMUTABLE_L0 is unavailable. V83.5 forbids ODB/reference regeneration; '
                'run A31 with PREPARED_SOURCE_Job-3.inp first.')
        return selected, selected_source


    def _forbid_l0_regeneration(*args, **kwargs):
        raise RuntimeError(
            'V83.5 forbids L0 regeneration from an ODB. '
            'IMMUTABLE_L0 must come from PREPARED_SOURCE_Job-3.inp.')


    def _print_immutable_l0(lengths):
        rows = [('AZ_%02d' % i, 'AZ_L_sur_%02d' % i) for i in range(1, 16)]
        rows += [('PEDI_01', 'PEDI_L_sur_01'),
                 ('PEDI_02', 'PEDI_L_sur_02'), ('TOP', 'top_L_sur')]
        print('IMMUTABLE L0 loaded from PREPARED_SOURCE_Job-3.inp')
        for label, set_name in rows:
            print('  {0}: L0={1:.16e}'.format(label, _l0_value(lengths, set_name)))


    def _lock_length_csv_to_immutable_l0(length_csv, immutable_l0):
        with open(length_csv, 'r') as f:
            rows = list(csv.DictReader(f))
        if not rows:
            raise RuntimeError('Length CSV is empty: ' + length_csv)
        requested = []
        for name in EXACT_LENGTH_SETS + [str(r['set_name']) for r in rows]:
            if str(name).upper() not in [x.upper() for x in requested]:
                requested.append(str(name))
        lookup = dict((str(name).upper(), _l0_value(immutable_l0, name))
                      for name in requested)
        fieldnames = list(rows[0].keys())
        for row in rows:
            set_name = str(row['set_name'])
            key = set_name.upper()
            if key not in lookup:
                raise RuntimeError('IMMUTABLE_L0 is missing for set ' + set_name)
            L0 = lookup[key]
            L = float(row['L'])
            ratio = L / max(abs(L0), 1.0e-30)
            row['L0'] = '%.16e' % L0
            row['L_over_L0'] = '%.16e' % ratio
            row['engineering_strain'] = '%.16e' % (ratio - 1.0)
            row['log_strain'] = '%.16e' % math.log(max(ratio, 1.0e-30))
            row['biaxial_thickness_scale'] = '%.16e' % ((1.0 / max(ratio, 1.0e-30)) ** 2)
        with open(length_csv, 'w') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        locked = dict((name, _l0_value(immutable_l0, name)) for name in requested)
        details = dict((name, {
            'source': IMMUTABLE_L0_SOURCE_NAME + ':IMMUTABLE_L0',
            'regenerated': False,
        }) for name in requested)
        return locked, details


    def _copy_alias(source, target):
        if os.path.exists(source):
            shutil.copy2(source, target)


    def _apply_support_overshoot_local_pbase_relaxation(handoff, controller_state, config, job):
        """Reduce bounded over-limit AZ Pbase memory at a zero-safe overshoot.

        Pbase is history metadata associated with the stress-free remeshed geometry;
        it is not written as an Abaqus load.  This bounded correction therefore
        never writes a negative *Dsload value.  Every correction is persisted in
        the handoff and audited by v74 before the next stage is allowed to start.
        """
        cfg = (config.get('v82_serial_controller', {}) or {})
        support_enabled = bool(cfg.get(
            'support_overshoot_local_pbase_relaxation_enabled', False))
        serial_enabled = bool(cfg.get(
            'serial_overshoot_local_pbase_relaxation_enabled', False))
        fraction = float(cfg.get(
            'support_overshoot_local_pbase_relaxation_fraction', 0.0))
        default_max_events = int(cfg.get(
            'support_overshoot_local_pbase_relaxation_max_events_per_region', 0))
        serial_max_by_region = dict(cfg.get(
            'serial_overshoot_local_pbase_relaxation_max_events_by_region', {}) or {})
        zero_safe_fraction_only = bool(cfg.get(
            'support_overshoot_local_pbase_relaxation_zero_safe_fraction_only',
            False))
        audit = {
            'format': 'V87_SUPPORT_LOCAL_PBASE_RELAXATION_1',
            'enabled': support_enabled or serial_enabled,
            'applied': False,
            'fraction': fraction,
            'max_events_per_region': default_max_events,
            'zero_safe_fraction_only': zero_safe_fraction_only,
            'selected_safe_load_factor': None,
            'skip_reason': None,
            'phase': controller_state.get('phase'),
            'scope': None,
            'source_job': str(job),
            'source_probe': None,
            'groups': [],
            'rows': {},
            'negative_abaqus_load_written': False,
        }
        phase = controller_state.get('phase')
        support_scope = support_enabled and phase == PHASE_SUPPORT
        serial_scope = serial_enabled and phase in (
            PHASE_SERIAL_PRE, PHASE_SERIAL_ALL)
        if not support_scope and not serial_scope:
            return audit
        audit['scope'] = 'SUPPORT' if support_scope else 'SERIAL_ACTIVE_AZ'
        if not (0.0 < fraction < 1.0):
            raise RuntimeError(
                'SUPPORT local Pbase relaxation fraction must be inside (0,1)')
        if default_max_events <= 0:
            raise RuntimeError(
                'SUPPORT local Pbase relaxation max events must be positive')
        probe_path = os.path.abspath('V82_PROBE_%s.json' % str(job))
        if not os.path.isfile(probe_path):
            return audit
        probe = read_json(probe_path)
        audit['source_probe'] = probe_path
        if not bool(probe.get('overshoot_detected', False)):
            return audit
        frames = list(probe.get('frames', []) or [])
        if not frames:
            return audit
        selected_index = int(probe.get(
            'selected_safe_frame_index', probe.get('final_frame_index', 0)))
        selected_row = (frames[selected_index]
                        if 0 <= selected_index < len(frames) else {})
        try:
            selected_load_factor = float(selected_row.get(
                'load_factor', selected_row.get('frame_time', 0.0)))
        except Exception:
            selected_load_factor = 0.0
        selected_load_factor = min(1.0, max(0.0, selected_load_factor))
        audit['selected_safe_load_factor'] = selected_load_factor
        if zero_safe_fraction_only and selected_load_factor > 1.0e-12:
            audit['skip_reason'] = 'SAFE_FRAME_ALREADY_ACCEPTED_FRACTIONAL_PROGRESS'
            return audit
        above = list(frames[-1].get('above_target_groups', []) or [])
        plastic_groups = list(cfg.get('plastic_groups', []) or [])
        groups = [group for group in above if group in plastic_groups]
        if serial_scope:
            # In balanced serial loading, passive AZs may be diagnostically above
            # the equivalent-lambda limit while another AZ advances.  Relax only
            # the group that was eligible to reject this trial, never a passive AZ.
            eligible = list(probe.get(
                'overshoot_rejection_eligible_groups', []) or [])
            groups = [group for group in groups if group in eligible]
        if not groups:
            return audit

        counts = dict(controller_state.get(
            'support_local_pbase_relaxation_count_by_region', {}) or {})
        base = dict(handoff.get('base_pressure_by_surface', {}) or {})
        surface_group = dict(handoff.get('surface_group', {}) or {})
        map_names = (
            'base_pressure_by_surface',
            'physical_total_by_surface',
            'embedded_pressure_history_by_surface',
            'previous_base_pressure_by_surface',
        )
        for group in groups:
            max_events = int(serial_max_by_region.get(
                group, serial_max_by_region.get(
                    str(group).upper(), default_max_events))) \
                if serial_scope else default_max_events
            prior_count = max(0, int(counts.get(group, 0)))
            if prior_count >= max_events:
                continue
            surfaces = [surface for surface, mapped in surface_group.items()
                        if str(mapped).upper() == str(group).upper()]
            if not surfaces and str(group).upper().startswith('AZ_'):
                surfaces = ['AZ_p_surface_%02d' % int(str(group).split('_')[-1])]
            changed = False
            for surface in surfaces:
                if surface not in base:
                    continue
                before = max(0.0, float(base[surface]))
                after = max(0.0, before * (1.0 - fraction))
                for map_name in map_names:
                    mapping = handoff.get(map_name)
                    if isinstance(mapping, dict) and surface in mapping:
                        mapping[surface] = after
                base[surface] = after
                audit['rows'][surface] = {
                    'group': group,
                    'event_index': prior_count + 1,
                    'Pbase_before_relaxation': before,
                    'Pbase_after_relaxation': after,
                    'absolute_reduction': before - after,
                    'fraction': fraction,
                }
                changed = True
            if changed:
                counts[group] = prior_count + 1
                audit['groups'].append(group)
        handoff['base_pressure_by_surface'] = base
        controller_state['support_local_pbase_relaxation_count_by_region'] = counts
        audit['applied'] = bool(audit['rows'])
        return audit


    def main():
        job = sys.argv[1] if len(sys.argv) > 1 else 'AUTO'
        job3_path = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else DEFAULT_JOB3)
        previous_handoff_path = os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else DEFAULT_HANDOFF)
        config_path = os.path.abspath(sys.argv[4] if len(sys.argv) > 4 else DEFAULT_CONFIG)
        if not os.path.exists(job3_path):
            raise RuntimeError('Immutable Job-3 input was not found: ' + job3_path)
        if not os.path.exists(config_path):
            raise RuntimeError('V60 configuration was not found: ' + config_path)
        previous_handoff = _load_optional_json(previous_handoff_path)
        config = read_json(config_path)
        assert_strict_frame_files(job, config)
        immutable_l0, immutable_l0_state_source = _load_immutable_l0(previous_handoff)
        immutable_l0_hash = _immutable_l0_sha256(immutable_l0)
        _print_immutable_l0(immutable_l0)
        # Make the legacy report-core fallback fail closed. A missing set is an
        # immutable-lineage error, never permission to derive another reference.
        core.infer_original_l0_from_earliest_odb = _forbid_l0_regeneration
        target_instance = previous_handoff.get('target_instance')
        if target_instance:
            core.set_target_instance(str(target_instance))

        old_argv = list(sys.argv)
        try:
            sys.argv = [sys.argv[0], job]
            core.main()
        finally:
            sys.argv = old_argv
        if not os.path.exists(DEFAULT_HANDOFF):
            raise RuntimeError('Core failed-state report did not create ' + DEFAULT_HANDOFF)
        current_handoff = read_json(DEFAULT_HANDOFF)
        _assert_same_immutable_l0(
            immutable_l0, current_handoff.get('original_L0_by_set', {}),
            'failed-state report output')
        source_job = current_handoff.get('source_failed_job', job)
        source_state_id = _accepted_state_identity(current_handoff, source_job)
        failed_input = os.path.abspath(str(source_job) + '.inp')
        if not os.path.exists(failed_input):
            raise RuntimeError('Failed input for local section membership was not found: ' + failed_input)

        job3_l0, job3_l0_details = _lock_length_csv_to_immutable_l0(
            'V48_GROUP_LENGTH_LAST_CONVERGED.csv', immutable_l0)
        job3_text = read_text(job3_path)
        material_db = parse_job3_material_database(job3_text)
        policy = build_local_policy(
            job3_text, read_text(failed_input), 'V48_AZ_PEEQ_LAST_CONVERGED.csv',
            'V48_GROUP_LENGTH_LAST_CONVERGED.csv', material_db, previous_handoff,
            source_state_id, config)

        write_element_csv('V60_AZ_ELEMENT_PEEQ.csv', policy['element_rows'])
        write_json('V60_PEEQ_DECISION.json', policy['summary'])
        write_plastic_tables(
            'V60_MATERIAL_TRANSFER.csv', 'V60_MATERIAL_TRANSFER.txt',
            policy['tables'], policy['metadata'], policy['decisions'], job3_path)
        write_thickness(
            'V60_JOB3_BASED_THICKNESS.csv', 'V60_JOB3_BASED_THICKNESS.txt',
            policy['thickness_rows'], job3_path)

        decision_lines = [
            'V81 LOCAL PEEQ DECISION',
            'Each AZ_L_sur_XX is evaluated independently.',
            'Regions inheriting Job-3 materials without *Plastic are PEEQ N/A and remain nonplastic.',
        ]
        for region in sorted(policy['decisions'].keys()):
            d = policy['decisions'][region]
            decision_lines.append('%s: status=%s yielded=%d/%d fraction=%.8e started=%s cumulative=%.8e' % (
                region, d.get('status'), d['yielded_az_elements'], d['total_az_elements'],
                d['yielded_element_fraction'], d['plastic_started_after'], d['cumulative_peeq_after']))
        write_text('V60_PEEQ_DECISION.txt', '\n'.join(decision_lines) + '\n')

        current_handoff['format'] = 'V60_JOB3_BASED_HANDOFF_1'
        current_handoff['job3_base_input'] = job3_path
        current_handoff['job3_is_immutable_reference'] = True
        current_handoff['original_L0_by_set'] = dict(immutable_l0)
        current_handoff['immutable_L0_by_set'] = dict(immutable_l0)
        current_handoff['immutable_l0_source'] = IMMUTABLE_L0_SOURCE_NAME
        current_handoff['immutable_l0_loaded_from'] = immutable_l0_state_source
        current_handoff['immutable_l0_sha256'] = immutable_l0_hash
        current_handoff['job3_L0_by_set_measured'] = job3_l0
        current_handoff['job3_L0_details'] = job3_l0_details
        current_handoff['job3_material_names'] = list(material_db.keys())
        current_handoff['original_material_names'] = list(material_db.keys())
        current_handoff['original_shell_section_elsets'] = [x['elset'] for x in parse_shell_sections(job3_text)]
        current_handoff['v80_local_section_lineage'] = policy['lineage']
        current_handoff['v80_local_plastic_history_by_region'] = policy['histories']
        current_handoff['v80_local_plastic_state_by_region'] = policy['decisions']
        controller_state = normalize_state(current_handoff.get('v82_controller_state', {}), config)
        for region, decision in policy['decisions'].items():
            if region in controller_state.get('plastic_started_by_region', {}):
                controller_state['plastic_started_by_region'][region] = bool(
                    controller_state['plastic_started_by_region'].get(region, False) or
                    decision.get('plastic_started_after', False))
                if controller_state['plastic_started_by_region'][region] and not controller_state.get('first_plastic_detected'):
                    controller_state['first_plastic_detected'] = True
                    controller_state['first_plastic_region'] = region
        if controller_state.get('phase') == PHASE_COUPLED:
            newly_plastic = [r for r, d in policy['decisions'].items()
                             if r in controller_state.get('plastic_started_by_region', {})
                             and bool(d.get('plastic_started_after', False))]
            if newly_plastic:
                controller_state['phase'] = PHASE_SUPPORT
                controller_state['first_plastic_detected'] = True
                if not controller_state.get('first_plastic_region'):
                    controller_state['first_plastic_region'] = sorted(newly_plastic)[0]
                controller_state['resume_trial_on_next_stage'] = False
                controller_state['last_transition_reason'] = 'FIRST_LOCAL_PLASTIC_FOUND_IN_FAILED_JOB'
        relaxation_audit = _apply_support_overshoot_local_pbase_relaxation(
            current_handoff, controller_state, config, job)
        current_handoff['support_overshoot_local_pbase_relaxation'] = relaxation_audit
        fractional_lambda_audit = _apply_postyield_fractional_safe_frame_lambda(
            current_handoff, controller_state, config, source_job)
        current_handoff['postyield_failed_safe_frame_fractional_lambda_acceptance'] = \
            fractional_lambda_audit
        current_handoff['v82_controller_state'] = controller_state
        if config.get('individual_az_completion_remesh', False):
            # This path has already committed an explicitly safe selected frame.
            # Serial rejected trials exit before report_failed and cannot latch here.
            probe = read_json('V82_PROBE_%s.json' % source_job)
            new_groups = latch_individual_completion(
                controller_state, current_handoff.get('group_lambda', {}),
                probe, config, accepted_frame_only=True)
            if new_groups:
                proof_path = os.path.abspath('INDIVIDUAL_ACCEPTED_FRAME_%s.json' % source_job)
                old_base = dict(current_handoff.get('previous_base_pressure_by_surface', {}) or {})
                accepted_total = dict(current_handoff.get('physical_total_by_surface', {}) or {})
                accepted_applied = dict((surface, float(total) - float(old_base.get(surface, 0.0)))
                                        for surface, total in accepted_total.items())
                arrivals = controller_state['individual_completion_arrival_by_region']
                for group in new_groups:
                    surfaces = [surface for surface, mapped in
                                current_handoff.get('surface_group', {}).items() if mapped == group]
                    if len(surfaces) != 1:
                        raise RuntimeError('Individual completion requires one AZ surface: ' + group)
                    surface = surfaces[0]
                    length_set = current_handoff['surface_length_set'][surface]
                    arrivals[group].update({
                        'source_job': source_job,
                        'source_input': current_handoff.get('source_input'),
                        'source_odb': current_handoff.get('source_odb'),
                        'source_state_path': proof_path,
                        'length_set': length_set,
                        'accepted_length': current_handoff['base_length_by_set'][length_set],
                        'original_L0': immutable_l0[length_set],
                        'Pbase_MPa': float(old_base.get(surface, 0.0)),
                        'Papplied_MPa': float(accepted_applied.get(surface, 0.0)),
                        'accepted_load_factor': current_handoff.get('accepted_load_factor'),
                    })
                controller_state['individual_completion_remesh_count'] = int(
                    controller_state.get('individual_completion_remesh_count', 0)) + 1
                write_json(proof_path, {
                    'job': source_job,
                    'sync_accepted_state': True,
                    'accepted_frame_only': True,
                    'accepted_frame_index': current_handoff.get('source_frame_index'),
                    'accepted_frame_time': current_handoff.get('source_frame_time'),
                    'group_lambda': dict(current_handoff.get('group_lambda', {})),
                    'base_pressure_by_surface': old_base,
                    'applied_pressure_by_surface': accepted_applied,
                    'physical_total_by_surface': accepted_total,
                    'v82_controller_state': controller_state,
                })
            controller_state['individual_completion_pending_remesh'] = False
            controller_state['individual_completion_new_groups'] = []
            controller_state['individual_completion_last_remesh'] = {
                'source_job': source_job,
                'frame_index': current_handoff.get('source_frame_index'),
                'frame_time': current_handoff.get('source_frame_time'),
                'completed_groups': individual_completed_groups(controller_state, config),
                'Pbase_by_surface': dict(current_handoff.get('base_pressure_by_surface', {}) or {}),
                'policy': 'ACTUAL_ACCEPTED_PRESSURE_PROMOTED_ONCE_EXISTING_PBASE_AUDIT',
            }
        current_handoff['v80_local_peeq_policy'] = {
            'scope': 'AZ_L_sur_01..15 independently',
            'element_value': 'maximum PEEQ over section/material points within each local set',
            'plastic_trigger': 'local yielded element fraction >= threshold',
            'representative_increment': 'local median of element-max PEEQ',
            'job3_material_lineage': '01,14,15 pedi composite; 02..13 AZ composite, auto-detected and hard-audited',
            'accepted_state_identity_rule': 'selected ODB SHA-256 + frame index + frame time; Abaqus job basename is not unique across remesh stages',
            'accepted_state_identity': source_state_id,
        }
        if config.get('diagnostic_element_history_enabled', False):
            current_handoff['v80_local_peeq_policy']['representative_increment'] = 'none; regional median is logging only'
            current_handoff['v80_local_peeq_policy']['history'] = 'accepted per-element/layer/section-point baseline across physical parent remesh'
        # Legacy summary keys are logging/compatibility only, never used to recombine local states.
        current_handoff['v60_plastic_started'] = bool(policy['summary']['plastic_started_after'])
        current_handoff['v60_cumulative_peeq'] = float(policy['summary']['cumulative_peeq_after'])
        current_handoff['v60_current_peeq_decision'] = policy['summary']
        current_handoff['v60_thickness_policy'] = {
            'base_thickness': 'immutable Job-3 section template per local region',
            'scale': 'each region: t/t0=(L0_i/L_i)^2',
            'automatic_update_requested': bool(config.get('automatic_thickness_update', True)),
            'table_rows': len(policy['thickness_rows']),
        }
        write_json(DEFAULT_HANDOFF, current_handoff)

        _copy_alias('V60_MATERIAL_TRANSFER.csv', 'V48_MATERIAL_TRANSFER.csv')
        _copy_alias('V60_MATERIAL_TRANSFER.txt', 'V48_MATERIAL_TRANSFER.txt')
        _copy_alias('V60_JOB3_BASED_THICKNESS.csv', 'V48_GROUP_THICKNESS_TABLE.csv')
        _copy_alias('V60_JOB3_BASED_THICKNESS.txt', 'V48_GROUP_THICKNESS_TABLE.txt')
        _copy_alias('V60_MATERIAL_TRANSFER.csv', 'V68_MATERIAL_TRANSFER.csv')
        _copy_alias('V60_MATERIAL_TRANSFER.txt', 'V68_MATERIAL_TRANSFER.txt')
        _copy_alias('V60_JOB3_BASED_THICKNESS.csv', 'V68_JOB3_BASED_THICKNESS.csv')
        _copy_alias('V60_JOB3_BASED_THICKNESS.txt', 'V68_JOB3_BASED_THICKNESS.txt')

        with open('V48_GROUP_MEAN_PEEQ.csv', 'w') as f:
            fields = ['group', 'total_AZ_elements', 'yielded_AZ_elements', 'yielded_element_fraction',
                      'PEEQ_tolerance', 'fraction_threshold', 'median_element_max_PEEQ',
                      'incremental_PEEQ_used', 'cumulative_PEEQ_after', 'plastic_started_after', 'status']
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            for region in sorted(policy['decisions'].keys()):
                d = policy['decisions'][region]
                writer.writerow({
                    'group': region,
                    'total_AZ_elements': d['total_az_elements'],
                    'yielded_AZ_elements': d['yielded_az_elements'],
                    'yielded_element_fraction': '%.16e' % d['yielded_element_fraction'],
                    'PEEQ_tolerance': '%.16e' % d['peeq_tolerance'],
                    'fraction_threshold': '%.16e' % d['fraction_threshold'],
                    'median_element_max_PEEQ': '%.16e' % d['current_median_element_max_peeq'],
                    'incremental_PEEQ_used': '%.16e' % d['incremental_peeq_used'],
                    'cumulative_PEEQ_after': '%.16e' % d['cumulative_peeq_after'],
                    'plastic_started_after': str(d['plastic_started_after']),
                    'status': d.get('status'),
                })

        summary = [
            'V81 LOCAL FAILED-STATE HANDOFF COMPLETE',
            'failed job=' + str(source_job),
            'immutable Job-3=' + job3_path,
            'local regions=15',
            'plastic-capable regions=' + repr([r for r, d in sorted(policy['decisions'].items()) if d.get('plastic_capable')]),
            'Job-3 nonplastic pedi-lineage regions=' + repr([r for r, d in sorted(policy['decisions'].items()) if not d.get('plastic_capable')]),
            'local plastic table materials=%d' % len(policy['tables']),
            'local thickness rows=%d' % len(policy['thickness_rows']),
        ]
        write_text('V60_FAILED_STATE_SUMMARY.txt', '\n'.join(summary) + '\n')
        print('\n'.join(summary))
        return 0


    if __name__ == '__main__':
        try:
            sys.exit(main() or 0)
        except Exception:
            text = traceback.format_exc()
            print(text)
            try:
                write_text('V60_REPORT_ERROR.txt', text)
            except Exception:
                pass
            sys.exit(1)

    _result = _Namespace()
    for _name, _value in locals().items():
        if not _name.startswith('_result'):
            setattr(_result, _name, _value)
    return _result

REPORT_FAILED = _build_report_failed()

def _build_pbase_audit():
    import json
    import os
    import re
    import sys

    TOL = 1.0e-10


    def read_text(path):
        with open(path, 'r') as f:
            return f.read()


    def read_json(path):
        with open(path, 'r') as f:
            return json.load(f)


    def write_json(path, data):
        with open(path, 'w') as f:
            json.dump(data, f, indent=2, sort_keys=True)


    def float_token(value):
        return float(str(value).strip().replace('D', 'E').replace('d', 'e'))


    def pressure_rows(text):
        rows = {}
        counts = {}
        in_dsload = False
        for raw in text.replace('\r\n', '\n').replace('\r', '\n').split('\n'):
            st = raw.strip()
            if st.startswith('*'):
                in_dsload = st.lower().startswith('*dsload')
                continue
            if not in_dsload or not st or st.startswith('**'):
                continue
            parts = [x.strip() for x in st.split(',')]
            if len(parts) >= 3 and parts[1].upper() == 'P':
                name = parts[0]
                counts[name.upper()] = counts.get(name.upper(), 0) + 1
                rows[name.upper()] = (name, float_token(parts[2]))
        return rows, counts


    def ci_get(mapping, name, default=None):
        for key, value in mapping.items():
            if str(key).upper() == str(name).upper():
                return value
        return default


    def main():
        if len(sys.argv) != 5:
            print('Usage: abaqus python v74_audit_pbase_handoff.py old_handoff_or_NONE failed_input new_handoff report_json')
            return 1
        old_path, failed_inp, new_path, out_path = sys.argv[1:5]
        new_handoff = read_json(new_path)
        old_handoff = {}
        if str(old_path).upper() != 'NONE':
            old_handoff = read_json(old_path)
        old_base = old_handoff.get('base_pressure_by_surface', {})
        new_base = new_handoff.get('base_pressure_by_surface', {})
        surfaces = sorted(new_handoff.get('surface_group', {}).keys())
        if not surfaces:
            surfaces = sorted(new_base.keys())
        factor = float(new_handoff.get('accepted_load_factor', 0.0))
        relaxation = dict(new_handoff.get(
            'support_overshoot_local_pbase_relaxation', {}) or {})
        relaxation_rows = dict(relaxation.get('rows', {}) or {})
        rows, counts = pressure_rows(read_text(failed_inp))
        report = {
            'format': 'V77_PBASE_HANDOFF_AUDIT_1',
            'status': 'PASS',
            'old_handoff': None if str(old_path).upper() == 'NONE' else os.path.abspath(old_path),
            'failed_input': os.path.abspath(failed_inp),
            'new_handoff': os.path.abspath(new_path),
            'accepted_load_factor': factor,
            'surface_rows': {},
            'errors': [],
        }
        if factor < -TOL or factor > 1.0 + TOL:
            report['errors'].append('accepted_load_factor outside [0,1]: %.16e' % factor)
        for surface in surfaces:
            key = surface.upper()
            count = counts.get(key, 0)
            if count != 1:
                report['errors'].append('failed input pressure row count for %s is %d, expected 1' % (surface, count))
                endpoint = 0.0
            else:
                endpoint = float(rows[key][1])
            old_value = float(ci_get(old_base, surface, 0.0) or 0.0)
            new_value_raw = ci_get(new_base, surface, None)
            if new_value_raw is None:
                report['errors'].append('new handoff base pressure missing for ' + surface)
                new_value = float('nan')
            else:
                new_value = float(new_value_raw)
            expected_before_relaxation = old_value + factor * endpoint
            relaxation_row = ci_get(relaxation_rows, surface, None)
            relaxation_fraction = 0.0
            if relaxation_row is not None:
                relaxation_fraction = float(relaxation_row.get('fraction', 0.0))
                if not (0.0 < relaxation_fraction < 1.0):
                    report['errors'].append(
                        'invalid local Pbase relaxation fraction for %s: %.16e' % (
                            surface, relaxation_fraction))
                recorded_before = float(relaxation_row.get(
                    'Pbase_before_relaxation', expected_before_relaxation))
                if abs(recorded_before - expected_before_relaxation) > max(
                        TOL, 1.0e-9 * max(abs(expected_before_relaxation), 1.0)):
                    report['errors'].append(
                        'local relaxation pre-value mismatch for %s' % surface)
                expected = expected_before_relaxation * (1.0 - relaxation_fraction)
            else:
                expected = expected_before_relaxation
            abs_error = abs(new_value - expected) if new_value == new_value else float('inf')
            if endpoint < -TOL:
                report['errors'].append('negative failed endpoint pressure for %s: %.16e' % (surface, endpoint))
            if old_value < -TOL:
                report['errors'].append('negative old Pbase for %s: %.16e' % (surface, old_value))
            if new_value < -TOL:
                report['errors'].append('negative new Pbase for %s: %.16e' % (surface, new_value))
            if abs_error > max(TOL, 1.0e-9 * max(abs(expected), 1.0)):
                report['errors'].append('Pbase mismatch for %s: expected %.16e actual %.16e err %.3e' % (
                    surface, expected, new_value, abs_error))
            report['surface_rows'][surface] = {
                'old_Pbase': old_value,
                'failed_endpoint_Papplied': endpoint,
                'accepted_factor': factor,
                'expected_before_local_relaxation': expected_before_relaxation,
                'local_relaxation_fraction': relaxation_fraction,
                'expected_new_Pbase': expected,
                'actual_new_Pbase': new_value,
                'absolute_error': abs_error,
            }
        if report['errors']:
            report['status'] = 'FAIL'
        write_json(out_path, report)
        text_path = os.path.splitext(out_path)[0] + '.txt'
        lines = ['V77 PBASE HANDOFF AUDIT', 'STATUS: ' + report['status'], 'accepted_factor=%.16e' % factor]
        for surface in surfaces:
            row = report['surface_rows'].get(surface, {})
            lines.append('%-24s old=% .8e endpoint=% .8e expected=% .8e actual=% .8e err=% .3e' % (
                surface, row.get('old_Pbase', 0.0), row.get('failed_endpoint_Papplied', 0.0),
                row.get('expected_new_Pbase', 0.0), row.get('actual_new_Pbase', 0.0),
                row.get('absolute_error', 0.0)))
        for error in report['errors']:
            lines.append('ERROR: ' + error)
        with open(text_path, 'w') as f:
            f.write('\n'.join(lines) + '\n')
        print('\n'.join(lines))
        return 0 if report['status'] == 'PASS' else 2


    if __name__ == '__main__':
        try:
            sys.exit(main())
        except Exception as exc:
            print('V77 PBASE HANDOFF AUDIT ERROR: ' + str(exc))
            sys.exit(3)

    _result = _Namespace()
    for _name, _value in locals().items():
        if not _name.startswith('_result'):
            setattr(_result, _name, _value)
    return _result

PBASE_AUDIT = _build_pbase_audit()

def _build_probe():
    import json
    import math
    import os
    import re
    import sys
    import traceback

    from odbAccess import openOdb
    core = REPORT_CORE
    pressure_feedback_factor = GROUP_POLICY.pressure_feedback_factor
    PLASTIC_AZ_GROUPS = CONTROLLER.PLASTIC_AZ_GROUPS
    controller_config = CONTROLLER.controller_config
    normalize_state = CONTROLLER.normalize_state


    def read_text(path):
        with open(path, 'r') as f:
            return f.read()


    def read_json(path):
        with open(path, 'r') as f:
            return json.load(f)


    def write_json(path, data):
        with open(path, 'w') as f:
            json.dump(data, f, indent=2, sort_keys=True, ensure_ascii=True)


    def norm(value):
        return str(value).strip().upper()


    def ci_get(mapping, key, default=None):
        for k, v in (mapping or {}).items():
            if norm(k) == norm(key):
                return v
        return default


    def median(values):
        ordered = sorted(float(value) for value in values)
        count = len(ordered)
        if not count:
            return 0.0
        middle = count // 2
        if count % 2:
            return ordered[middle]
        return 0.5 * (ordered[middle - 1] + ordered[middle])


    def overshoot_rejection_eligible(controller, group, endpoint,
                                     controller_cfg, passive_audit=None):
        """Return whether this trial actively advanced ``group``.

        When the planner persisted a command interval, that interval is
        authoritative.  A positive endpoint is used only for legacy/coupled states
        that have no interval maps.  Passive structural response remains fully
        measured but cannot reject another group's actively loaded trial.
        """
        if passive_audit is not None:
            return not bool(passive_audit.get('allowed', False))
        if not bool(controller_cfg.get(
                'overshoot_rejection_trial_advanced_groups_only', False)):
            return True
        previous_map = dict(
            (controller or {}).get('trial_previous_lambda_by_region', {}) or {})
        command_map = dict(
            (controller or {}).get('trial_command_lambda_by_region', {}) or {})
        command_epsilon = float(controller_cfg.get(
            'overshoot_rejection_command_delta_epsilon', 1.0e-12))
        pressure_epsilon = float(controller_cfg.get(
            'overshoot_rejection_applied_pressure_epsilon_MPa', 1.0e-12))
        if previous_map or command_map:
            if group not in command_map:
                return False
            previous = float(ci_get(previous_map, group, command_map[group]))
            command = float(ci_get(command_map, group, previous))
            return command > previous + command_epsilon
        return float(endpoint) > pressure_epsilon


    def assembly_set_labels(assembly, set_name, instance_name):
        real = core.find_real_set_name(assembly, [set_name])
        if real is None:
            raise RuntimeError('Local Assembly Elset not found in ODB: ' + str(set_name))
        key = norm(real)
        region = assembly.elementSets[key]
        labels = set()
        for arr in region.elements:
            for elem in arr:
                try:
                    iname = elem.instanceName
                except Exception:
                    iname = instance_name
                if iname and norm(iname) != norm(instance_name):
                    continue
                labels.add(int(elem.label))
        if not labels:
            raise RuntimeError('No elements in local Assembly Elset: ' + str(set_name))
        return labels


    def local_plastic_state(frame, assembly, instance_name, previous_map, tolerance, fraction_threshold,
                            config=None, element_maxima=None, element_labels_by_group=None):
        if no_plastic_material_model(config):
            return dict((group, {
                'status': 'PEEQ_DISABLED_NO_PLASTIC',
                'current_trigger': False, 'plastic_started_after': False,
                'previous_plastic_started': False,
                'total_elements': 0, 'yielded_elements': 0,
                'yielded_element_fraction': 0.0,
                'max_peeq': 0.0, 'median_element_max_peeq': 0.0,
            }) for group in PLASTIC_AZ_GROUPS)
        labels_by_group = {}
        for group in PLASTIC_AZ_GROUPS:
            idx = int(group.split('_')[1])
            labels_by_group[group] = (set(element_labels_by_group[group])
                if element_labels_by_group is not None else
                assembly_set_labels(assembly, 'AZ_L_sur_%02d' % idx, instance_name))
        maxima = dict((g, dict((lab, 0.0) for lab in labels)) for g, labels in labels_by_group.items())
        if (config or {}).get('diagnostic_peeq_enabled', False) and element_maxima is None:
            raise RuntimeError('Diagnostic policy requires verified paired PEEQ maxima')
        if element_maxima is not None:
            expected = set().union(*labels_by_group.values())
            if set(element_maxima) != expected:
                raise RuntimeError('Diagnostic PEEQ maxima do not cover the main AZ elements')
            for group, values in maxima.items():
                for label in values:
                    value = float(element_maxima[label])
                    if math.isnan(value) or math.isinf(value) or value < 0.0:
                        raise RuntimeError('Invalid paired diagnostic PEEQ maximum')
                    values[label] = value
        elif 'PEEQ' in frame.fieldOutputs:
            for value in frame.fieldOutputs['PEEQ'].values:
                try:
                    iname = value.instance.name
                except Exception:
                    iname = instance_name
                if norm(iname) != norm(instance_name):
                    continue
                lab = int(value.elementLabel)
                try:
                    peeq = float(value.data)
                except Exception:
                    peeq = float(value.data[0])
                for group in PLASTIC_AZ_GROUPS:
                    if lab in maxima[group] and peeq > maxima[group][lab]:
                        maxima[group][lab] = peeq
        out = {}
        for group in PLASTIC_AZ_GROUPS:
            values = list(maxima[group].values())
            yielded = len([x for x in values if x > tolerance])
            total = len(values)
            frac = float(yielded) / float(total) if total else 0.0
            trigger = frac >= fraction_threshold
            prev = bool((previous_map or {}).get(group, False))
            out[group] = {
                'total_elements': total,
                'yielded_elements': yielded,
                'yielded_element_fraction': frac,
                'current_trigger': trigger,
                'previous_plastic_started': prev,
                'plastic_started_after': bool(prev or trigger),
                'max_peeq': max(values) if values else 0.0,
                'median_element_max_peeq': median(values),
            }
        return out


    def main():
        if len(sys.argv) < 6:
            raise RuntimeError('Usage: abaqus python v82_probe_odb.py JOB INP STATE_JSON OUTPUT_JSON CONFIG_JSON')
        job = sys.argv[1]
        inp_path = os.path.abspath(sys.argv[2])
        state_path = os.path.abspath(sys.argv[3])
        output_path = os.path.abspath(sys.argv[4])
        config_path = os.path.abspath(sys.argv[5])
        odb_path = os.path.abspath(job + '.odb') if not os.path.isabs(job) else job
        if not odb_path.lower().endswith('.odb'):
            odb_path += '.odb'
        inp_text = read_text(inp_path)
        state = read_json(state_path)
        config = read_json(config_path)
        controller = normalize_state(state.get('v82_controller_state', {}), config)
        controller_cfg = controller_config(config)
        instance_name = str(state.get('target_instance') or core.infer_target_instance_from_input(inp_text))
        core.set_target_instance(instance_name)
        ds = core.parse_dsload_pressures(inp_text)
        p_ref = state.get('p_ref_by_surface', {}) or {}
        pbase = state.get('base_pressure_by_surface', {}) or {}
        lambdas = state.get('group_lambda', {}) or {}
        l0_map = state.get('original_L0_by_set', {}) or {}
        surface_length = state.get('surface_length_set', {}) or {}
        tolerance = float(config.get('peeq_tolerance', 1.0e-6))
        fraction_threshold = float(config.get('yielded_az_element_fraction_threshold', 0.5))
        overshoot_tol = float((config.get('v82_serial_controller', {}) or {}).get('overshoot_relative_tolerance', 0.03))
        promote_equivalent = bool(
            controller_cfg.get('promote_equivalent_lambda_into_command_lambda', False))
        target_lambda = float(controller_cfg.get('target_lambda', 1.0))
        acceptance_upper = float(
            controller_cfg.get('equivalent_lambda_acceptance_upper_limit', target_lambda))
        acceptance_epsilon = max(0.0, float(
            controller_cfg.get('equivalent_lambda_acceptance_epsilon', 0.0)))
        effective_acceptance_upper = acceptance_upper + acceptance_epsilon
        step_amp = core.parse_step_default_amplitude(inp_text)

        odb = openOdb(odb_path, readOnly=True)
        try:
            if not odb.steps:
                raise RuntimeError('ODB has no steps')
            step_name = list(odb.steps.keys())[-1]
            step = odb.steps[step_name]
            step_time_period_value = float(step.timePeriod)
            frames = list(step.frames)
            if not frames:
                raise RuntimeError('ODB selected step has no frames')
            main_last_frame_index = len(frames) - 1
            final_diagnostic = None

            def retains_accepted_pressure(frame_time):
                reference = controller.get('sync_accepted_pressure_reference', {}) or {}
                accepted_applied = reference.get('applied_pressure_by_surface', {}) or {}
                accepted_base = reference.get('base_pressure_by_surface', {}) or {}
                factor = (1.0 if step_amp == 'STEP' else
                          float(frame_time) / max(step_time_period_value, 1.0e-30))
                for surface, old_delta in accepted_applied.items():
                    old_total = float(accepted_base.get(surface, 0.0)) + float(old_delta)
                    new_total = float(ci_get(pbase, surface, 0.0)) + factor * float(
                        (ds.get(surface) or {}).get('value', 0.0))
                    if new_total < old_total - max(1.0e-12, abs(old_total) * 1.0e-10):
                        return False
                return True

            assembly = odb.rootAssembly
            frame_rows = []
            safe_index = 0
            first_unsafe = None
            any_relative_overshoot = False
            rejection_eligible_groups = []
            passive_audit_by_group = {}
            for index, frame in enumerate(frames):
                factor = 1.0 if step_amp == 'STEP' else max(0.0, min(1.0, float(frame.frameValue) / max(step_time_period_value, 1.0e-30)))
                eq_by_group = {}
                rel_by_group = {}
                max_rel = -1.0e99
                max_eq = -1.0e99
                promotion_by_group = {}
                above_target_groups = []
                diagnostic_above_target_groups = []
                passive_diagnostic_above_target_groups = []
                diagnostic_max_rel = -1.0e99
                for idx in range(1, 16):
                    group = 'AZ_%02d' % idx
                    surface = 'AZ_p_surface_%02d' % idx
                    set_name = ci_get(surface_length, surface, 'AZ_L_sur_%02d' % idx)
                    L0 = float(ci_get(l0_map, set_name, 0.0))
                    if L0 <= 0.0:
                        raise RuntimeError('Missing positive L0 for ' + set_name)
                    L, ordering = core.measure_set_at_frame(assembly, frame, set_name)
                    pref = abs(float(ci_get(p_ref, surface, 0.0)))
                    if pref <= 0.0:
                        raise RuntimeError('Missing positive P_ref for ' + surface)
                    base = max(0.0, float(ci_get(pbase, surface, 0.0)))
                    endpoint = max(0.0, float((ds.get(surface) or {}).get('value', 0.0)))
                    passive_audit = None
                    if config.get('synchronized_az_loading', {}).get(
                            'accepted_pressure_plateau_passive_exception', False):
                        passive_audit = passive_pressure_acceptance(
                            state, group, endpoint, base, config)
                        passive_audit_by_group[group] = passive_audit
                    rejection_eligible = overshoot_rejection_eligible(
                        controller, group, endpoint, controller_cfg, passive_audit)
                    if rejection_eligible and group not in rejection_eligible_groups:
                        rejection_eligible_groups.append(group)
                    history = base + factor * endpoint
                    feedback = pressure_feedback_factor(group, L0, L)
                    eq = history / max(pref * feedback, 1.0e-30)
                    cmd = max(0.0, float(ci_get(lambdas, group, 0.0)))
                    rel = (eq - cmd) / max(cmd, 1.0e-30) if cmd > 0.0 else (0.0 if eq <= 1.0e-14 else 1.0e99)
                    eq_by_group[group] = eq
                    rel_by_group[group] = rel
                    if rel > diagnostic_max_rel:
                        diagnostic_max_rel = rel
                    if rejection_eligible and rel > max_rel:
                        max_rel = rel
                    if eq > max_eq:
                        max_eq = eq
                    if (group in PLASTIC_AZ_GROUPS and
                            eq > cmd + 1.0e-12 and
                            eq <= effective_acceptance_upper + 1.0e-12):
                        promotion_by_group[group] = eq
                    if eq > effective_acceptance_upper + 1.0e-12:
                        diagnostic_above_target_groups.append(group)
                        if rejection_eligible:
                            above_target_groups.append(group)
                        else:
                            passive_diagnostic_above_target_groups.append(group)
                relative_overshoot = max_rel > overshoot_tol + 1.0e-12
                any_relative_overshoot = any_relative_overshoot or relative_overshoot
                # V87 accepts a converged final state whose physical equivalent
                # lambda is at or below the configured physical acceptance ceiling.
                # Per-AZ accepted lambda is clamped to target; a frame above the
                # configured ceiling retains V86 safe-frame rollback behavior.
                safe = (not above_target_groups) if promote_equivalent else (not relative_overshoot)
                # Lock the rollback point to the last safe frame immediately before
                # the first overshoot. A later frame that happens to return inside
                # tolerance must not erase the fact that the path already crossed
                # the unsafe plastic expansion branch.
                if safe and first_unsafe is None:
                    safe_index = index
                elif (not safe) and first_unsafe is None:
                    first_unsafe = index
                frame_rows.append({
                    'frame_index': index,
                    'frame_time': float(frame.frameValue),
                    'load_factor': factor,
                    'max_relative_lambda_overshoot': max_rel,
                    'diagnostic_max_relative_lambda_overshoot_all_AZ':
                        diagnostic_max_rel,
                    'max_equivalent_lambda': max_eq,
                    'relative_overshoot_exceeded': relative_overshoot,
                    'above_target_groups': above_target_groups,
                    'diagnostic_above_target_groups_all_AZ':
                        diagnostic_above_target_groups,
                    'passive_diagnostic_above_target_groups':
                        passive_diagnostic_above_target_groups,
                    'equivalent_lambda_promotion_by_AZ': promotion_by_group,
                    'safe': safe,
                    'equivalent_lambda_by_AZ': eq_by_group,
                    'relative_overshoot_by_AZ': rel_by_group,
                })
            main_snapshots = None
            if config.get('diagnostic_peeq_enabled', False):
                # Abaqus native field handles can alias across open ODBs. Finish
                # every main read, then close it before opening any diagnostic.
                main_snapshots = [diagnostic_main_snapshot(
                    inp_text, odb, step_name, odb.steps[step_name].frames[index], config)
                    for index in range(main_last_frame_index + 1)]
                odb.close()
                odb = None
                frames = assembly = step = frame = None
                # Only missing same-load frames are recoverable. All integrity
                # failures still propagate; failed attempts never become PEEQ.
                for candidate in range(main_last_frame_index, 0, -1):
                    if not retains_accepted_pressure(frame_rows[candidate]['frame_time']):
                        continue
                    try:
                        final_diagnostic = diagnostic_peeq_source(
                            odb_path, inp_path, None, step_name, None, config,
                            controller.get('local_postyield_applied_groups', []),
                            main_snapshot=main_snapshots[candidate])
                    except DiagnosticFrameUnavailable:
                        continue
                    frame_rows = frame_rows[:candidate + 1]
                    break
                if final_diagnostic is None:
                    write_json(os.path.join(os.path.dirname(output_path),
                        'DIAGNOSTIC_PAIR_UNAVAILABLE_%s.json' % job), {
                            'status': 'PRIOR_ACCEPTED_COMPLETE_PAIR_REQUIRED',
                            'main_job': job, 'accepted_state_changed': False,
                            'reason': 'NO_EXACT_CONVERGED_PAIR_RETAINING_ACCEPTED_PRESSURE'})
                    raise DiagnosticFrameUnavailable('No exact pair retaining accepted pressure: ' + job)
                first_unsafe = next((row['frame_index'] for row in frame_rows
                                     if not row['safe']), None)
                safe_index = max([row['frame_index'] for row in frame_rows
                    if row['safe'] and (first_unsafe is None or row['frame_index'] < first_unsafe)] or [0])
                any_relative_overshoot = any(row['relative_overshoot_exceeded'] for row in frame_rows)
            final_index = len(frame_rows) - 1
            final_plastic = local_plastic_state(
                None if main_snapshots else frames[final_index], assembly, instance_name,
                controller.get('plastic_started_by_region', {}), tolerance, fraction_threshold, config,
                final_diagnostic['element_maxima'] if final_diagnostic else None,
                main_snapshots[final_index]['main_sets'] if main_snapshots else None)
            any_final_plastic = any(bool(row.get('plastic_started_after', False))
                                    for row in final_plastic.values())
            overshoot = first_unsafe is not None
            selected_index = safe_index if overshoot else final_index
            # Before the first local plastic event, a large diagnostic equivalent
            # lambda is not used as an overshoot rollback trigger.  Coupled elastic
            # feedback remains governed by the existing pressure/length iteration.
            # Reset the frame selection as well, so a later failed-state report does
            # not accidentally consume a stale preplastic safe-frame index.
            if (controller.get('phase') == 'COUPLED_PREPLASTIC' and not any_final_plastic
                    and not strict_equivalent_lambda_acceptance(config)):
                overshoot = False
                first_unsafe = None
                selected_index = final_index
            safe_diagnostic = final_diagnostic
            if config.get('diagnostic_peeq_enabled', False) and selected_index != final_index:
                safe_diagnostic = None
                for candidate in range(selected_index, 0, -1):
                    if not frame_rows[candidate]['safe'] or not retains_accepted_pressure(frame_rows[candidate]['frame_time']):
                        continue
                    try:
                        safe_diagnostic = diagnostic_peeq_source(
                            odb_path, inp_path, None, step_name, None, config,
                            controller.get('local_postyield_applied_groups', []),
                            main_snapshot=main_snapshots[candidate])
                    except DiagnosticFrameUnavailable:
                        continue
                    selected_index = candidate
                    break
                if safe_diagnostic is None:
                    write_json(os.path.join(os.path.dirname(output_path),
                        'DIAGNOSTIC_PAIR_UNAVAILABLE_%s.json' % job), {
                            'status': 'PRIOR_ACCEPTED_COMPLETE_PAIR_REQUIRED',
                            'main_job': job, 'accepted_state_changed': False,
                            'reason': 'NO_EXACT_SAFE_PAIR_RETAINING_ACCEPTED_PRESSURE'})
                    raise DiagnosticFrameUnavailable('No exact safe pair retaining accepted pressure: ' + job)
            safe_plastic = local_plastic_state(
                None if main_snapshots else frames[selected_index], assembly, instance_name,
                controller.get('plastic_started_by_region', {}), tolerance, fraction_threshold, config,
                safe_diagnostic['element_maxima'] if safe_diagnostic else None,
                main_snapshots[selected_index]['main_sets'] if main_snapshots else None)
            selected_row = frame_rows[selected_index]
            promoted_equivalent = (
                dict(selected_row.get('equivalent_lambda_promotion_by_AZ', {}) or {})
                if promote_equivalent and not overshoot else {})
            out = {
                'format': 'V82_ODB_PROBE_1',
                'job': os.path.basename(odb_path)[:-4],
                'input': inp_path,
                'odb': odb_path,
                'step_name': step_name,
                'step_time_period': step_time_period_value,
                'phase': controller.get('phase'),
                'overshoot_relative_tolerance': overshoot_tol,
                'equivalent_lambda_acceptance_upper_limit': acceptance_upper,
                'equivalent_lambda_acceptance_epsilon': acceptance_epsilon,
                'equivalent_lambda_effective_upper_limit': effective_acceptance_upper,
                'overshoot_rejection_scope': (
                    'ACCEPTED_ACTUAL_PRESSURE_PLATEAU_EXEMPT'
                    if passive_audit_by_group else
                    'TRIAL_COMMAND_ADVANCED_AZ_ONLY'
                    if controller_cfg.get(
                        'overshoot_rejection_trial_advanced_groups_only', False)
                    else 'ALL_AZ'),
                'overshoot_rejection_eligible_groups': rejection_eligible_groups,
                'passive_pressure_acceptance_by_region': passive_audit_by_group,
                'overshoot_detected': bool(overshoot),
                'relative_overshoot_detected': bool(any_relative_overshoot),
                'promote_equivalent_lambda_into_command_lambda': bool(promote_equivalent),
                'equivalent_lambda_promotion_eligible': bool(promoted_equivalent),
                'promoted_equivalent_lambda_by_AZ': promoted_equivalent,
                'first_unsafe_frame_index': first_unsafe,
                'selected_safe_frame_index': selected_index,
                'selected_safe_frame_time': frame_rows[selected_index]['frame_time'],
                'final_frame_index': final_index,
                'final_frame_time': frame_rows[final_index]['frame_time'],
                'main_last_frame_index': main_last_frame_index,
                'diagnostic_pair_truncated_main_frames': final_index != main_last_frame_index,
                'diagnostic_pair_acceptance_rule': 'EXACT_CONVERGED_PAIR_NO_ACCEPTED_PRESSURE_REGRESSION',
                'final_plastic_by_region': final_plastic,
                'safe_plastic_by_region': safe_plastic,
                'diagnostic_peeq_source': {
                    'final': final_diagnostic['provenance'] if final_diagnostic else None,
                    'selected_safe': safe_diagnostic['provenance'] if safe_diagnostic else None,
                },
                'frames': frame_rows,
                'final_passive_diagnostic_above_target_groups': list(
                    frame_rows[final_index].get(
                        'passive_diagnostic_above_target_groups', []) or []),
            }
            if controller.get('phase') not in (
                    CONTROLLER.PHASE_SERIAL_PRE, CONTROLLER.PHASE_SERIAL_ALL):
                assert_strict_safe_frame(out, config, job)
            write_json(output_path, out)
            write_json(os.path.join(os.path.dirname(output_path), 'V82_FRAME_SELECTION.json'), {
                'format': 'V82_FRAME_SELECTION_1',
                'job': out['job'],
                'step_name': step_name,
                'frame_index': selected_index,
                'frame_time': out['selected_safe_frame_time'],
                'diagnostic_peeq_source': safe_diagnostic['provenance'] if safe_diagnostic else None,
                'reason': 'OVERSHOOT_SAFE_FRAME' if overshoot else 'CONTROLLED_REMESH_FINAL_FRAME',
            })
            print('V82 ODB probe: phase=%s overshoot=%s selected_frame=%d/%d' % (
                out['phase'], out['overshoot_detected'], selected_index, final_index))
            for group in PLASTIC_AZ_GROUPS:
                row = final_plastic[group]
                if row['current_trigger'] or row['previous_plastic_started']:
                    print('  %s plastic_started_after=%s fraction=%.8e' % (
                        group, row['plastic_started_after'], row['yielded_element_fraction']))
        finally:
            if odb is not None:
                odb.close()
        return 0


    if __name__ == '__main__':
        try:
            sys.exit(main() or 0)
        except Exception:
            text = traceback.format_exc()
            print(text)
            try:
                with open('V82_PROBE_ERROR.txt', 'w') as f:
                    f.write(text)
            except Exception:
                pass
            sys.exit(1)

    _result = _Namespace()
    for _name, _value in locals().items():
        if not _name.startswith('_result'):
            setattr(_result, _name, _value)
    return _result

PROBE = _build_probe()

def _build_console_guard():

    import ctypes
    import sys


    STD_INPUT_HANDLE = -10
    ENABLE_QUICK_EDIT_MODE = 0x0040
    ENABLE_EXTENDED_FLAGS = 0x0080


    def disable_quick_edit(attach_pid=None):
        kernel32 = ctypes.windll.kernel32
        if attach_pid is not None:
            kernel32.FreeConsole()
            if not kernel32.AttachConsole(int(attach_pid)):
                return False
        handle = kernel32.GetStdHandle(STD_INPUT_HANDLE)
        mode = ctypes.c_uint()
        if handle in (0, -1) or not kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
            return False
        guarded = (int(mode.value) | ENABLE_EXTENDED_FLAGS) & ~ENABLE_QUICK_EDIT_MODE
        return bool(kernel32.SetConsoleMode(handle, guarded))


    def main(argv=None):
        argv = list(sys.argv[1:] if argv is None else argv)
        attach_pid = int(argv[0]) if argv else None
        return 0 if disable_quick_edit(attach_pid) else 1


    if __name__ == '__main__':
        sys.exit(main())

    _result = _Namespace()
    for _name, _value in locals().items():
        if not _name.startswith('_result'):
            setattr(_result, _name, _value)
    return _result

CONSOLE_GUARD = _build_console_guard()
