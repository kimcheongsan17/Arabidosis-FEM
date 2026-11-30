# -*- coding: utf-8 -*-
"""V58 initial and remeshed-stage feedback solvers."""
from __future__ import print_function
import os
import sys
import hashlib

def _record_diagnostic_failure(folder, job, phase):
    import json
    import traceback
    path = os.path.join(folder, 'DIAGNOSTIC_FAILURE.json')
    if not os.path.isfile(path):
        with open(path, 'w') as stream:
            json.dump({'format': 'DIAGNOSTIC_FAILURE_1', 'status': 'FAIL',
                       'main_job': job, 'phase': phase,
                       'error': traceback.format_exc()}, stream, indent=2, sort_keys=True)


def _sync_enabled(config):
    return bool(config.get('synchronized_az_loading', {}).get('enabled', False))


def _sync_completion_overshoot(controller):
    """Apply the probe's verified passive-pressure exception at completion too."""
    audit = dict((controller or {}).get(
        'synchronized_az_completion_audit', {}) or {})
    values = dict(audit.get('explicit_equivalent_lambda_by_region', {}) or {})
    try:
        upper = float(audit['effective_completion_upper_limit'])
    except (KeyError, TypeError, ValueError, OverflowError):
        return [], None, values
    groups = []
    for group, value in values.items():
        try:
            if (float(value) > upper + 1.0e-12 and group not in
                    audit.get('passive_pressure_exception_groups', [])):
                groups.append(group)
        except (TypeError, ValueError, OverflowError):
            continue
    return sorted(groups), upper, values


def _sync_pressure_command_budget(pairs, previous, proposed, coefficients,
                                  base, config):
    """Limit the joint command contribution BEFORE forming exact pressures.

    A length-feedback correction is not silently clipped or called accepted.
    All advancing AZ commands use one scale, preserving a common load schedule.
    """
    if not _sync_enabled(config):
        return dict(proposed), None
    settings = config['synchronized_az_loading']
    groups = set(settings['groups'])
    limit = float(settings['max_command_pressure_increment_over_pref'])
    if limit <= 0.0:
        raise RuntimeError('Synchronized command-pressure budget must be positive')
    peak = 0.0
    for pair in pairs:
        group = pair['group']
        if group not in groups:
            continue
        surface = pair.get('surface', pair.get('pressure_surface'))
        pref = float(pair['p_ref'])
        if pref <= 0.0:
            raise RuntimeError('Synchronized AZ requires positive Pref: ' + group)
        slope = float(coefficients[surface])
        p0 = max(0.0, slope * float(previous[group]) - float(base.get(surface, 0.0)))
        p1 = max(0.0, slope * float(proposed[group]) - float(base.get(surface, 0.0)))
        peak = max(peak, max(0.0, p1 - p0) / pref)
    scale = min(1.0, limit / peak) if peak > 0.0 else 1.0
    out = dict(proposed)
    for group in groups:
        old = float(previous[group])
        out[group] = old + scale * max(0.0, float(proposed[group]) - old)
    return out, {'policy': 'JOINT_COMMAND_SCALE_NOT_POSTHOC_PRESSURE_CLAMP',
                 'command_scale': scale, 'requested_peak_delta_over_pref': peak,
                 'command_delta_budget_over_pref': limit,
                 'feedback_correction_included_in_budget': False}


def _sync_record_trial(state, previous, command, config):
    if not _sync_enabled(config):
        return
    groups = config['synchronized_az_loading']['groups']
    state['trial_previous_lambda_by_region'] = dict((g, float(previous[g])) for g in groups)
    state['trial_command_lambda_by_region'] = dict((g, float(command[g])) for g in groups)
    advanced = [g for g in groups if float(command[g]) > float(previous[g]) + 1.0e-15]
    plastic = set(config['v82_serial_controller']['plastic_groups'])
    state['trial_active_groups'] = [g for g in advanced if g in plastic]
    state['trial_balanced_support_groups'] = [g for g in advanced if g not in plastic]
    representative = state.get('trial_active_group')
    if representative in groups:
        state['trial_previous_lambda'] = float(previous[representative])
        state['trial_command_lambda'] = float(command[representative])


def _sync_save_accepted(folder, state, accepted, controller, probe, config, lengths=None):
    if not _sync_enabled(config) or bool((probe or {}).get('overshoot_detected', False)):
        return None
    COMMON.assert_strict_safe_frame(probe, config, state['job'])
    import json
    import math
    audit = controller.get('synchronized_az_completion_audit', {}) or {}
    if config.get('individual_az_completion_remesh', False):
        arrivals = controller.get('individual_completion_arrival_by_region', {}) or {}
        for group in controller.get('individual_completion_new_groups', []) or []:
            surface = 'AZ_p_surface_' + group.split('_')[1]
            length_set = (state.get('surface_length_set', {}) or {}).get(surface)
            arrivals[group].update({
                'source_job': state['job'],
                'source_state_path': os.path.abspath(os.path.join(
                    folder, 'SYNC_ACCEPTED_' + state['job'] + '.json')),
                'reference_input_sha256': state.get('sync_reference_input_sha256'),
                'length_set': length_set,
                'accepted_length': (lengths or {}).get(length_set),
                'original_L0': (state.get('original_L0_by_set', {}) or {}).get(length_set),
                'Pbase_MPa': state['base_pressure_by_surface'][surface],
                'Papplied_MPa': state['applied_pressure_by_surface'][surface],
            })
        controller['individual_completion_arrival_by_region'] = arrivals
    equivalents = dict(audit.get('explicit_equivalent_lambda_by_region', {}) or {})
    anchors = {}
    upper = float(audit.get('effective_completion_upper_limit', 0.0))
    passive = audit.get('passive_pressure_acceptance_by_region', {}) or {}
    for group, value in equivalents.items():
        value = float(value)
        if math.isnan(value) or math.isinf(value) or value < 0.0:
            continue
        if value <= upper + 1.0e-12:
            anchors[group] = value
        elif (passive.get(group, {}) or {}).get('allowed') is True:
            anchors[group] = passive[group]['safe_anchor_equivalent_lambda']
    # Only committed solver endpoints create this reference. Never use a
    # proposed command, failed frame, or the replay job's unloaded frame zero.
    controller['sync_accepted_pressure_reference'] = {
        'source_job': state['job'],
        'reference_input_sha256': state.get('sync_reference_input_sha256'),
        'applied_pressure_by_surface': dict(state['applied_pressure_by_surface']),
        'base_pressure_by_surface': dict(state['base_pressure_by_surface']),
        'equivalent_lambda_by_region': equivalents,
        'safe_anchor_equivalent_by_region': anchors,
    }
    record = json.loads(json.dumps(state))
    record['actual_solved_command_lambda'] = dict(state['group_lambda'])
    record['group_lambda'] = dict(accepted)
    record['v82_controller_state'] = json.loads(json.dumps(controller))
    record['sync_accepted_state'] = True
    record['sync_collective_complete'] = bool(controller.get('sync_collective_complete', False))
    for name in ('SYNC_ACCEPTED_STATE.json', 'SYNC_ACCEPTED_' + state['job'] + '.json'):
        with open(os.path.join(folder, name), 'w') as stream:
            json.dump(record, stream, indent=2, sort_keys=True)
    return record


def _sync_publish_final_state(folder, record, config):
    if not _sync_enabled(config):
        return
    if not record or not record.get('sync_collective_complete', False):
        raise RuntimeError('Cannot publish synchronous success without collective accepted state')
    import json
    for name in ('V60_CURRENT_STATE.json', 'V48_CURRENT_STATE.json', 'V68_CURRENT_STATE.json'):
        with open(os.path.join(folder, name), 'w') as stream:
            json.dump(record, stream, indent=2, sort_keys=True)


def _sync_audit(folder, job, pairs, current, planned, before_lambda, after_lambda,
                base, config, budget=None):
    if not _sync_enabled(config):
        return
    import json
    groups = set(config['synchronized_az_loading']['groups'])
    rows = []
    for pair in pairs:
        if pair['group'] not in groups:
            continue
        surface = pair.get('surface', pair.get('pressure_surface'))
        rows.append({'group': pair['group'], 'surface': surface,
                     'Pref': float(pair['p_ref']),
                     'Pbase_bookkeeping_only': float(base.get(surface, 0.0)),
                     'Papplied_solved': float(current[surface]),
                     'Papplied_next': float(planned[surface]),
                     'delta_Papplied': float(planned[surface]) - float(current[surface]),
                     'solved_command_lambda': float(before_lambda[pair['group']]),
                     'next_command_lambda': float(after_lambda[pair['group']])})
    values = [row['next_command_lambda'] for row in rows]
    audit = {'format': 'AZ_SYNCHRONIZED_PRESSURE_AUDIT_1', 'job': job,
             'next_command_min': min(values), 'next_command_max': max(values),
             'actual_pressure_equality_enforced': False,
             'Pbase_is_mechanical_load': False, 'command_budget': budget, 'rows': rows}
    with open(os.path.join(folder, 'SYNC_PRESSURE_' + job + '.json'), 'w') as stream:
        json.dump(audit, stream, indent=2, sort_keys=True)
    print('SYNC AZ command next {0:.6f}..{1:.6f}; local pressures separately audited'.format(
        min(values), max(values)))

if len(sys.argv) < 2:
    raise SystemExit('Missing V58 subcommand')
_v58_command = sys.argv[1].strip().lower()
_v58_args = sys.argv[2:]

if _v58_command == 'initial':
    sys.argv = ['initial.py'] + _v58_args
    import V58_COMMON as COMMON
    """
    run_pressure_area_AZ_PEDI_TOP_open_boundary_length_singleAZ_PEDI2_groupLambda_noblend_win_v31b.py

    Job-3 pressure-open-boundary-length coupling. V79: independent AZ_01..AZ_15 lambda ramps with explicit one-to-one local length feedback.

    V27 adds CMD and CSV reporting of boundary-length changes relative to the previous iteration final frame.

    Purpose:
      - AZ: every numbered pressure surface is controlled by its own underlying pressure-surface region Elset.
            AZ_p_surface_XX uses the current and Job-3 lengths of the explicit Assembly Elset AZ_L_sur_XX.
      - PEDI: split into two top-like feedback volumes by default.
            PEDI_p_surface_01 is scaled using PEDI_L_sur_01;
            PEDI_p_surface_02 is scaled using PEDI_L_sur_02.
      - TOP: treated as one top-like feedback volume.
      - Field-only batch open-boundary-length extraction; no per-cell CSV files.
      - Effective volume correction: because open boundary length L is used as the representative length scale
            for 3D volume, the feedback exponent is set to gamma = 3.
            AZ, PEDI_01, PEDI_02, and TOP use the JSON-configured (L0/L)^3 factor.
      - No blending: each region uses raw open-boundary-length feedback from the beginning.
            AZ/PEDI/TOP feedback = (L0/L)^3 using each group's own length set
            P = P_ref * lambda_ramp * feedback

    Run:
      abaqus python run_pressure_area_AZ_PEDI_TOP_open_boundary_length_singleAZ_PEDI2_groupLambda_noblend_win_v31b.py

    Required default names in Job-3.inp:
      AZ_p_surface_01, AZ_p_surface_02, ...
      PEDI_p_surface_01, PEDI_p_surface_02
      PEDI_L_sur_01, PEDI_L_sur_02

    Edit SINGLE_FEEDBACK_GROUPS if your PEDI pressure/area names differ.
    """
    configured_feedback_factor = COMMON.GROUP_POLICY.pressure_feedback_factor
    pressure_feedback_inverse_proxy = COMMON.GROUP_POLICY.pressure_feedback_inverse_proxy
    load_policy_config = COMMON.GROUP_POLICY.load_policy_config
    local_az_length_set_for_surface = COMMON.GROUP_POLICY.local_az_length_set_for_surface
    initial_state = COMMON.CONTROLLER.initial_state
    normalize_state = COMMON.CONTROLLER.normalize_state
    after_success = COMMON.CONTROLLER.after_success
    PHASE_COUPLED = COMMON.CONTROLLER.PHASE_COUPLED
    IMMUTABLE_L0_SET_NAMES = COMMON.EXTRACT_31.IMMUTABLE_L0_SET_NAMES
    measure_boundary_lengths = COMMON.EXTRACT_31.measure_boundary_lengths

    import os
    import re
    import sys
    import csv
    import math
    import hashlib
    import shutil
    import datetime
    import subprocess
    import time
    import json
    import traceback

    # -----------------------------------------------------------------------------
    # User settings
    # -----------------------------------------------------------------------------
    BASE_INP = "Job-3.inp"
    IMMUTABLE_L0_SOURCE_NAME = "PREPARED_SOURCE_Job-3.inp"
    ABAQUS_CMD = "abaqus"
    # ABAQUS_CMD = r'"D:\Simulia\EstProducts\2023\win_b64\resources\install\cmdDirFeature\launcher.bat"'

    ABAQUS_CPUS = 1
    ABAQUS_GPUS = 1
    ABAQUS_MP_MODE = "mpi"
    ABAQUS_TERMINAL_MARKER_GRACE_SECONDS = 60.0
    ABAQUS_ARTIFACT_GRACE_SECONDS = 10.0
    ABAQUS_INTER_JOB_COOLDOWN_SECONDS = 20.0

    EXTRACTOR = "V58_REMESH.py"
    V82_PROBE = "V58_REMESH.py"
    CONFIG_JSON = "V58_CONFIG.json"
    WORK_DIR_BASE = "v31b_openL_noblend_PEDI2_groupLambda"
    WORK_DIR = None
    STATUS_FILE = "V77_31B_STATUS.json"
    EXIT_REMESHABLE_FAILURE = 20
    EXIT_MAX_ITER = 30
    EXIT_POSTPROCESS_FAILURE = 40
    EXIT_FATAL = 90
    CLEAN_WORK_DIR = False
    REMOVE_OLD_LOCK_FILES = True

    # AZ: auto-detect numbered pressure surfaces and map each one to the
    # user-defined same-numbered Assembly length Elset from V58_CONFIG.json.
    # No length is inferred from the *Surface region Elset.
    AZ_PRESSURE_REGEX = r"^AZ_p_surface_(\d+)$"
    AZ_GAMMA = 3.0
    AZ_MODE = "explicit_numbered_length_elset"

    # PEDI/top-like groups: one area set controls one or more pressure surfaces.
    # If your input name differs, edit here.
    SINGLE_FEEDBACK_GROUPS = [
        {
            "name": "PEDI_01",
            # First PEDI region. This group is controlled only by PEDI_L_sur_01.
            "area_set_candidates": ["PEDI_L_sur_01"],
            "pressure_surface_candidates": ["PEDI_p_surface_01"],
            "gamma": 3.0,
        },
        {
            "name": "PEDI_02",
            # Second PEDI region. Create these names in the input when splitting PEDI.
            "area_set_candidates": ["PEDI_L_sur_02"],
            "pressure_surface_candidates": ["PEDI_p_surface_02"],
            "gamma": 3.0,
        },
        {
            "name": "TOP",
            # Edit these if your input uses different names.
            "area_set_candidates": ["top_L_sur_01", "top_L_sur", "TOP_L_sur_01", "TOP_L_sur"],
            "pressure_surface_candidates": ["top_surface_p", "TOP_surface_p", "top_p_surface"],
            "gamma": 3.0,
        },
    ]
    # Feedback blending keeps AZ/PEDI/TOP pressures in a similar order during ramp-up.
    # beta = lambda_ramp ** FEEDBACK_BLEND_POWER
    # feedback_eff = (1-beta)*1 + beta*feedback_raw
    # FEEDBACK_BLEND_POWER = 1: feedback turns on linearly with ramp.
    # FEEDBACK_BLEND_POWER = 2: feedback is weak in early/mid ramp, full at lambda=1.
    FEEDBACK_BLEND_POWER = 2.0

    # Additional early-stage pressure-order balancing.
    # This keeps AZ/PEDI/TOP pressures closer during ramp-up, while recovering full
    # PV feedback at lambda=1. Effective feedback activation is:
    #   beta_eff = lambda^FEEDBACK_BLEND_POWER * lambda^PRESSURE_ORDER_BALANCE_POWER
    # Set USE_PRESSURE_ORDER_BALANCE=False to recover the v20 behavior.
    USE_PRESSURE_ORDER_BALANCE = True
    PRESSURE_ORDER_BALANCE_POWER = 2.0

    # Force full, region-specific feedback at the final ramp level.
    # During ramp-up, beta keeps AZ/PEDI/TOP pressures in a similar order.
    # Once lambda reaches RAMP_MAX, beta_eff is forced to 1.0 so each region uses
    # its own actual boundary-length feedback; AZ uses the approved pre-equation-change law and PEDI/TOP use P = Pref * (L0/L)^3.
    FORCE_FULL_FEEDBACK_AT_FINAL_RAMP = True

    # Optional ramp-only pressure surfaces with no area feedback. Leave empty if unused.
    RAMP_ONLY_SURFACES = []

    # Faster ramp defaults.
    START_RAMP = 0.20
    RAMP_STEP = 0.10
    RAMP_MAX = 1.0

    # If True, ramp advances only after current stage stabilizes. More robust but slower.
    # If False, ramp advances every iteration until 1.0, then stabilizes.
    HOLD_RAMP_UNTIL_STABLE = False

    MAX_ITER = 60
    # Stable criterion for external pressure-open boundary length coupling.
    # 10% is intentionally loose for multi-group exploratory runs.
    TOL_PRESSURE = 1.0e-1
    TOL_AREA = 1.0e-1

    SHOW_STA_TAIL_AFTER_JOB = True
    # Suppress verbose CSV/extractor messages in CMD; details are saved to extractor logs in work folder.
    QUIET_AREA_EXTRACTION = True

    # -----------------------------------------------------------------------------
    # Utilities
    # -----------------------------------------------------------------------------

    def write_json(path, data):
        with open(path, "w") as f:
            json.dump(data, f, indent=2, sort_keys=True)


    def write_status(status, **kwargs):
        if not WORK_DIR:
            return
        data = {
            "format": "V77_31B_STATUS_1",
            "status": status,
            "work_dir": os.path.abspath(WORK_DIR),
            "timestamp": now(),
        }
        data.update(kwargs)
        write_json(os.path.join(WORK_DIR, STATUS_FILE), data)


    def now():
        return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


    def msg(s):
        print("[{0}] {1}".format(now(), s))


    def sleep_uninterrupted(seconds):
        """Finish a cooldown even if Windows reports EINTR to Python 2 sleep."""
        deadline = time.time() + max(0.0, float(seconds))
        while True:
            remaining = deadline - time.time()
            if remaining <= 0.0:
                return
            try:
                time.sleep(remaining)
                return
            except (IOError, OSError) as exc:
                if (getattr(exc, "errno", None) == 4 or
                        "Interrupted function call" in str(exc)):
                    continue
                raise


    def read_text(path):
        with open(path, "r") as f:
            return f.read()


    def write_text(path, text):
        with open(path, "w") as f:
            f.write(text)


    def immutable_l0_sha256(lengths):
        rows = []
        for name in IMMUTABLE_L0_SET_NAMES:
            rows.append((str(name).upper(), immutable_l0_value(lengths, name)))
        rows.sort()
        payload = "\n".join("{0}={1:.17e}".format(name, value)
                            for name, value in rows)
        return hashlib.sha256(payload.encode("ascii")).hexdigest()


    def immutable_l0_value(lengths, set_name):
        wanted = str(set_name).upper()
        for name, value in lengths.items():
            if str(name).upper() == wanted:
                return float(value)
        raise RuntimeError("IMMUTABLE_L0 is missing set " + str(set_name))


    def resolve_immutable_l0_source(base_inp_path):
        """Resolve only PREPARED_SOURCE_Job-3.inp, never the analyzed Job-3 alias."""
        base_dir = os.path.dirname(os.path.abspath(base_inp_path))
        candidates = [
            os.path.join(base_dir, IMMUTABLE_L0_SOURCE_NAME),
            os.path.join(os.path.dirname(base_dir), IMMUTABLE_L0_SOURCE_NAME),
        ]
        checked = []
        for candidate in candidates:
            candidate = os.path.abspath(candidate)
            if candidate in checked:
                continue
            checked.append(candidate)
            if os.path.isfile(candidate):
                return candidate
        raise RuntimeError(
            "Cannot find {0}; checked: {1}".format(
                IMMUTABLE_L0_SOURCE_NAME, checked))


    def print_immutable_l0_values(lengths):
        labels = [("AZ_%02d" % i, "AZ_L_sur_%02d" % i)
                  for i in range(1, 16)]
        labels += [
            ("PEDI_01", "PEDI_L_sur_01"),
            ("PEDI_02", "PEDI_L_sur_02"),
            ("TOP", "top_L_sur"),
        ]
        for label, set_name in labels:
            print("  {0}: L0={1:.16e}".format(
                label, immutable_l0_value(lengths, set_name)))


    def make_unique_work_dir(base):
        """Return base, base_1, base_2, ... without deleting old results."""
        if not os.path.exists(base):
            return base
        i = 1
        while True:
            cand = "{0}_{1}".format(base, i)
            if not os.path.exists(cand):
                return cand
            i += 1


    def group_pressure_summaries(pairs, pressure_map):
        """Return pressure and P/Pref ranges grouped by group name."""
        order = []
        groups = {}
        for p in pairs:
            g = p["group"]
            if g not in groups:
                groups[g] = []
                order.append(g)
            surf = p["pressure_surface"]
            val = pressure_map.get(surf, None)
            if val is None:
                continue
            ratio = val / max(abs(p["p_ref"]), 1.0e-30)
            groups[g].append((val, ratio))
        rows = []
        for g in order:
            vals = [x[0] for x in groups[g]]
            rats = [x[1] for x in groups[g]]
            if vals:
                rows.append((g, len(vals), min(vals), max(vals), min(rats), max(rats)))
        return rows


    def print_group_pressure_table(title, pairs, pressure_map):
        print(title)
        for g, n, pmin, pmax, rmin, rmax in group_pressure_summaries(pairs, pressure_map):
            print("  {0:<6s} n={1:02d}: P = {2:.6e} ~ {3:.6e} MPa, P/Pref = {4:.4f} ~ {5:.4f}".format(
                str(g), n, pmin, pmax, rmin, rmax
            ))


    def print_length_progress_table(title, set_names, lengths, l0_ref, prev_lengths):
        print(title)
        for s in set_names:
            L = lengths[s]
            L0 = l0_ref[s]
            L_over_L0 = L / max(abs(L0), 1.0e-30)
            if prev_lengths is None:
                prev_text = "N/A"
            else:
                Lprev = prev_lengths[s]
                L_over_prev = L / max(abs(Lprev), 1.0e-30)
                dL_percent = (L_over_prev - 1.0) * 100.0
                prev_text = "L/Lprev={0:.6e}, dLprev={1:+.3f}%".format(L_over_prev, dL_percent)
            print("  {0:<16s}: L={1:.6e}, L/L0={2:.6e}, {3}".format(s, L, L_over_L0, prev_text))


    def tail_file(path, nlines=80):
        if not os.path.exists(path):
            return ""
        try:
            with open(path, "r") as f:
                lines = f.readlines()
            return "".join(lines[-nlines:])
        except Exception as e:
            return "Could not read {0}: {1}".format(path, str(e))


    def run_command(cmd, cwd=None):
        print("RUN:", cmd)
        ret = subprocess.call(cmd, cwd=cwd, shell=True)
        print("RETURN CODE:", ret)
        return ret


    def abaqus_terminal_status(work_dir, job):
        sta = tail_file(os.path.join(work_dir, job + ".sta"), 120).upper()
        if "THE ANALYSIS HAS COMPLETED SUCCESSFULLY" in sta:
            return "success"
        if "THE ANALYSIS HAS NOT BEEN COMPLETED" in sta:
            return "failure"
        return None


    def best_effort_watchdog_log(message):
        """Do not let a stale/closed visible-console handle defeat cleanup."""
        try:
            print(message)
        except Exception:
            pass


    def terminate_owned_process_tree(pid):
        """Terminate only the command tree launched by this driver."""
        sink = open(os.devnull, "w")
        try:
            killer = subprocess.Popen(
                ["taskkill", "/PID", str(int(pid)), "/T", "/F"],
                stdout=sink, stderr=sink)
            deadline = time.time() + 5.0
            while killer.poll() is None and time.time() < deadline:
                time.sleep(0.25)
            if killer.poll() is None:
                try:
                    killer.terminate()
                except Exception:
                    pass
                return -1
            return killer.returncode
        finally:
            sink.close()


    def run_abaqus_job_raw(cmd, cwd, job):
        print("RUN:", cmd)
        proc = subprocess.Popen(cmd, cwd=cwd, shell=True)
        terminal_status = None
        terminal_seen_at = None
        while True:
            ret = proc.poll()
            if ret is not None:
                print("RETURN CODE:", ret)
                return ret
            status = abaqus_terminal_status(cwd, job)
            if terminal_status is None and status is not None:
                terminal_status = status
                terminal_seen_at = time.time()
            elif status is not None and terminal_status is not None and status != terminal_status:
                raise RuntimeError("Conflicting Abaqus terminal markers for " + job)
            if (terminal_status is not None and terminal_seen_at is not None and
                    time.time() - terminal_seen_at >= ABAQUS_TERMINAL_MARKER_GRACE_SECONDS):
                terminate_owned_process_tree(proc.pid)
                best_effort_watchdog_log(
                    "ABAQUS TERMINAL MARKER WATCHDOG: status={0}, grace={1:.1f}s, owned_pid={2}".format(
                        terminal_status, ABAQUS_TERMINAL_MARKER_GRACE_SECONDS, proc.pid))
                for unused in range(20):
                    ret = proc.poll()
                    if ret is not None:
                        break
                    time.sleep(0.5)
                if terminal_status == "success":
                    best_effort_watchdog_log(
                        "RETURN CODE: 0 (terminal success marker; stale owned launcher tree closed)")
                    return 0
                best_effort_watchdog_log(
                    "RETURN CODE: 1 (terminal failure marker; stale owned launcher tree closed)")
                return 1
            time.sleep(2.0)


    def run_abaqus_job(cmd, cwd, job):
        try:
            COMMON.prepare_diagnostic_pair(cwd, job)
        except Exception:
            _record_diagnostic_failure(cwd, job, 'PREPARE')
            raise
        COMMON.record_gui_solver_input(cwd, job)
        main_rc = run_abaqus_job_raw(cmd, cwd, job)
        try:
            COMMON.run_diagnostic_after_main(cwd, job, run_abaqus_job_raw)
        except Exception:
            _record_diagnostic_failure(cwd, job, 'SOLVE')
            raise
        return main_rc


    def completed_artifact_signature(paths):
        signature = []
        try:
            for path in paths:
                if not os.path.exists(path) or os.path.getsize(path) <= 0:
                    return None
                if path.lower().endswith('.json'):
                    with open(path, 'r') as artifact_file:
                        json.load(artifact_file)
                signature.append((path, os.path.getsize(path), os.path.getmtime(path)))
        except Exception:
            return None
        return tuple(signature)


    def run_abaqus_artifact_command(cmd, cwd, artifact_paths):
        """Finish an owned Abaqus-Python task once final artifacts are stable."""
        print("RUN:", cmd)
        proc = subprocess.Popen(cmd, cwd=cwd, shell=True)
        stable_signature = None
        stable_since = None
        while True:
            ret = proc.poll()
            if ret is not None:
                print("RETURN CODE:", ret)
                return ret
            signature = completed_artifact_signature(artifact_paths)
            # Keep prior valid proof across a transient Windows sharing/read
            # failure; only a new valid size/mtime signature resets the clock.
            if signature is not None and signature != stable_signature:
                stable_signature = signature
                stable_since = time.time()
            if (stable_signature is not None and stable_since is not None and
                    time.time() - stable_since >= ABAQUS_ARTIFACT_GRACE_SECONDS):
                print("ABAQUS ARTIFACT WATCHDOG: complete JSON artifacts stable for {0:.1f}s; owned_pid={1}".format(
                    ABAQUS_ARTIFACT_GRACE_SECONDS, proc.pid))
                terminate_owned_process_tree(proc.pid)
                for unused in range(20):
                    ret = proc.poll()
                    if ret is not None:
                        break
                    time.sleep(0.5)
                print("RETURN CODE: 0 (complete stable artifacts; stale owned Abaqus-Python tree closed)")
                return 0
            time.sleep(2.0)


    def normalize_float_token(x):
        return x.replace("D", "E").replace("d", "e")


    def parse_keyword_names(inp_text, keyword, attr_name):
        names = []
        for line in inp_text.splitlines():
            st = line.strip()
            if not st.lower().startswith(keyword.lower()):
                continue
            m = re.search(r"(?i)(?:^|,)\s*" + re.escape(attr_name) + r"\s*=\s*([^,\s]+)", st)
            if m:
                names.append(m.group(1).strip())
        return names


    def list_all_area_sets(inp_text):
        names = []
        names += parse_keyword_names(inp_text, "*Elset", "elset")
        names += parse_keyword_names(inp_text, "*Nset", "nset")
        seen = {}
        out = []
        for n in names:
            k = n.upper()
            if k not in seen:
                seen[k] = True
                out.append(n)
        return out


    def list_all_dsload_pressures(inp_text):
        found = []
        lines = inp_text.splitlines()
        in_dsload = False
        for line in lines:
            st = line.strip()
            if st.startswith("*"):
                in_dsload = st.lower().startswith("*dsload")
                continue
            if in_dsload and st and not st.startswith("**"):
                parts = [p.strip() for p in st.split(",")]
                if len(parts) >= 3 and parts[1].upper() == "P":
                    try:
                        val = float(normalize_float_token(parts[2]))
                    except Exception:
                        val = parts[2]
                    found.append((parts[0], val))
        return found


    def parse_surface_region_elsets(inp_text):
        """Return exact Surface name -> one exact referenced region Elset and side."""
        lines = inp_text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
        out = {}
        i = 0
        while i < len(lines):
            st = lines[i].strip()
            if not st.lower().startswith("*surface"):
                i += 1
                continue
            m = re.search(r"(?i)(?:^|,)\s*name\s*=\s*([^,]+)", st)
            name = m.group(1).strip() if m else None
            rows = []
            j = i + 1
            while j < len(lines) and not lines[j].lstrip().startswith("*"):
                row = lines[j].strip()
                if row and not row.startswith("**"):
                    rows.append(row)
                j += 1
            if name:
                parsed = []
                for row in rows:
                    parts = [x.strip() for x in row.split(",")]
                    if len(parts) >= 2 and parts[0]:
                        parsed.append((parts[0], parts[1].upper()))
                out[name.upper()] = {"surface": name, "rows": parsed}
            i = j
        return out


    def write_local_az_mapping_audit(work_dir, pairs, L0_by_set=None, L_by_set=None):
        rows = []
        for p in sorted([x for x in pairs if x.get("family", x.get("group")) == "AZ"], key=lambda x: x.get("num", 0)):
            row = {
                "index": int(p["num"]),
                "pressure_surface": p["pressure_surface"],
                "local_length_set": p["area_set"],
                "surface_side": p.get("surface_side"),
                "P_ref": float(p["p_ref"]),
            }
            if L0_by_set is not None and p["area_set"] in L0_by_set:
                row["L0"] = float(L0_by_set[p["area_set"]])
            if L_by_set is not None and p["area_set"] in L_by_set:
                row["L"] = float(L_by_set[p["area_set"]])
                if row.get("L0"):
                    row["L_over_L0"] = row["L"] / row["L0"]
            rows.append(row)
        cfg = load_policy_config()
        local_cfg = cfg.get("az_local_surface_feedback", {})
        path = os.path.join(work_dir, str(local_cfg.get("mapping_audit_filename", "V78_1_AZ_EXPLICIT_LENGTH_SET_MAPPING.json")))
        write_json(path, {
            "format": "V78_1_EXPLICIT_AZ_LENGTH_SET_MAPPING_1",
            "length_source_mode": "EXPLICIT_NUMBERED_ASSEMBLY_ELSET",
            "common_control_lambda": False,
            "independent_control_lambda_per_surface": True,
            "surface_count": len(rows),
            "rows": rows,
        })


    def parse_assembly_elset_elements(inp_text):
        lines = inp_text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
        out = {}
        i = 0
        while i < len(lines):
            st = lines[i].strip()
            if not st.lower().startswith("*elset"):
                i += 1
                continue
            name_m = re.search(r"(?i)(?:^|,)\s*elset\s*=\s*([^,\s]+)", st)
            inst_m = re.search(r"(?i)(?:^|,)\s*instance\s*=\s*([^,\s]+)", st)
            j = i + 1
            rows = []
            while j < len(lines) and not lines[j].lstrip().startswith("*"):
                row = lines[j].strip()
                if row and not row.startswith("**"):
                    rows.append(row)
                j += 1
            if name_m and inst_m:
                values = []
                generate = "generate" in st.lower()
                for row in rows:
                    toks = [x.strip() for x in row.split(",") if x.strip()]
                    if generate and len(toks) >= 3:
                        a, b, inc = int(toks[0]), int(toks[1]), int(toks[2])
                        values.extend(list(range(a, b + (1 if inc > 0 else -1), inc)))
                    else:
                        values.extend(int(x) for x in toks)
                out[name_m.group(1).upper()] = {"name": name_m.group(1), "instance": inst_m.group(1), "elements": set(values)}
            i = j
        return out


    def detect_az_pairs(inp_text):
        """Map AZ_p_surface_XX to the exact user-defined AZ_L_sur_XX set."""
        p_re = re.compile(AZ_PRESSURE_REGEX, re.I)
        pressures = list_all_dsload_pressures(inp_text)
        area_names = list_all_area_sets(inp_text)
        area_upper = dict((a.upper(), a) for a in area_names)
        surface_map = parse_surface_region_elsets(inp_text)
        cfg = load_policy_config()
        local_cfg = cfg.get("az_local_surface_feedback", {})
        expected_count = int(local_cfg.get("expected_surface_count", 15))

        p_by_num = {}
        pref_by_num = {}
        for surface_name, value in pressures:
            match = p_re.match(surface_name)
            if match:
                index = int(match.group(1))
                p_by_num[index] = surface_name
                pref_by_num[index] = float(value)
        nums = sorted(p_by_num.keys())
        if bool(local_cfg.get("require_exact_index_sequence", True)):
            expected = list(range(1, expected_count + 1))
            if nums != expected:
                raise RuntimeError("AZ local pressure indices must be exactly %r; found %r" % (expected, nums))

        pairs = []
        used_sets = {}
        for index in nums:
            surface = p_by_num[index]
            meta = surface_map.get(surface.upper())
            if meta is None or not meta.get("rows"):
                raise RuntimeError("*Surface definition missing for local AZ pressure surface " + surface)
            rows = list(meta.get("rows", []))
            if bool(local_cfg.get("require_one_surface_region_row", True)) and len(rows) != 1:
                raise RuntimeError("Local AZ surface must reference exactly one region Elset: %s rows=%r" % (surface, rows))
            side = rows[0][1]
            if side not in ("SPOS", "SNEG"):
                raise RuntimeError("AZ surface %s has unsupported side %s" % (surface, side))

            requested_set = local_az_length_set_for_surface(surface, cfg)
            actual_set = area_upper.get(requested_set.upper())
            if actual_set is None:
                raise RuntimeError("Explicit AZ length Assembly Elset is missing: %s for %s" % (requested_set, surface))
            parsed_elsets = parse_assembly_elset_elements(inp_text)
            local_meta = parsed_elsets.get(actual_set.upper())
            region_name = rows[0][0]
            region_meta = parsed_elsets.get(region_name.upper())
            if local_meta is None or region_meta is None:
                raise RuntimeError("Could not parse explicit local/pressure region Elsets for %s: %s / %s" % (surface, actual_set, region_name))
            if bool(local_cfg.get("require_surface_region_element_match", True)) and local_meta["elements"] != region_meta["elements"]:
                raise RuntimeError("Explicit local AZ length set does not match pressure region for %s: %s vs %s" % (surface, actual_set, region_name))
            if bool(local_cfg.get("require_unique_length_elsets", True)):
                prior = used_sets.get(actual_set.upper())
                if prior is not None:
                    raise RuntimeError("Explicit AZ length set reused by two surfaces: %s and %s -> %s" % (prior, surface, actual_set))
                used_sets[actual_set.upper()] = surface
            pairs.append({
                "group": "AZ_%02d" % index,
                "family": "AZ",
                "kind": "explicit_numbered_length_elset",
                "num": index,
                "pressure_surface": surface,
                "area_set": actual_set,
                "surface_side": side,
                "p_ref": pref_by_num[index],
                "gamma": AZ_GAMMA,
                "mode": "local",
            })
        return pairs, [], []


    def _first_existing_area(cfg, area_names_upper):
        candidates = []
        if "area_set_candidates" in cfg:
            candidates.extend(cfg["area_set_candidates"])
        if "area_set" in cfg:
            candidates.append(cfg["area_set"])
        for name in candidates:
            if name.upper() in area_names_upper:
                return area_names_upper[name.upper()]
        raise RuntimeError("Single feedback group area set not found. Tried: " + str(candidates))


    def _existing_pressure_surfaces(cfg, ds):
        candidates = []
        if "pressure_surface_candidates" in cfg:
            candidates.extend(cfg["pressure_surface_candidates"])
        if "pressure_surfaces" in cfg:
            candidates.extend(cfg["pressure_surfaces"])
        found = []
        for name in candidates:
            if name in ds and name not in found:
                found.append(name)
        if not found:
            raise RuntimeError("Single feedback pressure surface not found in *Dsload. Tried: " + str(candidates))
        return found


    def build_single_group_pairs(inp_text):
        ds = dict((s, val) for s, val in list_all_dsload_pressures(inp_text))
        area_names_upper = dict((a.upper(), a) for a in list_all_area_sets(inp_text))
        pairs = []
        for cfg in SINGLE_FEEDBACK_GROUPS:
            real_aset = _first_existing_area(cfg, area_names_upper)
            surfaces = _existing_pressure_surfaces(cfg, ds)
            for surf in surfaces:
                pairs.append({
                    "group": cfg["name"],
                    "kind": "single",
                    "num": 1,
                    "pressure_surface": surf,
                    "area_set": real_aset,
                    "p_ref": float(ds[surf]),
                    "gamma": cfg.get("gamma", 1.0),
                    "mode": "single",
                })
        return pairs


    def replace_pressure_lines(inp_text, pressure_by_surface):
        out = inp_text
        for surface, pressure in pressure_by_surface.items():
            pat = r"(?im)^(\s*" + re.escape(surface) + r"\s*,\s*P\s*,\s*)([-+0-9.eEdD]+)(\s*)$"
            def repl(m):
                return m.group(1) + "{:.12e}".format(pressure) + m.group(3)
            out, n = re.subn(pat, repl, out)
            if n != 1:
                raise RuntimeError("Could not uniquely replace pressure for {0}. Matches={1}".format(surface, n))
        return out


    def remove_old_job_files(work_dir, job_name):
        if not REMOVE_OLD_LOCK_FILES:
            return
        p = os.path.join(work_dir, job_name + ".lck")
        if os.path.exists(p):
            try:
                os.remove(p)
                print("Removed old lock file:", p)
            except Exception as e:
                print("Warning: could not remove lock file", p, str(e))


    def job_completed_successfully(work_dir, job):
        # An ODB can exist for an incomplete analysis.  Only the explicit Abaqus
        # success marker is accepted as success.  This prevents a partial ODB from
        # being mistaken for a completed feedback iteration.
        sta = os.path.join(work_dir, job + ".sta")
        sta_txt = tail_file(sta, 200).upper()
        return ("THE ANALYSIS HAS COMPLETED SUCCESSFULLY" in sta_txt and
                "THE ANALYSIS HAS NOT BEEN COMPLETED" not in sta_txt and
                COMMON.diagnostic_pair_completed(work_dir, job))


    def print_failure_diagnostics(work_dir, job):
        print("")
        print("Abaqus job did not complete successfully. Diagnostics:")
        for ext in [".dat", ".msg", ".sta", ".log"]:
            p = os.path.join(work_dir, job + ext)
            print("")
            print("--- tail of {0} ---".format(job + ext))
            txt = tail_file(p, 100)
            if txt:
                print(txt)
            else:
                print("<file not found or empty>")


    def print_sta_progress(work_dir, job):
        if not SHOW_STA_TAIL_AFTER_JOB:
            return
        txt = tail_file(os.path.join(work_dir, job + ".sta"), 30)
        if txt:
            print("")
            print("--- Recent Abaqus .sta progress for {0} ---".format(job))
            print(txt)
            print("--- End .sta progress ---")


    def write_set_list(path, set_names):
        with open(path, "w") as f:
            for s in set_names:
                f.write(s + "\n")


    def read_area_csv(path):
        # v25b extractor writes open boundary length. For feedback we use open boundary length.
        # Keep historical key names first_area/last_area/area_ratio so the rest of the
        # runner can be reused without changing every variable name.
        data = {}
        with open(path, "r") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if "first_boundary_length" in row:
                    first_metric = float(row["first_boundary_length"])
                    last_metric = float(row["last_boundary_length"])
                    ratio_metric = float(row["boundary_length_ratio"])
                else:
                    first_metric = float(row["first_area"])
                    last_metric = float(row["last_area"])
                    ratio_metric = float(row["area_ratio"])
                data[row["set_name"]] = {
                    "first_area": first_metric,
                    "last_area": last_metric,
                    "area_ratio": ratio_metric,
                    "ordering": row.get("ordering", ""),
                }
        return data


    def feedback_volume_proxy(pair, L0, L, feedback_value):
        # Since P=Pref*lambda*factor, lambda=(P/Pref)/factor for every control key.
        return pressure_feedback_inverse_proxy(pair.get('family', pair.get('group', '')), L0, L)


    def compute_feedback_raw(pairs, a0_ref, areas):
        feedback = {}
        # V78: each AZ surface uses only its same-numbered local surface-region length.
        for p in [x for x in pairs if x.get("family", x.get("group")) == "AZ"]:
            aset = p["area_set"]
            feedback[p["pressure_surface"]] = configured_feedback_factor(
                p.get("family", "AZ"), a0_ref[aset], areas[aset])
        # Non-AZ groups use the JSON group policy; this package uses (L0/L)^3.
        for cfg in SINGLE_FEEDBACK_GROUPS:
            group_pairs = [p for p in pairs if p["group"] == cfg["name"]]
            if not group_pairs:
                continue
            aset = group_pairs[0]["area_set"]
            fac = configured_feedback_factor(cfg["name"], a0_ref[aset], areas[aset])
            for p in group_pairs:
                feedback[p["pressure_surface"]] = fac
        return feedback


    def blend_feedback(raw_feedback, lambda_ramp):
        """No blending version. Each local AZ controller and non-AZ group uses raw feedback from the beginning.

        feedback_eff = feedback_raw (AZ uses approved pre_eqchange law; PEDI/TOP use (L0/L)^3)
        P = P_ref * lambda_ramp * feedback_raw
        """
        out = {}
        for surf, fac in raw_feedback.items():
            out[surf] = fac
        beta_eff = 1.0
        return out, beta_eff



    def make_unique_work_dir(base_dir):
        """Return base_dir if it does not exist; otherwise base_dir_1, base_dir_2, ..."""
        if not os.path.exists(base_dir):
            return base_dir
        idx = 1
        while True:
            candidate = "{0}_{1}".format(base_dir, idx)
            if not os.path.exists(candidate):
                return candidate
            idx += 1


    def main():
        global ABAQUS_CMD, ABAQUS_CPUS, ABAQUS_GPUS, ABAQUS_MP_MODE
        global ABAQUS_TERMINAL_MARKER_GRACE_SECONDS, ABAQUS_ARTIFACT_GRACE_SECONDS
        global ABAQUS_INTER_JOB_COOLDOWN_SECONDS

        # A31 used to ignore the package resource settings and always launch with
        # the module defaults. Reload the phase-local JSON so the exact config
        # copied by the master controls this first analysis as well.
        runtime_config = load_policy_config(os.path.abspath(CONFIG_JSON), force=True)
        ABAQUS_CMD = str(runtime_config.get("abaqus_command", ABAQUS_CMD))
        ABAQUS_CPUS = max(1, int(runtime_config.get("abaqus_cpus", ABAQUS_CPUS)))
        ABAQUS_GPUS = max(0, int(runtime_config.get("abaqus_gpus", ABAQUS_GPUS)))
        ABAQUS_MP_MODE = str(runtime_config.get("abaqus_mp_mode", ABAQUS_MP_MODE)).strip().lower()
        if ABAQUS_MP_MODE not in ("mpi", "threads"):
            raise RuntimeError("abaqus_mp_mode must be 'mpi' or 'threads'")
        ABAQUS_TERMINAL_MARKER_GRACE_SECONDS = max(
            10.0,
            float(runtime_config.get("abaqus_terminal_marker_grace_seconds", ABAQUS_TERMINAL_MARKER_GRACE_SECONDS)))
        ABAQUS_ARTIFACT_GRACE_SECONDS = max(
            5.0,
            float(runtime_config.get("abaqus_artifact_grace_seconds", ABAQUS_ARTIFACT_GRACE_SECONDS)))
        ABAQUS_INTER_JOB_COOLDOWN_SECONDS = max(
            0.0,
            float(runtime_config.get("abaqus_inter_job_cooldown_seconds", ABAQUS_INTER_JOB_COOLDOWN_SECONDS)))

        msg("Starting coupled preplastic analysis from Job-3_local: local AZ feedback, PEEQ onset enabled")
        print("Current folder:", os.getcwd())
        print("Base input:", BASE_INP)
        print("Abaqus command:", ABAQUS_CMD)
        print("Abaqus CPUs:", ABAQUS_CPUS)
        print("Abaqus GPUs:", ABAQUS_GPUS)
        print("Abaqus multiprocessing mode:", ABAQUS_MP_MODE)
        print("Pressure feedback is loaded from V58_CONFIG.json pressure_feedback_by_group")
        print("Feedback blending: OFF; each region uses raw boundary-length feedback")
        print("Lambda ramp: INDEPENDENT AZ_01..AZ_15 lambdas plus PEDI_01, PEDI_02, TOP")

        base_inp_path = os.path.abspath(BASE_INP)
        extractor_src = os.path.abspath(EXTRACTOR)
        if not os.path.exists(base_inp_path):
            raise RuntimeError("Cannot find " + base_inp_path)
        if not os.path.exists(extractor_src):
            raise RuntimeError("Cannot find " + extractor_src)

        global WORK_DIR
        work_base = WORK_DIR_BASE if WORK_DIR is None else WORK_DIR
        if work_base is None:
            work_base = "v31b_openL_noblend_PEDI2_groupLambda"
        if CLEAN_WORK_DIR and os.path.isdir(work_base):
            shutil.rmtree(work_base)
        WORK_DIR = make_unique_work_dir(work_base)
        if not os.path.isdir(WORK_DIR):
            os.makedirs(WORK_DIR)
        print("Work folder for this run:", os.path.abspath(WORK_DIR))
        write_status("RUNNING", base_input=os.path.abspath(BASE_INP), max_iter=MAX_ITER)
        shutil.copy2(extractor_src, os.path.join(WORK_DIR, EXTRACTOR))
        for helper_name in ['V58_COMMON.py', CONFIG_JSON]:
            helper_src = os.path.abspath(helper_name)
            if not os.path.exists(helper_src):
                raise RuntimeError('Cannot find V58 helper ' + helper_src)
            shutil.copy2(helper_src, os.path.join(WORK_DIR, helper_name))

        base_text = read_text(base_inp_path)

        az_pairs, missing_p, missing_a = detect_az_pairs(base_text)
        single_pairs = build_single_group_pairs(base_text)
        all_pairs = az_pairs + single_pairs

        print("")
        print("Detected groups:")
        print("  AZ local one-to-one surface feedback: {0} surfaces, mode={1}".format(len(az_pairs), AZ_MODE))
        if az_pairs:
            nums = [p["num"] for p in az_pairs]
            print("    AZ indices: {0}".format(nums))
            for p in az_pairs:
                print("    {0:<22s} -> {1} ({2})".format(p["pressure_surface"], p["area_set"], p.get("surface_side", "")))
            write_local_az_mapping_audit(WORK_DIR, az_pairs)
        if missing_p:
            print("    WARNING: AZ area sets without matching pressure indices:", missing_p[:20])
        if missing_a:
            print("    WARNING: AZ pressure surfaces without matching area set indices:", missing_a[:20])
        for cfg in SINGLE_FEEDBACK_GROUPS:
            gp = [p for p in single_pairs if p["group"] == cfg["name"]]
            used_area = gp[0]["area_set"] if gp else "<none>"
            print("  {0} single feedback with group lambda: area_set={1}, pressure_surfaces={2}".format(
                cfg["name"], used_area, [p["pressure_surface"] for p in gp]
            ))

        if not az_pairs:
            raise RuntimeError("No AZ pressure surfaces detected. Check AZ_PRESSURE_REGEX and *Dsload names.")

        # Optional ramp-only surfaces are kept as one additional group called RAMP_ONLY if used.
        all_ds = list_all_dsload_pressures(base_text)
        ds_by_surface = dict((s, val) for s, val in all_ds)
        ramp_pref = {}
        for s in RAMP_ONLY_SURFACES:
            if s not in ds_by_surface:
                raise RuntimeError("RAMP_ONLY_SURFACE not found in *Dsload: " + s)
            ramp_pref[s] = float(ds_by_surface[s])

        controlled_surfaces = set([p["pressure_surface"] for p in all_pairs] + list(RAMP_ONLY_SURFACES))
        unscaled = [(s, p) for s, p in all_ds if s not in controlled_surfaces]
        if unscaled:
            print("")
            print("WARNING: These *Dsload pressure surfaces are not controlled by this script:")
            for s, p in unscaled:
                print("  {0}, P, {1}".format(s, p))
            print("If any of these should be scaled, add them to the appropriate group.")
            print("")

        # Unique length set list: 15 local AZ surface regions + PEDI_01 + PEDI_02 + TOP.
        all_area_sets = []
        seen_aset = {}
        for p in all_pairs:
            k = p["area_set"].upper()
            if k not in seen_aset:
                seen_aset[k] = True
                all_area_sets.append(p["area_set"])

        immutable_l0_path = resolve_immutable_l0_source(base_inp_path)
        a0_ref = measure_boundary_lengths(immutable_l0_path)
        # Preserve the exact analyzed-input set spelling as aliases while keeping
        # AZ_L_sur_TOTAL in the same immutable map for downstream bookkeeping.
        for set_name in all_area_sets:
            a0_ref[set_name] = immutable_l0_value(a0_ref, set_name)
        immutable_l0_hash = immutable_l0_sha256(a0_ref)
        msg("IMMUTABLE L0 loaded from PREPARED_SOURCE_Job-3.inp")
        print_immutable_l0_values(a0_ref)
        write_local_az_mapping_audit(WORK_DIR, az_pairs, a0_ref)

        write_set_list(os.path.join(WORK_DIR, "measure_sets.txt"), all_area_sets)

        # Group order and group lambdas.
        group_order = []
        for p in all_pairs:
            if p["group"] not in group_order:
                group_order.append(p["group"])
        if ramp_pref:
            group_order.append("RAMP_ONLY")
        group_lambdas = dict((g, START_RAMP) for g in group_order)
        v82_config = load_policy_config()
        controller_state = initial_state(v82_config)
        if _sync_enabled(v82_config):
            for group in v82_config['synchronized_az_loading']['groups']:
                group_lambdas[group] = min(START_RAMP, float(
                    v82_config['synchronized_az_loading']['lambda_increment']))
            _sync_record_trial(controller_state,
                               dict((g, 0.0) for g in group_lambdas),
                               group_lambdas, v82_config)

        log_path = os.path.join(WORK_DIR, "iteration_log.csv")
        cell_log_path = os.path.join(WORK_DIR, "cell_log.csv")
        set_log_path = os.path.join(WORK_DIR, "boundary_length_set_log.csv")
        group_log_path = os.path.join(WORK_DIR, "group_lambda_log.csv")

        lambda_cols = []
        for g in group_order:
            safe = re.sub(r"[^A-Za-z0-9_]+", "_", g)
            lambda_cols.append("lambda_" + safe)
            lambda_cols.append("next_lambda_" + safe)
            lambda_cols.append("stable_" + safe)
            lambda_cols.append("maxPA_" + safe)
            lambda_cols.append("relDS_" + safe)

        with open(log_path, "w") as f:
            f.write("iter,job,num_AZ,num_single,max_PA_residual,max_rel_dS,min_S_over_S0,max_S_over_S0,min_P,max_P,all_final_stable," + ",".join(lambda_cols) + "\n")
        with open(cell_log_path, "w") as f:
            f.write("iter,group,index,length_set,pressure_surface,lambda_group,P_ref,P_input,P_over_Pref,L0,L,L_over_L0,L_prev,L_over_Lprev,dL_prev_percent,volume_ratio_proxy,raw_PV_factor,PV_progress_final,PV_remaining_final,PV_progress_stage,P_target,PA_residual,P_next,rel_dS,ordering\n")
        with open(set_log_path, "w") as f:
            f.write("iter,set_name,L0,L,L_over_L0,L_prev,L_over_Lprev,dL_prev_percent,ordering\n")
        with open(group_log_path, "w") as f:
            f.write("iter,group,lambda,next_lambda,stable,max_PA_residual,rel_dS,length_set,L0,L,L_over_L0\n")

        prev_areas = None
        feedback = dict((p["pressure_surface"], 1.0) for p in all_pairs)
        current_pressures = {}
        for p in all_pairs:
            current_pressures[p["pressure_surface"]] = p["p_ref"] * group_lambdas[p["group"]] * feedback[p["pressure_surface"]]
        for s, pref in ramp_pref.items():
            current_pressures[s] = pref * group_lambdas["RAMP_ONLY"]

        last_job = None
        for it in range(1, MAX_ITER + 1):
            job = "J3AZP_iter_{:03d}".format(it)
            inp_name = job + ".inp"
            odb_name = job + ".odb"
            area_csv = "measures_iter_{:03d}.csv".format(it)

            print("")
            print("============================================================")
            print("Iteration {0}/{1}".format(it, MAX_ITER))
            print("group lambdas:")
            for g in group_order:
                print("  {0:<8s}: lambda={1:.6e}".format(g, group_lambdas[g]))
            pvals = [current_pressures[p["pressure_surface"]] for p in all_pairs]
            print("feedback pressure range = {0:.6e} ~ {1:.6e} MPa".format(min(pvals), max(pvals)))
            print_group_pressure_table("current pressure by group:", all_pairs, current_pressures)
            print("============================================================")

            controller_state['resume_trial_on_next_stage'] = True
            state = {
                'format': 'V82_INITIAL_COUPLED_STATE_1',
                'sync_reference_input_sha256': hashlib.sha256(base_text if isinstance(base_text, bytes) else base_text.encode('utf-8')).hexdigest(),
                'job': job,
                'iteration': it,
                'p_ref_by_surface': dict((p['pressure_surface'], abs(float(p['p_ref']))) for p in all_pairs),
                'base_pressure_by_surface': dict((p['pressure_surface'], 0.0) for p in all_pairs),
                'physical_total_by_surface': dict(current_pressures),
                'applied_pressure_by_surface': dict(current_pressures),
                'group_lambda': dict(group_lambdas),
                'target_lambda': RAMP_MAX,
                'original_L0_by_set': dict(a0_ref),
                'immutable_L0_by_set': dict(a0_ref),
                'immutable_l0_source': IMMUTABLE_L0_SOURCE_NAME,
                'immutable_l0_source_path': immutable_l0_path,
                'immutable_l0_sha256': immutable_l0_hash,
                'surface_group': dict((p['pressure_surface'], p['group']) for p in all_pairs),
                'surface_length_set': dict((p['pressure_surface'], p['area_set']) for p in all_pairs),
                'v82_controller_state': controller_state,
                'nonnegative_applied_pressure_only': True,
            }
            if runtime_config.get('diagnostic_element_history_enabled', False):
                controller_state['diagnostic_element_history'] = COMMON.element_history_seed(base_text, state)
            for state_name in ['V60_STATE_{0}.json'.format(job), 'V60_CURRENT_STATE.json', 'V48_CURRENT_STATE.json']:
                write_json(os.path.join(WORK_DIR, state_name), state)

            iter_text = replace_pressure_lines(base_text, current_pressures)
            iter_text = COMMON.apply_line_search_controls(iter_text, runtime_config)
            iter_text = COMMON.gui_compatible_input(iter_text)
            write_text(os.path.join(WORK_DIR, inp_name), iter_text)
            remove_old_job_files(WORK_DIR, job)

            msg("Iteration {0}: launching Abaqus job {1}".format(it, job))
            cmd_job = "{0} job={1} input={2} interactive cpus={3} gpus={4} mp_mode={5}".format(
                ABAQUS_CMD, job, inp_name, ABAQUS_CPUS, ABAQUS_GPUS, ABAQUS_MP_MODE
            )
            job_rc = run_abaqus_job(cmd_job, cwd=WORK_DIR, job=job)
            print_sta_progress(WORK_DIR, job)
            if not job_completed_successfully(WORK_DIR, job):
                print_failure_diagnostics(WORK_DIR, job)
                write_status(
                    "REMESHABLE_ANALYSIS_FAILURE",
                    failed_job=job,
                    failed_input=os.path.abspath(os.path.join(WORK_DIR, inp_name)),
                    failed_odb=os.path.abspath(os.path.join(WORK_DIR, odb_name)),
                    failed_sta=os.path.abspath(os.path.join(WORK_DIR, job + ".sta")),
                    iteration=it,
                    abaqus_return_code=job_rc,
                    message="Abaqus analysis did not write the explicit success marker; use the last converged ODB frame for handoff/remesh."
                )
                return EXIT_REMESHABLE_FAILURE

            msg("Iteration {0}: extracting batch field-output lengths for {1} sets".format(it, len(all_area_sets)))
            cmd_ext = "{0} python {1} extract31 {2} {3} {4}".format(ABAQUS_CMD, EXTRACTOR, odb_name, "measure_sets.txt", area_csv)
            if QUIET_AREA_EXTRACTION:
                ext_log = "measure_extractor_iter_{:03d}.log".format(it)
                cmd_ext_run = cmd_ext + " > " + ext_log + " 2>&1"
                ret = run_command(cmd_ext_run, cwd=WORK_DIR)
                if ret != 0:
                    print("Length extraction failed. See:", os.path.abspath(os.path.join(WORK_DIR, ext_log)))
            else:
                ret = run_command(cmd_ext, cwd=WORK_DIR)
            if ret != 0:
                write_status("POSTPROCESS_FAILURE", failed_job=job, iteration=it,
                             message="Batch length extraction failed after a completed Abaqus job.")
                return EXIT_POSTPROCESS_FAILURE
            area_data = read_area_csv(os.path.join(WORK_DIR, area_csv))
            areas = dict((s, area_data[s]["last_area"]) for s in all_area_sets)
            if it == 1:
                write_local_az_mapping_audit(WORK_DIR, az_pairs, a0_ref, areas)

            # Refresh state with PREPARED_SOURCE immutable L0, then inspect local PEEQ and
            # equivalent-lambda overshoot in the completed ODB.
            state['original_L0_by_set'] = dict(a0_ref)
            state['v82_controller_state'] = controller_state
            state['group_lambda'] = dict(group_lambdas)
            for state_name in ['V60_STATE_{0}.json'.format(job), 'V60_CURRENT_STATE.json', 'V48_CURRENT_STATE.json']:
                write_json(os.path.join(WORK_DIR, state_name), state)
            probe_name = 'V82_PROBE_{0}.json'.format(job)
            probe_path = os.path.join(WORK_DIR, probe_name)
            frame_selection_path = os.path.join(WORK_DIR, 'V82_FRAME_SELECTION.json')
            cmd_probe = '{0} python {1} {2} {3} {4} {5} {6}'.format(
                ABAQUS_CMD, V82_PROBE + ' probe', job, inp_name,
                'V60_STATE_{0}.json'.format(job), probe_name, CONFIG_JSON)
            if run_abaqus_artifact_command(
                    cmd_probe, cwd=WORK_DIR,
                    artifact_paths=[probe_path, frame_selection_path]) != 0:
                write_status('POSTPROCESS_FAILURE', failed_job=job, iteration=it,
                             message='V82 local PEEQ/overshoot probe failed after completed job.')
                return EXIT_POSTPROCESS_FAILURE
            with open(os.path.join(WORK_DIR, probe_name), 'r') as fprobe:
                v82_probe = json.load(fprobe)
            any_local_plastic = any(bool(row.get('plastic_started_after'))
                                    for row in v82_probe.get('final_plastic_by_region', {}).values())
            if not any_local_plastic and not COMMON.strict_equivalent_lambda_acceptance(v82_config):
                v82_probe['overshoot_detected'] = False

            print_length_progress_table("boundary length progress from previous iteration:", all_area_sets, areas, a0_ref, prev_areas)
            with open(set_log_path, "a") as fset:
                for aset in all_area_sets:
                    L = areas[aset]
                    L0 = a0_ref[aset]
                    L_over_L0 = L / max(abs(L0), 1.0e-30)
                    if prev_areas is None:
                        Lprev = 0.0
                        L_over_Lprev = 1.0e99
                        dL_prev_percent = 1.0e99
                    else:
                        Lprev = prev_areas[aset]
                        L_over_Lprev = L / max(abs(Lprev), 1.0e-30)
                        dL_prev_percent = (L_over_Lprev - 1.0) * 100.0
                    fset.write("{0},{1},{2:.16e},{3:.16e},{4:.16e},{5:.16e},{6:.16e},{7:.16e},{8}\n".format(
                        it, aset, L0, L, L_over_L0, Lprev, L_over_Lprev, dL_prev_percent, area_data[aset].get("ordering", "")
                    ))

            raw_feedback = compute_feedback_raw(all_pairs, a0_ref, areas)
            # No blend: feedback is raw.
            feedback = dict(raw_feedback)
            feedback_beta = 1.0

            pa_residuals = []
            rel_das = []
            length_ratios = []
            pv_progress_values = []
            p_targets = {}
            group_max_pa = dict((g, 0.0) for g in group_order)
            group_rel_ds = dict((g, 0.0) for g in group_order)
            group_stable = {}

            # Compute pressure residuals and length changes.
            for p in all_pairs:
                aset = p["area_set"]
                surf = p["pressure_surface"]
                lam_g = group_lambdas[p["group"]]
                p_tar = p["p_ref"] * lam_g * feedback[surf]
                p_targets[surf] = p_tar
                r_pa = abs(p_tar - current_pressures[surf]) / max(abs(p["p_ref"]), 1.0e-30)
                pa_residuals.append(r_pa)
                if r_pa > group_max_pa[p["group"]]:
                    group_max_pa[p["group"]] = r_pa
                ar_tmp = areas[aset] / max(a0_ref[aset], 1.0e-30)
                length_ratios.append(ar_tmp)
                vol_ratio_tmp = feedback_volume_proxy(
                    p, a0_ref[aset], areas[aset], feedback[surf])
                pv_progress_values.append((current_pressures[surf] / max(abs(p["p_ref"]), 1.0e-30)) * vol_ratio_tmp)
                if prev_areas is None:
                    rd = 1.0e99
                else:
                    rd = abs(areas[aset] - prev_areas[aset]) / max(abs(prev_areas[aset]), 1.0e-30)
                rel_das.append(rd)
                if p["group"] in group_rel_ds:
                    # V79 has one local length set per AZ control key.
                    if rd > group_rel_ds[p["group"]]:
                        group_rel_ds[p["group"]] = rd

            if ramp_pref:
                group_max_pa["RAMP_ONLY"] = 0.0
                group_rel_ds["RAMP_ONLY"] = 0.0

            max_pa = max(pa_residuals)
            max_relda = max(rel_das) if prev_areas is not None else 1.0e99

            # Group-by-group lambda update.
            next_group_lambdas = dict(group_lambdas)
            for g in group_order:
                if g == "RAMP_ONLY":
                    stable_g = True
                else:
                    # During the first iteration, only the pressure residual is meaningful.
                    rel_ok = True if prev_areas is None else (group_rel_ds[g] < TOL_AREA)
                    stable_g = (group_max_pa[g] < TOL_PRESSURE and rel_ok)
                group_stable[g] = stable_g
                if stable_g and group_lambdas[g] < RAMP_MAX - 1.0e-12:
                    next_group_lambdas[g] = min(RAMP_MAX, group_lambdas[g] + RAMP_STEP)

            next_group_lambdas = COMMON.sync_lambdas(
                group_lambdas, next_group_lambdas, v82_config, group_stable,
                completed_groups=COMMON.individual_completed_groups(controller_state, v82_config))
            sync_coefficients = dict((p['pressure_surface'],
                                      float(p['p_ref']) * feedback[p['pressure_surface']])
                                     for p in all_pairs)
            next_group_lambdas, sync_budget = _sync_pressure_command_budget(
                all_pairs, group_lambdas, next_group_lambdas,
                sync_coefficients, {}, v82_config)
            controller_after, accepted_lambdas, controlled_remesh, transition_reason = after_success(
                controller_state, group_lambdas, v82_probe, v82_config,
                stable_by_group=group_stable)
            sync_accepted_state = _sync_save_accepted(
                WORK_DIR, state, accepted_lambdas, controller_after, v82_probe, v82_config, areas)
            if controlled_remesh:
                state['group_lambda'] = dict(accepted_lambdas)
                state['v82_controller_state'] = controller_after
                state['v82_probe'] = v82_probe
                state['v82_transition_reason'] = transition_reason
                for state_name in ['V60_STATE_{0}.json'.format(job), 'V60_CURRENT_STATE.json', 'V48_CURRENT_STATE.json']:
                    write_json(os.path.join(WORK_DIR, state_name), state)
                write_status(
                    'CONTROLLED_REMESH_TRANSITION',
                    transition_job=job,
                    failed_job=job,
                    failed_input=os.path.abspath(os.path.join(WORK_DIR, inp_name)),
                    failed_odb=os.path.abspath(os.path.join(WORK_DIR, odb_name)),
                    iteration=it,
                    v82_phase_after=controller_after.get('phase'),
                    v82_transition_reason=transition_reason,
                    v82_selected_frame=v82_probe.get('selected_safe_frame_index'),
                    v82_overshoot_detected=v82_probe.get('overshoot_detected'),
                    message='V82 accepted a solved coupled job and requests controlled remesh before support/serial progression.')
                print('V82 controlled remesh transition: ' + str(transition_reason))
                print('Next phase: ' + str(controller_after.get('phase')))
                return EXIT_REMESHABLE_FAILURE
            controller_state = controller_after

            # Next pressures use each group's next lambda and current feedback.
            next_pressures = {}
            for p in all_pairs:
                surf = p["pressure_surface"]
                next_pressures[surf] = p["p_ref"] * next_group_lambdas[p["group"]] * feedback[surf]
            for s, pref in ramp_pref.items():
                next_pressures[s] = pref * next_group_lambdas["RAMP_ONLY"]
            if _sync_enabled(v82_config):
                # A31 also rebuilds each job from the same base input.
                for pair in all_pairs:
                    if pair['group'] in v82_config['synchronized_az_loading']['groups']:
                        surf = pair['pressure_surface']
                        next_pressures[surf] = max(current_pressures[surf], next_pressures[surf])
                _sync_audit(WORK_DIR, job, all_pairs, current_pressures,
                            next_pressures, group_lambdas, next_group_lambdas,
                            {}, v82_config, sync_budget)
                _sync_record_trial(controller_state, group_lambdas,
                                   next_group_lambdas, v82_config)

            pnext_vals = [next_pressures[p["pressure_surface"]] for p in all_pairs]
            all_final_stable = True
            if _sync_enabled(v82_config):
                all_final_stable = bool(controller_state.get('sync_collective_complete', False))
            for g in group_order:
                if next_group_lambdas[g] < RAMP_MAX - 1.0e-12 or not group_stable[g]:
                    all_final_stable = False

            print("L/L0 range       = {0:.6e} ~ {1:.6e}".format(min(length_ratios), max(length_ratios)))
            print("PV progress final= {0:.6e} ~ {1:.6e}".format(min(pv_progress_values), max(pv_progress_values)))
            print("remaining to final= {0:.2f}% ~ {1:.2f}%".format((1.0-max(pv_progress_values))*100.0, (1.0-min(pv_progress_values))*100.0))
            print("max PA residual  = {0:.6e}".format(max_pa))
            if prev_areas is None:
                print("max rel_dS       = N/A")
            else:
                print("max rel_dS       = {0:.6e}".format(max_relda))
            print("group lambda status:")
            for g in group_order:
                print("  {0:<8s}: lambda={1:.3f} -> {2:.3f}, stable={3}, maxPA={4:.3e}, rel_dS={5}".format(
                    g, group_lambdas[g], next_group_lambdas[g], group_stable[g], group_max_pa.get(g, 0.0),
                    "N/A" if prev_areas is None else "{0:.3e}".format(group_rel_ds.get(g, 0.0))
                ))
            print("next P range     = {0:.6e} ~ {1:.6e} MPa".format(min(pnext_vals), max(pnext_vals)))
            print_group_pressure_table("next pressure by group:", all_pairs, next_pressures)
            print("feedback beta    = {0:.6e} (no blend)".format(feedback_beta))
            print("all final stable?= {0}".format(all_final_stable))

            # Logs.
            log_parts = [str(it), job, "{0:.16e}".format(max_pa), "{0:.16e}".format(max_relda),
                         "{0:.16e}".format(min(length_ratios)), "{0:.16e}".format(max(length_ratios)),
                         "{0:.16e}".format(min([current_pressures[p["pressure_surface"]] for p in all_pairs])),
                         "{0:.16e}".format(max([current_pressures[p["pressure_surface"]] for p in all_pairs])),
                         str(all_final_stable)]
            for g in group_order:
                log_parts.extend([
                    "{0:.16e}".format(group_lambdas[g]),
                    "{0:.16e}".format(next_group_lambdas[g]),
                    str(group_stable[g]),
                    "{0:.16e}".format(group_max_pa.get(g, 0.0)),
                    "{0:.16e}".format(group_rel_ds.get(g, 0.0)),
                ])
            with open(log_path, "a") as f:
                f.write(",".join(log_parts) + "\n")

            with open(group_log_path, "a") as fg:
                for g in group_order:
                    if g == "RAMP_ONLY":
                        aset = "<none>"
                        L0 = 0.0
                        L = 0.0
                        Lratio = 0.0
                    else:
                        gps = [p for p in all_pairs if p["group"] == g]
                        aset = gps[0]["area_set"]
                        L0 = a0_ref[aset]
                        L = areas[aset]
                        Lratio = L / max(abs(L0), 1.0e-30)
                    fg.write("{0},{1},{2:.16e},{3:.16e},{4},{5:.16e},{6:.16e},{7},{8:.16e},{9:.16e},{10:.16e}\n".format(
                        it, g, group_lambdas[g], next_group_lambdas[g], group_stable[g],
                        group_max_pa.get(g, 0.0), group_rel_ds.get(g, 0.0), aset, L0, L, Lratio
                    ))

            with open(cell_log_path, "a") as f:
                for p in all_pairs:
                    aset = p["area_set"]
                    surf = p["pressure_surface"]
                    ar = areas[aset] / max(a0_ref[aset], 1.0e-30)
                    vol_ratio_proxy = feedback_volume_proxy(
                        p, a0_ref[aset], areas[aset], raw_feedback[surf])
                    p_over_pref = current_pressures[surf] / max(abs(p["p_ref"]), 1.0e-30)
                    pv_progress_final = p_over_pref * vol_ratio_proxy
                    pv_remaining_final = 1.0 - pv_progress_final
                    # Stage progress uses the group-specific lambda.
                    pv_progress_stage = pv_progress_final / max(group_lambdas[p["group"]], 1.0e-30)
                    if prev_areas is None:
                        Lprev = 0.0
                        L_over_Lprev = 1.0e99
                        dL_prev_percent = 1.0e99
                        rd = 1.0e99
                    else:
                        Lprev = prev_areas[aset]
                        L_over_Lprev = areas[aset] / max(abs(Lprev), 1.0e-30)
                        dL_prev_percent = (L_over_Lprev - 1.0) * 100.0
                        rd = abs(areas[aset] - prev_areas[aset]) / max(abs(prev_areas[aset]), 1.0e-30)
                    f.write("{0},{1},{2},{3},{4},{5:.16e},{6:.16e},{7:.16e},{8:.16e},{9:.16e},{10:.16e},{11:.16e},{12:.16e},{13:.16e},{14:.16e},{15:.16e},{16:.16e},{17:.16e},{18:.16e},{19:.16e},{20:.16e},{21:.16e},{22:.16e},{23:.16e},{24}\n".format(
                        it, p["group"], p["num"], aset, surf, group_lambdas[p["group"]],
                        p["p_ref"], current_pressures[surf], p_over_pref,
                        a0_ref[aset], areas[aset], ar, Lprev, L_over_Lprev, dL_prev_percent,
                        vol_ratio_proxy, raw_feedback[surf], pv_progress_final, pv_remaining_final,
                        pv_progress_stage, p_targets[surf],
                        abs(p_targets[surf] - current_pressures[surf]) / max(abs(p["p_ref"]), 1.0e-30),
                        next_pressures[surf], rd, area_data[aset].get("ordering", "")
                    ))

            last_job = job
            if all_final_stable:
                _sync_publish_final_state(WORK_DIR, sync_accepted_state, v82_config)
                msg("All group lambdas reached final ramp and all groups are stable. Converged.")
                break

            if ABAQUS_INTER_JOB_COOLDOWN_SECONDS > 0.0:
                msg('Abaqus inter-job cooldown: {0:.1f}s'.format(ABAQUS_INTER_JOB_COOLDOWN_SECONDS))
                sleep_uninterrupted(ABAQUS_INTER_JOB_COOLDOWN_SECONDS)
            prev_areas = areas
            group_lambdas = next_group_lambdas
            current_pressures = next_pressures

        print("")
        print("Finished.")
        print("Work folder:", os.path.abspath(WORK_DIR))
        print("Iteration log:", os.path.abspath(log_path))
        print("Cell log:", os.path.abspath(cell_log_path))
        print("Group lambda log:", os.path.abspath(group_log_path))
        print("Boundary-length set log:", os.path.abspath(set_log_path))
        print("Measure extractor logs are saved in the work folder when QUIET_AREA_EXTRACTION=True.")
        if last_job:
            print("Final ODB:", os.path.abspath(os.path.join(WORK_DIR, last_job + ".odb")))
        if all_final_stable:
            write_status("CONVERGED", final_job=last_job,
                         final_odb=os.path.abspath(os.path.join(WORK_DIR, last_job + ".odb")))
            return 0
        write_status("MAX_ITER_EXHAUSTED", last_job=last_job, max_iter=MAX_ITER,
                     message="MAX_ITER reached without a remeshable Abaqus failure and without all_final_stable=True.")
        return EXIT_MAX_ITER


    if __name__ == "__main__":
        try:
            sys.exit(main() or 0)
        except Exception:
            text = traceback.format_exc()
            print(text)
            try:
                write_status("FATAL_DRIVER_ERROR", traceback=text)
            except Exception:
                pass
            sys.exit(EXIT_FATAL)

elif _v58_command == 'stage':
    sys.argv = ['stage.py'] + _v58_args
    import V58_COMMON as COMMON
    """
    V88 coupled/balanced-postplastic local-AZ strict-stage-chain runner.

    Remeshing resets the stress/reference geometry but DOES NOT reset growth
    progress or the accepted physical pressure represented by the remeshed shape.
    The handoff pressure Pbase is fixed within each remesh stage and Abaqus receives
    only a nonnegative incremental pressure:

      Pphysical = Pbase + Papplied
      Papplied  = max(0, Ptarget_total - Pbase)

    Before first plastic, AZ/PEDI/TOP progress together with the existing
    feedback. At the first local plastic trigger in AZ_02..AZ_15, V88 enters a
    balanced postplastic phase: AZ_01..15, PEDI_01, PEDI_02 and TOP stay within a
    0.1 accepted-lambda window. Unfinished AZ_02..AZ_15 remain simultaneous with
    independent lambda, pressure and retry increments. Inactive regions receive
    zero additional Abaqus pressure, while their accepted Pbase history remains in
    metadata and the remeshed geometry. Seed/Pbase equivalent lambda remains
      diagnostic, while V87 may promote a converged final-frame equivalent lambda
      through the configured 1.1 ceiling into accepted per-AZ progress, clamped to
      target 1.0. Every *Dsload value is nonnegative; values above 1.1 select the
      last safe frame for rollback.
    """

    V60_UNIQUE_RUNNER_MARKER = "V82_PHASED_SERIAL_LOCAL_AZ_RUNNER"

    import os
    import re
    import sys
    import csv
    import json
    import math
    import hashlib
    import shutil
    import datetime
    import subprocess
    import time
    import traceback

    measure_open_boundary_lengths = COMMON.INP_LENGTH.measure_open_boundary_lengths
    read_expanded_inp_text = COMMON.INP_LENGTH.read_expanded_inp_text
    assembly_elset_case_map = COMMON.INP_LENGTH.assembly_elset_case_map
    GROUPS = COMMON.EMBEDDED_BASE.GROUPS
    embedded_base_progress_state = COMMON.EMBEDDED_BASE.embedded_base_progress_state
    equivalent_lambdas_from_history_pressure = COMMON.EMBEDDED_BASE.equivalent_lambdas_from_history_pressure
    absolute_target_pressures = COMMON.EMBEDDED_BASE.absolute_target_pressures
    bounded_initial_incremental_seed = COMMON.EMBEDDED_BASE.bounded_initial_incremental_seed
    advance_group_lambdas = COMMON.EMBEDDED_BASE.advance_group_lambdas
    advance_lambdas_by_stability = COMMON.EMBEDDED_BASE.advance_lambdas_by_stability
    initial_sequential_job_lambdas = COMMON.EMBEDDED_BASE.initial_sequential_job_lambdas
    applied_pressures_from_target_history = COMMON.EMBEDDED_BASE.applied_pressures_from_target_history
    history_totals_from_embedded_base_and_applied = COMMON.EMBEDDED_BASE.history_totals_from_embedded_base_and_applied
    monotonic_stage_applied_pressures = COMMON.EMBEDDED_BASE.monotonic_stage_applied_pressures
    PHASE_COUPLED = COMMON.CONTROLLER.PHASE_COUPLED
    PHASE_SUPPORT = COMMON.CONTROLLER.PHASE_SUPPORT
    PHASE_SERIAL_PRE = COMMON.CONTROLLER.PHASE_SERIAL_PRE
    PHASE_SERIAL_ALL = COMMON.CONTROLLER.PHASE_SERIAL_ALL
    PHASE_COMPLETE = COMMON.CONTROLLER.PHASE_COMPLETE
    normalize_state = COMMON.CONTROLLER.normalize_state
    controller_config = COMMON.CONTROLLER.controller_config
    active_groups_for_phase = COMMON.CONTROLLER.active_groups_for_phase
    plan_stage_trial_lambdas = COMMON.CONTROLLER.plan_stage_trial_lambdas
    zero_inactive_applied = COMMON.CONTROLLER.zero_inactive_applied
    after_success = COMMON.CONTROLLER.after_success
    trial_advanced_groups = COMMON.CONTROLLER.trial_advanced_groups
    support_complete = COMMON.CONTROLLER.support_complete
    plastic_az_complete = COMMON.CONTROLLER.plastic_az_complete

    BASE_INP = "Job-3new.inp"
    HANDOFF_JSON = "V48_HANDOFF.json"
    EXTRACTOR = "V58_REMESH.py"
    REPORTER = "V58_REMESH.py"
    REPORT_CORE = "V58_REMESH.py"
    SHAPE_BUILDER = "V58_REMESH.py"
    JOB3_BASE = "Job-3.inp"
    CONFIG_JSON = "V58_CONFIG.json"
    PEEQ_POLICY = "V58_REMESH.py"
    THICKNESS_MODULE = "V58_REMESH.py"
    THICKNESS_APPLIER = "V58_REMESH.py"
    V82_PROBE = "V58_REMESH.py"
    V82_CONTROLLER = "V58_REMESH.py"
    GROUP_POLICY = "V58_REMESH.py"
    ABAQUS_CMD = "abaqus"
    ABAQUS_CPUS = 1
    ABAQUS_GPUS = 1
    ABAQUS_MP_MODE = "mpi"
    ABAQUS_TERMINAL_MARKER_GRACE_SECONDS = 60.0
    ABAQUS_ARTIFACT_GRACE_SECONDS = 10.0
    ABAQUS_INTER_JOB_COOLDOWN_SECONDS = 20.0
    # Keep the per-stage solver directory short.  The serial-stage directory can
    # already be close to the legacy Windows MAX_PATH limit; the former
    # ``run_feedback`` name made the bootstrap extractor destination 264
    # characters long and Python 2.7 reported a misleading ENOENT during retry.
    # All authoritative consumers use V60_STAGE_STATUS.json.work_dir, so the short
    # name changes storage only, not controller or result semantics.
    WORK_DIR_BASE = "rf"
    REMOVE_OLD_LOCK_FILES = True
    SHOW_STA_TAIL = True
    QUIET_EXTRACTION = True

    AZ_PRESSURE_REGEX = r"^AZ_p_surface_(\d+)$"
    EXACT_FALLBACK_LENGTH_BY_GROUP = {
        "AZ": "AZ_L_sur_TOTAL",
        "PEDI_01": "PEDI_L_sur_01",
        "PEDI_02": "PEDI_L_sur_02",
        "TOP": "top_L_sur",
    }
    EXACT_FALLBACK_GROUP_BY_SURFACE = {
        "PEDI_P_SURFACE_01": "PEDI_01",
        "PEDI_P_SURFACE_02": "PEDI_02",
        "TOP_SURFACE_P": "TOP",
    }
    IMMUTABLE_L0_SOURCE_NAME = "PREPARED_SOURCE_Job-3.inp"
    IMMUTABLE_L0_SET_NAMES = (
        ['AZ_L_sur_TOTAL', 'PEDI_L_sur_01', 'PEDI_L_sur_02', 'top_L_sur'] +
        ['AZ_L_sur_%02d' % i for i in range(1, 16)]
    )
    GAMMA = 3.0
    RAMP_STEP = 0.10
    RAMP_MAX = 1.0
    MAX_ITER = 60
    TOL_PRESSURE = 1.0e-1
    TOL_LENGTH = 1.0e-1
    NEGATIVE_APPLIED_POLICY = "ERROR"
    REQUIRE_ZERO_CONTROLLED_PRESSURES = False
    ZERO_PRESSURE_TOL = 1.0e-14
    AZ_COMMON_PRESSURE_TOL = 1.0e-10
    INP_LENGTH_MODULE = "V58_REMESH.py"
    INITIAL_APPLIED_GUESS_MAGNITUDE = 1.0e-1
    INITIAL_APPLIED_ZERO_TOL = 1.0e-14
    INITIAL_APPLIED_GUESS_POLICY = "INHERIT_LAMBDA_POSITIVE_SEED_THEN_PROGRESS_EACH_SOLVED_JOB"
    RUNTIME_LOAD_DIRECTION_AUDIT = True
    CONTROLLED_PRESSURE_AMPLITUDE_MODE = "RAMP"
    ABAQUS_SOLVER_FIELD_CONTROLS_ENABLED = False
    ABAQUS_DISPLACEMENT_USER_AVERAGE_FLUX = 0.0
    ABAQUS_ROTATION_USER_AVERAGE_FLUX = 0.0
    POSTYIELD_SOLVER_MAX_INCREMENTS = 0

    FEEDBACK_REFERENCE_POLICY = "ORIGINAL_JOB3_L0_PROGRESSIVE_LAMBDA_EMBEDDED_PBASE_HISTORY_PLUS_NONNEGATIVE_APPLIED"
    JOB3NEW_ROLE = "STRESS_FREE_REMESHED_GEOMETRY_ASSOCIATED_WITH_EMBEDDED_PBASE_HISTORY"

    # Every accepted non-remesh serial transition in this set must immediately
    # plan the next command.  PREYIELD_CONTINUE is deliberately included: omitting
    # it leaves trial_previous_lambda_by_region at the old accepted value and
    # solves the same first-yield search command indefinitely.
    SERIAL_IN_STAGE_REPLAN_REASONS = (
        'SYNCHRONIZED_AZ_TARGET_FEEDBACK_CONTINUE',
        'SERIAL_MICROSTEP_ACCEPTED_CONTINUE_SAME_AZ',
        'SERIAL_MICROSTEP_ACCEPTED_WAIT_FOR_LOCAL_PLASTIC_PROGRESS',
        'SERIAL_MICROSTEP_ACCEPTED_WAIT_FOR_POSITIVE_APPLIED_PRESSURE',
        'SERIAL_MICROSTEP_ACCEPTED_LOCALIZE_PEEQ_STALL',
        'SERIAL_MICROSTEP_ACCEPTED_PREYIELD_CONTINUE_TO_FIRST_PLASTIC',
        'ACCEPTED_PEEQ_SYNC_CONTINUE_UNREADY_AZ_NO_REMESH',
        'POSTYIELD_GLOBAL_ELASTIC_CONTINUE_NO_PEEQ_REMESH_GATE',
        'LOCAL_AZ_CONTINUE_WITH_CURRENT_MATERIALS',
    )


    def serial_transition_requires_in_stage_replan(reason):
        return reason in SERIAL_IN_STAGE_REPLAN_REASONS

    # Optional V60 runtime overrides. The inherited solver logic remains unchanged,
    # but target lambda, tolerances, iteration limits, and Abaqus resources are
    # controlled from V58_CONFIG.json when it is present in the stage folder.
    try:
        with open(CONFIG_JSON, "r") as _cfg_file:
            _cfg = json.load(_cfg_file)
        ABAQUS_CMD = str(_cfg.get("abaqus_command", ABAQUS_CMD))
        ABAQUS_CPUS = int(_cfg.get("abaqus_cpus", ABAQUS_CPUS))
        ABAQUS_GPUS = int(_cfg.get("abaqus_gpus", ABAQUS_GPUS))
        ABAQUS_MP_MODE = str(_cfg.get("abaqus_mp_mode", ABAQUS_MP_MODE)).strip().lower()
        if ABAQUS_MP_MODE not in ("mpi", "threads"):
            raise RuntimeError("abaqus_mp_mode must be 'mpi' or 'threads'")
        ABAQUS_TERMINAL_MARKER_GRACE_SECONDS = max(
            10.0,
            float(_cfg.get("abaqus_terminal_marker_grace_seconds", ABAQUS_TERMINAL_MARKER_GRACE_SECONDS)))
        ABAQUS_ARTIFACT_GRACE_SECONDS = max(
            5.0,
            float(_cfg.get("abaqus_artifact_grace_seconds", ABAQUS_ARTIFACT_GRACE_SECONDS)))
        ABAQUS_INTER_JOB_COOLDOWN_SECONDS = max(
            0.0,
            float(_cfg.get("abaqus_inter_job_cooldown_seconds", ABAQUS_INTER_JOB_COOLDOWN_SECONDS)))
        GAMMA = float(_cfg.get("pressure_length_exponent", GAMMA))
        RAMP_STEP = float(_cfg.get("lambda_increment", RAMP_STEP))
        RAMP_MAX = float(_cfg.get("target_lambda", RAMP_MAX))
        MAX_ITER = int(_cfg.get("max_feedback_iterations_per_stage", MAX_ITER))
        TOL_PRESSURE = float(_cfg.get("pressure_residual_tolerance", TOL_PRESSURE))
        TOL_LENGTH = float(_cfg.get("relative_length_change_tolerance", TOL_LENGTH))
        INITIAL_APPLIED_GUESS_MAGNITUDE = abs(float(_cfg.get("initial_absolute_pressure_MPa", _cfg.get("first_continuation_delta_guess_MPa", INITIAL_APPLIED_GUESS_MAGNITUDE))))
        RUNTIME_LOAD_DIRECTION_AUDIT = bool(_cfg.get("runtime_load_direction_audit", RUNTIME_LOAD_DIRECTION_AUDIT))
        CONTROLLED_PRESSURE_AMPLITUDE_MODE = str(_cfg.get("controlled_pressure_amplitude_mode", CONTROLLED_PRESSURE_AMPLITUDE_MODE)).upper()
        ABAQUS_SOLVER_FIELD_CONTROLS_ENABLED = bool(
            _cfg.get("abaqus_solver_field_controls_enabled",
                     ABAQUS_SOLVER_FIELD_CONTROLS_ENABLED))
        ABAQUS_DISPLACEMENT_USER_AVERAGE_FLUX = max(
            0.0, float(_cfg.get("abaqus_displacement_user_average_flux",
                                ABAQUS_DISPLACEMENT_USER_AVERAGE_FLUX)))
        ABAQUS_ROTATION_USER_AVERAGE_FLUX = max(
            0.0, float(_cfg.get("abaqus_rotation_user_average_flux",
                                ABAQUS_ROTATION_USER_AVERAGE_FLUX)))
        POSTYIELD_SOLVER_MAX_INCREMENTS = max(0, int(dict(
            _cfg.get('v82_serial_controller', {}) or {}).get(
                'postyield_solver_max_increments',
                POSTYIELD_SOLVER_MAX_INCREMENTS)))
    except Exception:
        _cfg = {}


    def adaptive_feedback_iteration_limit(base_limit, target_lambda,
                                          group_lambdas, controller_state,
                                          active_group, planned_increment,
                                          config=None):
        """Scale a serial stage budget to its remaining lambda/microstep count."""
        config = config or {}
        base_limit = max(1, int(base_limit))
        enabled = bool(config.get(
            'adaptive_max_feedback_iterations_enabled', False))
        margin = max(0, int(config.get(
            'adaptive_max_feedback_iterations_margin', 30)))
        cap = max(base_limit, int(config.get(
            'adaptive_max_feedback_iterations_cap', 800)))
        state = controller_state or {}
        phase = state.get('phase')
        audit = {
            'enabled': enabled,
            'base_limit': base_limit,
            'margin': margin,
            'cap': cap,
            'phase': phase,
            'active_group': active_group,
            'groups': {},
            'selected_limit': base_limit,
        }
        if (not enabled or
                phase not in (PHASE_SERIAL_PRE, PHASE_SERIAL_ALL)):
            return base_limit, audit
        candidates = list(state.get('trial_active_groups', []) or [])
        if not candidates and active_group:
            candidates = [active_group]
        step_map = dict(state.get('serial_increment_by_region', {}) or {})
        required_limit = base_limit
        for group in candidates:
            current = max(0.0, float((group_lambdas or {}).get(group, 0.0)))
            step = max(0.0, float(step_map.get(group, planned_increment)))
            remaining = max(0.0, float(target_lambda) - current)
            required_steps = (int(math.ceil(remaining / step - 1.0e-12))
                              if step > 1.0e-15 else 0)
            group_limit = required_steps + margin
            required_limit = max(required_limit, group_limit)
            audit['groups'][group] = {
                'current_command_lambda': current,
                'microstep': step,
                'remaining_lambda': remaining,
                'required_microsteps': required_steps,
                'required_with_margin': group_limit,
            }
        selected = min(cap, required_limit)
        audit['selected_limit'] = selected
        audit['cap_reached'] = bool(required_limit > cap)
        return selected, audit


    def now():
        return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


    def msg(s):
        print("[{0}] {1}".format(now(), s))


    def accepted_resume_initial_pressure_seed(
            handoff, pairs, trial_group_lambdas, original_l0, gamma,
            base_pressure):
        """Recreate an accepted unremeshed stage endpoint before adding a trial.

        A mid-stage resume cannot recompute pressure from the remesh-start lengths:
        feedback has already changed both the accepted deformed lengths and the
        monotonic stage-applied pressure.  The exact accepted pressure is the lower
        bound, and the next target is evaluated from the accepted solved lengths.
        """
        accepted_applied = dict(handoff.get(
            'accepted_stage_applied_pressure_by_surface', {}) or {})
        accepted_lengths = dict(handoff.get(
            'accepted_stage_current_length_by_set', {}) or {})
        if not accepted_applied and not accepted_lengths:
            return None
        if not accepted_applied or not accepted_lengths:
            raise RuntimeError(
                'Accepted microstep resume requires both applied pressure and '
                'current-length maps')
        missing_surfaces = [
            pair['surface'] for pair in pairs
            if pair['surface'] not in accepted_applied]
        missing_lengths = [
            pair['length_set'] for pair in pairs
            if pair['length_set'] not in accepted_lengths]
        if missing_surfaces or missing_lengths:
            raise RuntimeError(
                'Accepted microstep resume seed is incomplete: surfaces={0}, '
                'lengths={1}'.format(missing_surfaces, missing_lengths))
        accepted_applied = dict((
            pair['surface'], max(0.0, float(
                accepted_applied[pair['surface']]))) for pair in pairs)
        accepted_lengths = dict((
            pair['length_set'], float(accepted_lengths[pair['length_set']]))
            for pair in pairs)
        target = absolute_target_pressures(
            pairs, trial_group_lambdas, accepted_lengths, original_l0, gamma)
        required, unused_total, unused_clipped = \
            applied_pressures_from_target_history(
                pairs, target, base_pressure)
        seeded, positive_deficit = monotonic_stage_applied_pressures(
            pairs, accepted_applied, required)
        return {
            'accepted_applied_pressure_by_surface': accepted_applied,
            'accepted_current_length_by_set': accepted_lengths,
            'target_pressure_by_surface': target,
            'required_applied_pressure_by_surface': required,
            'seeded_applied_pressure_by_surface': seeded,
            'positive_deficit_by_surface': positive_deficit,
            'source_job': handoff.get('accepted_stage_pressure_source_job'),
            'policy': handoff.get('accepted_stage_pressure_seed_policy'),
        }


    def hold_equivalent_band_completed_applied_pressure(
            pairs, proposed_applied, accepted_applied, controller_state):
        """Do not add pressure after a physical equivalent-band completion.

        The command lambda is bookkeeping-only after completion.  In an
        unremeshed continuation the exact accepted applied endpoint is held.  If
        the accepted pressure has just been embedded into Pbase by a controlled
        remesh, the corresponding Abaqus delta is held at zero.
        """
        out = dict(proposed_applied or {})
        accepted = dict(accepted_applied or {})
        completed = dict((controller_state or {}).get(
            'equivalent_target_complete_by_region', {}) or {})
        held = {}
        for pair in pairs:
            group = pair['group']
            surface = pair['surface']
            if not bool(completed.get(group, False)):
                continue
            value = max(0.0, float(accepted.get(surface, 0.0)))
            out[surface] = value
            held[surface] = {
                'group': group,
                'held_applied_pressure': value,
            }
        return out, held


    def read_text(path):
        with open(path, "r") as f:
            return f.read()


    def sha256_file(path):
        digest = hashlib.sha256()
        with open(path, 'rb') as f:
            while True:
                block = f.read(1024 * 1024)
                if not block:
                    break
                digest.update(block)
        return digest.hexdigest()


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


    def make_unique_dir(base):
        if not os.path.exists(base):
            return base
        i = 1
        while True:
            p = base + "_" + str(i)
            if not os.path.exists(p):
                return p
            i += 1


    def tail(path, n=80):
        if not os.path.exists(path):
            return ""
        try:
            with open(path, "r") as f:
                lines = f.readlines()
            return "".join(lines[-n:])
        except Exception:
            return ""


    def sleep_uninterrupted(seconds):
        """Finish a cooldown even if Windows reports EINTR to Python 2 sleep."""
        deadline = time.time() + max(0.0, float(seconds))
        while True:
            remaining = deadline - time.time()
            if remaining <= 0.0:
                return
            try:
                time.sleep(remaining)
                return
            except (IOError, OSError) as exc:
                if (getattr(exc, "errno", None) == 4 or
                        "Interrupted function call" in str(exc)):
                    continue
                raise


    def run_command(cmd, cwd=None):
        print("RUN:", cmd)
        rc = subprocess.call(cmd, shell=True, cwd=cwd)
        print("RETURN CODE:", rc)
        return rc


    def abaqus_terminal_status(work_dir, job):
        sta = tail(os.path.join(work_dir, job + ".sta"), 120).upper()
        if "THE ANALYSIS HAS COMPLETED SUCCESSFULLY" in sta:
            return "success"
        if "THE ANALYSIS HAS NOT BEEN COMPLETED" in sta:
            return "failure"
        return None


    def best_effort_watchdog_log(message):
        """Do not let a stale/closed visible-console handle defeat cleanup."""
        try:
            print(message)
        except Exception:
            pass


    def terminate_owned_process_tree(pid):
        """Terminate only the command tree launched by this runner."""
        sink = open(os.devnull, "w")
        try:
            killer = subprocess.Popen(
                ["taskkill", "/PID", str(int(pid)), "/T", "/F"],
                stdout=sink, stderr=sink)
            deadline = time.time() + 5.0
            while killer.poll() is None and time.time() < deadline:
                time.sleep(0.25)
            if killer.poll() is None:
                try:
                    killer.terminate()
                except Exception:
                    pass
                return -1
            return killer.returncode
        finally:
            sink.close()


    def run_abaqus_job_raw(cmd, cwd, job):
        """Return after Abaqus exits or a terminal .sta marker has settled.

        Some Windows launcher/DriverLM trees remain alive after Standard has
        already written a definitive success/failure marker. Waiting forever here
        prevents the master from accepting the result or scheduling the mandated
        same-start reduced-increment retry. The PID is the private cmd tree created
        by this call, so unrelated Abaqus/CAE processes are never targeted.
        """
        print("RUN:", cmd)
        proc = subprocess.Popen(cmd, shell=True, cwd=cwd)
        terminal_status = None
        terminal_seen_at = None
        while True:
            rc = proc.poll()
            if rc is not None:
                print("RETURN CODE:", rc)
                return rc

            status = abaqus_terminal_status(cwd, job)
            if terminal_status is None and status is not None:
                terminal_status = status
                terminal_seen_at = time.time()
            elif status is not None and terminal_status is not None and status != terminal_status:
                raise RuntimeError("Conflicting Abaqus terminal markers for " + job)
            if (terminal_status is not None and terminal_seen_at is not None and
                    time.time() - terminal_seen_at >= ABAQUS_TERMINAL_MARKER_GRACE_SECONDS):
                # Cleanup must happen before any console output.  On Windows an
                # inherited visible-CMD handle can become invalid even though the
                # solver result is complete; printing first used to raise IOError
                # and strand the otherwise finished DriverLM tree.
                terminate_owned_process_tree(proc.pid)
                best_effort_watchdog_log(
                    "ABAQUS TERMINAL MARKER WATCHDOG: status={0}, grace={1:.1f}s, owned_pid={2}".format(
                        terminal_status, ABAQUS_TERMINAL_MARKER_GRACE_SECONDS, proc.pid))
                for unused in range(20):
                    rc = proc.poll()
                    if rc is not None:
                        break
                    time.sleep(0.5)
                if terminal_status == "success":
                    best_effort_watchdog_log(
                        "RETURN CODE: 0 (terminal success marker; stale owned launcher tree closed)")
                    return 0
                best_effort_watchdog_log(
                    "RETURN CODE: 1 (terminal failure marker; stale owned launcher tree closed)")
                return 1
            time.sleep(2.0)


    def run_abaqus_job(cmd, cwd, job):
        try:
            COMMON.prepare_diagnostic_pair(cwd, job)
        except Exception:
            _record_diagnostic_failure(cwd, job, 'PREPARE')
            raise
        COMMON.record_gui_solver_input(cwd, job)
        main_rc = run_abaqus_job_raw(cmd, cwd, job)
        try:
            COMMON.run_diagnostic_after_main(cwd, job, run_abaqus_job_raw)
        except Exception:
            _record_diagnostic_failure(cwd, job, 'SOLVE')
            raise
        return main_rc


    def completed_artifact_signature(paths):
        signature = []
        try:
            for path in paths:
                if not os.path.exists(path) or os.path.getsize(path) <= 0:
                    return None
                if path.lower().endswith('.json'):
                    with open(path, 'r') as artifact_file:
                        json.load(artifact_file)
                signature.append((path, os.path.getsize(path), os.path.getmtime(path)))
        except Exception:
            return None
        return tuple(signature)


    def run_abaqus_artifact_command(cmd, cwd, artifact_paths):
        """Finish an owned Abaqus-Python task once final artifacts are stable."""
        print("RUN:", cmd)
        # Every listed path is a derived output of this command.  Remove leftovers
        # from an earlier invocation so an old constant-name artifact (notably
        # V82_FRAME_SELECTION.json) cannot satisfy the watchdog before the current
        # probe has written its own result.
        for path in artifact_paths:
            try:
                if os.path.exists(path):
                    os.remove(path)
            except OSError:
                pass
        proc = subprocess.Popen(cmd, shell=True, cwd=cwd)
        stable_signature = None
        stable_since = None
        while True:
            rc = proc.poll()
            if rc is not None:
                print("RETURN CODE:", rc)
                return rc
            signature = completed_artifact_signature(artifact_paths)
            # A transient Windows sharing/read failure must not erase proof that
            # complete artifacts were already observed. A real size/mtime change
            # still resets the stability clock.
            if signature is not None and signature != stable_signature:
                stable_signature = signature
                stable_since = time.time()
            if (stable_signature is not None and stable_since is not None and
                    time.time() - stable_since >= ABAQUS_ARTIFACT_GRACE_SECONDS):
                terminate_owned_process_tree(proc.pid)
                # The artifacts, not the occasionally stale Windows launcher, are
                # authoritative.  Do not poll or print through an inherited console
                # handle after cleanup; either operation can strand an otherwise
                # completed runner on some SIMULIA launcher versions.
                return 0
            time.sleep(2.0)


    def job_success(work_dir, job):
        sta = tail(os.path.join(work_dir, job + ".sta"), 120).upper()
        msgt = tail(os.path.join(work_dir, job + ".msg"), 120).upper()
        dat = tail(os.path.join(work_dir, job + ".dat"), 120).upper()
        odb = os.path.join(work_dir, job + ".odb")
        if not COMMON.diagnostic_pair_completed(work_dir, job):
            return False
        if "THE ANALYSIS HAS NOT BEEN COMPLETED" in sta:
            return False
        if "THE ANALYSIS HAS COMPLETED SUCCESSFULLY" in sta:
            return True
        if "THE ANALYSIS HAS NOT BEEN COMPLETED" in sta:
            return False
        if "ERROR" in msgt or "ERROR" in dat:
            return False
        # A partial ODB can exist after a failed analysis. Never treat ODB existence
        # alone as success; require the explicit successful-completion line in .sta.
        return False


    def print_failure(work_dir, job):
        print("")
        print("V60 analysis failed. Recent diagnostics:")
        for ext in [".dat", ".msg", ".sta", ".log"]:
            print("")
            print("--- " + job + ext + " ---")
            txt = tail(os.path.join(work_dir, job + ext), 100)
            print(txt if txt else "<missing or empty>")


    def list_all_dsload(inp_text):
        found = []
        in_ds = False
        amp = None
        for line in inp_text.splitlines():
            st = line.strip()
            if st.startswith("*"):
                in_ds = st.lower().startswith("*dsload")
                amp = None
                if in_ds:
                    amp = parse_attrs(st).get("amplitude")
                continue
            if in_ds and st and not st.startswith("**"):
                p = [x.strip() for x in st.split(",")]
                if len(p) >= 3 and p[1].upper() == "P":
                    found.append((p[0], float_token(p[2]), amp))
        return found


    def parse_keyword_names(inp_text, keyword, attr):
        out = []
        for line in inp_text.splitlines():
            st = line.strip()
            if not st.lower().startswith(keyword.lower()):
                continue
            m = re.search(r"(?i)(?:^|,)\s*" + re.escape(attr) + r"\s*=\s*([^,\s]+)", st)
            if m:
                out.append(m.group(1))
        return out


    def all_set_names(inp_text):
        vals = parse_keyword_names(inp_text, "*Elset", "elset") + parse_keyword_names(inp_text, "*Nset", "nset")
        seen = {}
        out = []
        for v in vals:
            k = v.upper()
            if k not in seen:
                seen[k] = True
                out.append(v)
        return out


    def first_existing(candidates, actual):
        u = dict((x.upper(), x) for x in actual)
        for c in candidates:
            if c.upper() in u:
                return u[c.upper()]
        return None


    def ci_get(mapping, name):
        target = str(name).upper()
        for k, v in mapping.items():
            if str(k).upper() == target:
                return v
        raise KeyError(name)


    def _ci_value(mapping, name):
        target = str(name).upper()
        for k, v in mapping.items():
            if str(k).upper() == target:
                return v
        return None


    def _resolve_exact_assembly_elset(case_map, requested):
        actual = case_map.get(str(requested).upper())
        if actual is None:
            raise RuntimeError(
                "Exact Assembly-level Elset from handoff/input mapping not found in Job-3new.inp: " + str(requested))
        return actual


    def detect_pairs(inp_text, handoff):
        """Use exact Job-3new pressure names and exact handoff Assembly-set mapping.

        No length-set aliases are guessed.  If older handoff metadata lacks
        surface_length_set/surface_group, only the four explicit legacy names are
        used as a compatibility fallback.
        """
        ds_rows = list_all_dsload(inp_text)
        case_map = assembly_elset_case_map(BASE_INP)
        if not case_map:
            raise RuntimeError("No Assembly-level Elsets were found in Job-3new.inp")

        surface_length_h = handoff.get("surface_length_set", {})
        surface_group_h = handoff.get("surface_group", {})
        p_ref = handoff.get("p_ref_by_surface", {})
        base = handoff.get("base_pressure_by_surface", {})

        controlled = []
        rx = re.compile(AZ_PRESSURE_REGEX, re.I)
        for actual, value, amp in ds_rows:
            m = rx.match(actual)
            if m:
                index = int(m.group(1))
                controlled.append((0, index, actual, "AZ_%02d" % index))
                continue
            up = actual.upper()
            if up in EXACT_FALLBACK_GROUP_BY_SURFACE:
                controlled.append((1, 0, actual, EXACT_FALLBACK_GROUP_BY_SURFACE[up]))
        controlled.sort()
        if not controlled:
            raise RuntimeError("No controlled pressure rows were found in Job-3new.inp")

        pairs = []
        for _, num, surf, fallback_group in controlled:
            mapped_group = _ci_value(surface_group_h, surf)
            if num > 0:
                local_group = "AZ_%02d" % num
                # A legacy handoff may say AZ; V79 always expands it to the numbered key.
                if mapped_group is not None and str(mapped_group).upper().startswith('AZ_'):
                    group = str(mapped_group)
                else:
                    group = local_group
                family = 'AZ'
            else:
                group = str(mapped_group) if mapped_group is not None else fallback_group
                family = group
            requested_set = _ci_value(surface_length_h, surf)
            if requested_set is None and family == 'AZ':
                requested_set = 'AZ_L_sur_%02d' % num
            if requested_set is None:
                requested_set = EXACT_FALLBACK_LENGTH_BY_GROUP.get(group)
            if requested_set is None:
                raise RuntimeError("No exact surface_length_set mapping for pressure surface " + surf)
            actual_set = _resolve_exact_assembly_elset(case_map, requested_set)

            pref = _ci_value(p_ref, surf)
            pbase = _ci_value(base, surf)
            if pref is None:
                raise RuntimeError("P_ref missing from handoff for " + surf)
            if pbase is None:
                raise RuntimeError("P_base missing from handoff for " + surf)

            pairs.append({
                "group": group,
                "family": family,
                "num": num if family == "AZ" else 1,
                "surface": surf,
                "length_set": actual_set,
                "p_ref": float(pref),
                "p_base": float(pbase),
                "handoff_length_set": str(requested_set),
            })

        az_pairs = [p for p in pairs if p.get("family", p["group"]) == "AZ"]
        if not az_pairs:
            raise RuntimeError("No AZ pressure rows were mapped")
        # V86 controls AZ_02..AZ_15 independently.  AZ_01 is a support region and
        # may legitimately use a different reference pressure.  All
        # downstream target and residual calculations already use each pair's own
        # P_ref, so enforcing one common value across AZ_01..AZ_15 is contradictory
        # and rejects otherwise valid full-cycle source models.
        invalid_pref = [
            (p["surface"], p["p_ref"]) for p in az_pairs
            if not (float(p["p_ref"]) > 0.0 and
                    float('-inf') < float(p["p_ref"]) < float('inf'))]
        if invalid_pref:
            raise RuntimeError("AZ P_ref values must be positive and finite: " + str(invalid_pref))
        return pairs


    def replace_pressure_lines(inp_text, values):
        out = inp_text
        for surf, val in values.items():
            pat = r"(?im)^(\s*" + re.escape(surf) + r"\s*,\s*P\s*,\s*)([-+0-9.eEdD]+)(\s*)$"
            def repl(m):
                return m.group(1) + "{0:.12e}".format(val) + m.group(3)
            out, n = re.subn(pat, repl, out)
            if n != 1:
                raise RuntimeError("Pressure replacement is not unique for {0}; matches={1}".format(surf, n))
        return out


    def limit_step_max_increments(inp_text, maximum):
        """Bound post-yield cutback work without changing equations or loads."""
        maximum = int(maximum)
        if maximum <= 0:
            return inp_text
        pattern = re.compile(
            r'(?im)^(\*Step\b[^\r\n]*?\binc\s*=\s*)\d+')
        updated, count = pattern.subn(
            lambda match: match.group(1) + str(maximum), inp_text)
        if count != 1:
            raise RuntimeError(
                'Expected exactly one *Step inc= row, found %d' % count)
        return updated


    def remove_controlled_dsload_amplitudes(inp_text, surfaces):
        # The base/applied bookkeeping assumes each controlled load follows the Step
        # default RAMP. Remove per-*Dsload amplitude attributes only from blocks that
        # contain controlled surfaces.
        lines = inp_text.splitlines(True)
        out = []
        i = 0
        controlled = dict((s.upper(), True) for s in surfaces)
        while i < len(lines):
            line = lines[i]
            if line.strip().lower().startswith("*dsload"):
                j = i + 1
                block = []
                while j < len(lines) and not lines[j].lstrip().startswith("*"):
                    block.append(lines[j])
                    j += 1
                has_controlled = False
                for row in block:
                    p = [x.strip() for x in row.split(",")]
                    if p and p[0].upper() in controlled:
                        has_controlled = True
                if has_controlled:
                    parts = [x.strip() for x in line.strip().split(",")]
                    parts = [x for x in parts if not x.lower().startswith("amplitude=")]
                    newline = ", ".join(parts) + ("\r\n" if line.endswith("\r\n") else "\n")
                    out.append(newline)
                else:
                    out.append(line)
                out.extend(block)
                i = j
                continue
            out.append(line)
            i += 1
        return "".join(out)


    def ensure_step_ramp(inp_text):
        pat = re.compile(r"(?im)^\s*\*Step([^\r\n]*)$")
        def repl(m):
            header = "*Step" + m.group(1)
            parts = [x.strip() for x in header.split(",")]
            kept = [parts[0]]
            found = False
            for p in parts[1:]:
                if p.lower().startswith("amplitude="):
                    kept.append("amplitude=RAMP")
                    found = True
                elif p:
                    kept.append(p)
            if not found:
                kept.append("amplitude=RAMP")
            return ", ".join(kept)
        out, n = pat.subn(repl, inp_text, count=1)
        if n != 1:
            raise RuntimeError("Could not find *Step header")
        return out


    def apply_solver_field_controls(inp_text):
        """Set only q_u for tiny-load force/moment convergence scaling."""
        if not ABAQUS_SOLVER_FIELD_CONTROLS_ENABLED:
            return inp_text
        displacement_flux = float(ABAQUS_DISPLACEMENT_USER_AVERAGE_FLUX)
        rotation_flux = float(ABAQUS_ROTATION_USER_AVERAGE_FLUX)
        if displacement_flux <= 0.0 or rotation_flux <= 0.0:
            raise RuntimeError(
                'Enabled solver field controls require positive displacement and '
                'rotation user-average flux values')
        # Remeshed/accepted Job-3new inputs inherit the previous generated V85
        # block.  Remove every generated block before inserting the current
        # configured values; otherwise Abaqus sees both blocks and the trailing
        # inherited values override the new JSON tuning.
        generated_block_re = re.compile(
            r'(?im)^\s*\*\*\s*V85 tiny-load convergence scale:'
            r'[^\r\n]*\r?\n'
            r'\s*\*controls\s*,\s*parameters\s*=\s*field\s*,'
            r'\s*field\s*=\s*displacement\s*\r?\n'
            r'[^\r\n]*\r?\n'
            r'\s*\*controls\s*,\s*parameters\s*=\s*field\s*,'
            r'\s*field\s*=\s*rotation\s*\r?\n'
            r'[^\r\n]*(?:\r?\n)?')
        cleaned_text = generated_block_re.sub('', inp_text)
        reset_re = re.compile(r'(?im)^\s*\*controls\s*,\s*reset\s*$')
        matches = list(reset_re.finditer(cleaned_text))
        if len(matches) != 1:
            raise RuntimeError(
                'Expected exactly one *Controls, reset line, found {0}'.format(
                    len(matches)))
        block = (
            '*Controls, reset\n'
            '** V85 tiny-load convergence scale: default ratios, q_u only\n'
            '*Controls, parameters=field, field=displacement\n'
            '0.005, 0.01, 0.01, {0:.16e}, 0.02, 1e-5, 0.001, 1e-8\n'
            '*Controls, parameters=field, field=rotation\n'
            '0.005, 0.01, 0.01, {1:.16e}, 0.02, 1e-5, 0.001, 1e-8'.format(
                displacement_flux, rotation_flux))
        return reset_re.sub(block, cleaned_text, count=1)


    def read_measure_csv(path):
        data = {}
        with open(path, "r") as f:
            for row in csv.DictReader(f):
                if "last_boundary_length" in row:
                    last = float(row["last_boundary_length"])
                    first = float(row["first_boundary_length"])
                else:
                    last = float(row["last_area"])
                    first = float(row["first_area"])
                data[row["set_name"]] = {"first": first, "last": last, "ordering": row.get("ordering", "")}
        return data


    def case_get(mapping, name):
        for k, v in mapping.items():
            if str(k).upper() == str(name).upper():
                return v
        raise KeyError(name)


    def immutable_l0_sha256(lengths):
        rows = []
        for name in IMMUTABLE_L0_SET_NAMES:
            rows.append((name.upper(), float(case_get(lengths, name))))
        rows.sort()
        payload = '\n'.join('{0}={1:.17e}'.format(name, value)
                            for name, value in rows)
        return hashlib.sha256(payload.encode('ascii')).hexdigest()


    def assert_same_immutable_l0(expected, actual, source):
        for name in IMMUTABLE_L0_SET_NAMES:
            left = float(case_get(expected, name))
            right = float(case_get(actual, name))
            if left != right:
                raise RuntimeError(
                    'IMMUTABLE_L0 changed for {0}: handoff={1:.17e}, {2}={3:.17e}'.format(
                        name, left, source, right))


    def load_immutable_l0(handoff):
        values = handoff.get('immutable_L0_by_set') or handoff.get('original_L0_by_set') or {}
        canonical = dict((name, float(case_get(values, name)))
                         for name in IMMUTABLE_L0_SET_NAMES)
        original = handoff.get('original_L0_by_set') or {}
        assert_same_immutable_l0(canonical, original, 'original_L0_by_set')
        source = handoff.get('immutable_l0_source')
        if os.path.basename(str(source or '')) != IMMUTABLE_L0_SOURCE_NAME:
            raise RuntimeError(
                'Stage handoff does not identify PREPARED_SOURCE_Job-3.inp as the '
                'immutable L0 source: ' + str(source))
        digest = immutable_l0_sha256(canonical)
        recorded = handoff.get('immutable_l0_sha256')
        if recorded and str(recorded) != digest:
            raise RuntimeError(
                'Stage handoff IMMUTABLE_L0 checksum mismatch: recorded={0}, actual={1}'.format(
                    recorded, digest))
        return canonical, digest


    def print_immutable_l0(lengths):
        rows = [('AZ_%02d' % i, 'AZ_L_sur_%02d' % i) for i in range(1, 16)]
        rows += [('PEDI_01', 'PEDI_L_sur_01'),
                 ('PEDI_02', 'PEDI_L_sur_02'), ('TOP', 'top_L_sur')]
        print('IMMUTABLE L0 loaded from PREPARED_SOURCE_Job-3.inp')
        for label, set_name in rows:
            print('  {0}: L0={1:.16e}'.format(
                label, float(case_get(lengths, set_name))))


    def group_pressure_rows(pairs, values):
        order = []
        groups = {}
        for p in pairs:
            g = p["group"]
            if g not in groups:
                groups[g] = []
                order.append(g)
            groups[g].append(values[p["surface"]])
        for g in order:
            vals = groups[g]
            print("  {0:<8s}: {1:.8e} ~ {2:.8e} MPa".format(g, min(vals), max(vals)))


    def verify_controlled_pressures_are_zero(inp_text, surfaces):
        rows = list_all_dsload(inp_text)
        found = dict((r[0].upper(), r[1]) for r in rows)
        missing = []
        nonzero = []
        for surf in surfaces:
            key = surf.upper()
            if key not in found:
                missing.append(surf)
            elif abs(float(found[key])) > ZERO_PRESSURE_TOL:
                nonzero.append((surf, float(found[key])))
        if missing:
            raise RuntimeError("Job-3new.inp is missing controlled *Dsload rows: " + str(missing))
        if nonzero:
            print("WARNING: nonzero placeholder pressures will be overwritten, not added: " + str(nonzero))



    def normalize_keyword_rows(rows):
        out = []
        for row in rows:
            st = row.strip()
            if not st or st.startswith('**'):
                continue
            out.append(tuple([x.strip() for x in st.split(',')]))
        return tuple(out)


    def collect_keyword_blocks_simple(inp_text, keyword):
        lines = inp_text.replace('\r\n', '\n').replace('\r', '\n').split('\n')
        out = []
        i = 0
        target = keyword.upper()
        while i < len(lines):
            st = lines[i].strip()
            if st.upper().startswith(target):
                header = st
                rows = []
                j = i + 1
                while j < len(lines) and not lines[j].lstrip().startswith('*'):
                    rows.append(lines[j])
                    j += 1
                out.append((header, parse_attrs(header), rows))
                i = j
                continue
            i += 1
        return out


    def controlled_surface_definitions(inp_text, surfaces):
        wanted = dict((str(x).upper(), str(x)) for x in surfaces)
        found = {}
        for header, attrs, rows in collect_keyword_blocks_simple(inp_text, '*SURFACE'):
            name = attrs.get('name')
            if name is None or str(name).upper() not in wanted:
                continue
            key = str(name).upper()
            if key in found:
                raise RuntimeError('Duplicate controlled *Surface definition: ' + str(name))
            found[key] = {
                'exact_name': str(name),
                'type': str(attrs.get('type', '')).upper(),
                'rows': normalize_keyword_rows(rows),
            }
        return found


    def boundary_signature(inp_text):
        out = []
        for header, attrs, rows in collect_keyword_blocks_simple(inp_text, '*BOUNDARY'):
            header_parts = [x.strip().upper() for x in header.split(',')]
            out.append((tuple(header_parts), normalize_keyword_rows(rows)))
        return tuple(out)


    def step_amplitude_value(inp_text):
        for raw in inp_text.replace('\r\n', '\n').replace('\r', '\n').split('\n'):
            st = raw.strip()
            if st.upper().startswith('*STEP'):
                return str(parse_attrs(st).get('amplitude', '')).upper()
        return ''


    def dsload_rows_detailed(inp_text):
        rows = []
        lines = inp_text.replace('\r\n', '\n').replace('\r', '\n').split('\n')
        i = 0
        while i < len(lines):
            st = lines[i].strip()
            if st.lower().startswith('*dsload'):
                attrs = parse_attrs(st)
                j = i + 1
                while j < len(lines) and not lines[j].lstrip().startswith('*'):
                    row = lines[j].strip()
                    if row and not row.startswith('**'):
                        parts = [x.strip() for x in row.split(',')]
                        if len(parts) >= 3 and parts[1].upper() == 'P':
                            rows.append({
                                'surface': parts[0],
                                'type': parts[1].upper(),
                                'value': float_token(parts[2]),
                                'amplitude': attrs.get('amplitude'),
                            })
                    j += 1
                i = j
                continue
            i += 1
        return rows


    def audit_generated_job_input(job, inp_text, base_text, job3_text, pairs, expected_values, work_dir):
        surfaces = [pair['surface'] for pair in pairs]
        errors = []
        rows = dsload_rows_detailed(inp_text)
        by_surface = {}
        for row in rows:
            by_surface.setdefault(row['surface'].upper(), []).append(row)
        pressure_rows = {}
        for surface in surfaces:
            key = surface.upper()
            found = by_surface.get(key, [])
            if len(found) != 1:
                errors.append('controlled pressure row count for %s is %d, expected 1' % (surface, len(found)))
                continue
            row = found[0]
            expected = float(expected_values[surface])
            pressure_rows[surface] = dict(row)
            pressure_rows[surface]['expected_value'] = expected
            pressure_rows[surface]['absolute_error'] = abs(float(row['value']) - expected)
            if float(row['value']) < -1.0e-14:
                errors.append('negative pressure for %s: %.16e' % (surface, row['value']))
            if abs(float(row['value']) - expected) > max(1.0e-12, 1.0e-10 * max(abs(expected), 1.0)):
                errors.append('pressure magnitude mismatch for %s: expected %.16e actual %.16e' % (
                    surface, expected, row['value']))
            if row.get('amplitude') not in (None, ''):
                errors.append('controlled *Dsload has unexpected amplitude for %s: %s' % (
                    surface, row.get('amplitude')))

        base_surfaces = controlled_surface_definitions(base_text, surfaces)
        job_surfaces = controlled_surface_definitions(inp_text, surfaces)
        job3_surfaces = controlled_surface_definitions(job3_text, surfaces)
        surface_rows = {}
        for surface in surfaces:
            key = surface.upper()
            if key not in base_surfaces or key not in job_surfaces or key not in job3_surfaces:
                errors.append('controlled surface definition missing for ' + surface)
                continue
            if base_surfaces[key] != job_surfaces[key]:
                errors.append('surface definition changed from stage base for ' + surface)
            if job3_surfaces[key] != job_surfaces[key]:
                errors.append('surface name/region/SPOS-SNEG differs from immutable Job-3 for ' + surface)
            surface_rows[surface] = job_surfaces[key]

        base_bc = boundary_signature(base_text)
        job_bc = boundary_signature(inp_text)
        if base_bc != job_bc:
            errors.append('*Boundary blocks changed while generating ' + job)

        step_amp = step_amplitude_value(inp_text)
        if CONTROLLED_PRESSURE_AMPLITUDE_MODE == 'RAMP' and step_amp != 'RAMP':
            errors.append('expected *Step amplitude=RAMP, actual=' + str(step_amp))

        report = {
            'format': 'V77_RUNTIME_LOAD_DIRECTION_AUDIT_1',
            'status': 'PASS' if not errors else 'FAIL',
            'job': job,
            'controlled_pressure_amplitude_mode': CONTROLLED_PRESSURE_AMPLITUDE_MODE,
            'step_amplitude': step_amp,
            'pressure_rows': pressure_rows,
            'controlled_surface_definitions': surface_rows,
            'boundary_signature': repr(job_bc),
            'errors': errors,
        }
        out_path = os.path.join(work_dir, 'V77_LOAD_DIRECTION_AUDIT_{0}.json'.format(job))
        with open(out_path, 'w') as f:
            json.dump(report, f, indent=2, sort_keys=True, ensure_ascii=True)
        with open(os.path.join(work_dir, 'V77_LOAD_DIRECTION_AUDIT_LATEST.json'), 'w') as f:
            json.dump(report, f, indent=2, sort_keys=True, ensure_ascii=True)
        if errors:
            raise RuntimeError('V77 generated-input load/direction audit failed: ' + '; '.join(errors))
        return report


    def run_initial_geometry_measurement_from_inp(base_path, work_dir, length_sets):
        """Measure remeshed geometry directly from Job-3new.inp coordinates.

        No zero-pressure Abaqus/Standard job is submitted.  This avoids numerical
        divergence caused by contact, residual BC/load definitions, or a nearly
        zero-force equilibrium check in a stress-free remeshed model.
        """
        print("")
        print("V60 INITIAL GEOMETRY MEASUREMENT - EXACT ASSEMBLY ELSET TOTAL WIRE LENGTH")
        print("  no Standard analysis and no ODB are used")
        lengths, details = measure_open_boundary_lengths(base_path, length_sets)
        csv_path = os.path.join(work_dir, "V60_initial_geometry_lengths_from_inp.csv")
        with open(csv_path, "w") as f:
            f.write("set_name,length,source,instance,elements,edges,nodes,components,ordering,closed_path,fallback_reason\n")
            for sname in length_sets:
                d = details[sname]
                reason = str(d.get("fallback_reason", "")).replace(",", ";").replace("\n", " ")
                f.write("{0},{1:.16e},{2},{3},{4},{5},{6},{7},{8},{9},{10}\n".format(
                    sname, lengths[sname], d.get("source", ""), d.get("instance", ""),
                    d.get("elements", 0), d.get("edges", 0), d.get("nodes", 0),
                    d.get("components", 0), d.get("ordering", ""),
                    d.get("closed_path", False), reason))
        with open(os.path.join(work_dir, "V60_initial_geometry_lengths_from_inp.json"), "w") as f:
            json.dump({
                "format": "V60_INP_GEOMETRY_EXACT_ASSEMBLY_ELSET_TOTAL_WIRE_LENGTH_1",
                "base_input": os.path.abspath(base_path),
                "feedback_reference_policy": FEEDBACK_REFERENCE_POLICY,
                "job3new_role": JOB3NEW_ROLE,
                "job3new_length_used_as_reference": False,
                "length_by_set": lengths,
                "details_by_set": details,
            }, f, indent=2, sort_keys=True, ensure_ascii=True)
        print("Job-3new CURRENT exact Assembly-Elset total wire lengths:")
        for sname in length_sets:
            d = details[sname]
            print("  {0:<20s}: {1:.12e}  [source={2}, instance={3}, ordering={4}, components={5}]".format(
                sname, lengths[sname], d.get("source", ""), d.get("instance", ""),
                d.get("ordering", ""), d.get("components", 0)))
            if not str(d.get("source", "")).lower().startswith("assembly-set"):
                raise RuntimeError("Length set {0} was not resolved from the Assembly-level set; source={1}".format(
                    sname, d.get("source", "")))
        return lengths



    def pre_step_model_signature(inp_text):
        """Return the complete model-definition text before the first *Step."""
        m=re.search(r'(?im)^\s*\*Step(?:,|\s|$)',inp_text)
        return inp_text if m is None else inp_text[:m.start()]


    def exact_material_names(inp_text):
        out=[]
        for line in inp_text.replace('\r\n','\n').replace('\r','\n').split('\n'):
            st=line.strip()
            if st.upper().startswith('*MATERIAL'):
                a=parse_attrs(st)
                name=a.get('name')
                if name is not None and name not in out:
                    out.append(name)
        return out


    def exact_shell_section_elsets(inp_text):
        out=[]
        for line in inp_text.replace('\r\n','\n').replace('\r','\n').split('\n'):
            st=line.strip()
            if st.upper().startswith('*SHELL SECTION'):
                a=parse_attrs(st)
                name=a.get('elset')
                if name is not None and name not in out:
                    out.append(name)
        return out


    def write_stage_status(root, data):
        path = os.path.join(root, "V60_STAGE_STATUS.json")
        with open(path, "w") as f:
            json.dump(data, f, indent=2, sort_keys=True, ensure_ascii=True)


    def redirect_runner_console_to_log(root):
        """Keep SIMULIA children independent of visible-console selection/I/O."""
        if not bool(_cfg.get('runner_redirect_console_to_log', True)):
            return None
        path = os.path.join(root, 'V60_RUNNER_CONSOLE.log')
        raw = open(path, 'a')
        raw.write('\n=== V60 runner start {0} ===\n'.format(
            time.strftime('%Y-%m-%dT%H:%M:%S')))
        raw.flush()
        try:
            import ctypes
            import msvcrt
            handle = msvcrt.get_osfhandle(raw.fileno())
            ctypes.windll.kernel32.SetHandleInformation(handle, 1, 1)
            ctypes.windll.kernel32.SetStdHandle(-11, handle)
            ctypes.windll.kernel32.SetStdHandle(-12, handle)
        except Exception:
            pass
        os.dup2(raw.fileno(), 1)
        os.dup2(raw.fileno(), 2)
        sys.stdout = os.fdopen(os.dup(1), 'w', 1)
        sys.stderr = os.fdopen(os.dup(2), 'w', 1)
        return path


    def main():
        root = os.getcwd()
        redirect_runner_console_to_log(root)
        base_path = os.path.abspath(BASE_INP)
        handoff_path = os.path.abspath(HANDOFF_JSON)
        remesh_runtime_path = os.path.abspath('V58_REMESH.py')
        common_runtime_path = os.path.abspath('V58_COMMON.py')
        job3_base_path = os.path.abspath(JOB3_BASE)
        config_json_path = os.path.abspath(CONFIG_JSON)

        for required in [base_path, handoff_path, remesh_runtime_path,
                         common_runtime_path, job3_base_path, config_json_path]:
            if not os.path.exists(required):
                raise RuntimeError('Missing ' + required)

        lineage_path = os.path.abspath('V69_STAGE_INPUT_LINEAGE.json')
        if not os.path.isfile(lineage_path):
            raise RuntimeError('V69_STAGE_INPUT_LINEAGE.json is required')
        with open(lineage_path, 'r') as f:
            lineage = json.load(f)
        expected_hash = lineage.get('canonical_stage_sha256')
        actual_hash = sha256_file(base_path)
        if expected_hash and actual_hash != expected_hash:
            raise RuntimeError(
                'V69 stage input hash mismatch; runner is not reading the master-selected geometry. '
                'expected=' + str(expected_hash) + ' actual=' + str(actual_hash))
        stage_index = int(lineage.get('stage_index', 0))
        source_type = lineage.get('source_type')
        allowed_continuation_sources = (
            'PREVIOUS_STAGE_LAST_CONVERGED_REMESH',
            'SERIAL_RETRY_SAME_START',
            'ACCEPTED_PHASE_REPLAN_SAME_START',
        )
        if stage_index > 0 and source_type not in allowed_continuation_sources:
            raise RuntimeError(
                'V69 stage %d cannot use an unapproved continuation geometry; lineage=%r' % (
                    stage_index, lineage))
        if source_type == 'SERIAL_RETRY_SAME_START':
            if lineage.get('failed_trial_committed') is not False:
                raise RuntimeError('SERIAL retry must not commit the failed trial state; lineage=%r' % lineage)
            if not lineage.get('retry_active_group'):
                raise RuntimeError('SERIAL retry lineage is missing retry_active_group; lineage=%r' % lineage)
        if source_type == 'ACCEPTED_PHASE_REPLAN_SAME_START':
            if lineage.get('failed_trial_committed') is not False:
                raise RuntimeError(
                    'Accepted phase replan must not commit the failed trial state; '
                    'lineage=%r' % lineage)
            if lineage.get('accepted_controller_phase') != 'SUPPORT_FINISH':
                raise RuntimeError(
                    'Accepted phase replan must preserve SUPPORT_FINISH; '
                    'lineage=%r' % lineage)
        print('V69 STRICT GEOMETRY LINEAGE CHECK: PASS')
        print('  stage index       :', stage_index)
        print('  actual source     :', lineage.get('source_input'))
        print('  source type       :', source_type)
        print('  canonical alias   :', base_path)
        if stage_index > 0:
            print('  parent failed job :', lineage.get('source_failed_job'))
            print('  selected ODB frame: step={0}, frame={1}, time={2}'.format(
                lineage.get('source_step'), lineage.get('source_frame_index'),
                lineage.get('source_frame_time')))

        with open(handoff_path, 'r') as f:
            handoff = json.load(f)
        controller_state = normalize_state(handoff.get('v82_controller_state', {}), _cfg)
        controller_cfg = controller_config(_cfg)
        if handoff.get('format') not in (
                'V60_JOB3_BASED_HANDOFF_1',
                'V48_MANUAL_REMESH_HANDOFF_GROUP_MEAN_PIECEWISE_4_TARGET_STRAIN_0P01',
                'V48_MANUAL_REMESH_HANDOFF_GROUP_MEAN_PIECEWISE_3',
                'V48_MANUAL_REMESH_HANDOFF_GROUP_MEAN_INCREMENTAL_2',
                'V48_MANUAL_REMESH_HANDOFF_GROUP_MEAN_1',
                'V48_MANUAL_REMESH_HANDOFF_1',
                'V47_MANUAL_REMESH_HANDOFF_GROUP_MEAN_1',
                'V45_MANUAL_REMESH_HANDOFF_1'):
            raise RuntimeError('Unsupported handoff format: ' + str(handoff.get('format')))

        base_text = COMMON.outer_x_hold_strip(read_expanded_inp_text(base_path))
        job3_text = read_expanded_inp_text(job3_base_path)
        pairs = detect_pairs(base_text, handoff)
        surfaces = [pair['surface'] for pair in pairs]
        verify_controlled_pressures_are_zero(base_text, surfaces)
        base_text = remove_controlled_dsload_amplitudes(base_text, surfaces)
        base_text = ensure_step_ramp(base_text)
        base_text = apply_solver_field_controls(base_text)

        expected_materials = handoff.get('original_material_names', [])
        expected_sections = handoff.get('original_shell_section_elsets', [])
        actual_materials = exact_material_names(base_text)
        actual_sections = exact_shell_section_elsets(base_text)
        if not actual_materials:
            raise RuntimeError('Job-3new.inp has no *Material definitions')
        if not actual_sections:
            raise RuntimeError('Job-3new.inp has no *Shell Section assignments')
        actual_materials_upper = [x.upper() for x in actual_materials]
        actual_sections_upper = [x.upper() for x in actual_sections]
        missing_materials = [x for x in expected_materials if str(x).upper() not in actual_materials_upper]
        missing_sections = [x for x in expected_sections if str(x).upper() not in actual_sections_upper]
        if missing_materials:
            print('WARNING: original material names not present after rebuild: ' + str(missing_materials))
        if missing_sections:
            print('WARNING: original shell-section elsets not present after rebuild: ' + str(missing_sections))
        base_model_signature = pre_step_model_signature(base_text)

        original_l0, immutable_l0_hash = load_immutable_l0(handoff)
        print_immutable_l0(original_l0)
        for pair in pairs:
            case_get(original_l0, pair['length_set'])
        historical_base_pressure = dict((pair['surface'], float(pair['p_base'])) for pair in pairs)
        ignored_failed_base_lengths = dict(handoff.get('base_length_by_set', {}))

        work_dir = make_unique_dir(WORK_DIR_BASE)
        os.makedirs(work_dir)
        write_stage_status(root, {
            'status': 'running',
            'work_dir': os.path.abspath(work_dir),
            'base_input': base_path,
            'handoff': handoff_path,
            'pressure_policy': 'V82_PHASED_SERIAL_NONNEGATIVE_DELTA',
            'v82_phase': controller_state.get('phase'),
        })
        for source, dest_name in [
                (remesh_runtime_path, 'V58_REMESH.py'),
                (common_runtime_path, 'V58_COMMON.py'),
                (job3_base_path, JOB3_BASE),
                (config_json_path, CONFIG_JSON),
                (lineage_path, 'V69_STAGE_INPUT_LINEAGE.json'),
                (handoff_path, HANDOFF_JSON)]:
            shutil.copy2(source, os.path.join(work_dir, dest_name))
        write_text(os.path.join(work_dir, 'V69_BASE_FROM_STRICT_STAGE_SOURCE.inp'), base_text)

        length_sets = []
        seen = {}
        for pair in pairs:
            key = pair['length_set'].upper()
            if key not in seen:
                seen[key] = True
                length_sets.append(pair['length_set'])
        with open(os.path.join(work_dir, 'measure_sets.txt'), 'w') as f:
            for set_name in length_sets:
                f.write(set_name + '\n')

        start_lengths = run_initial_geometry_measurement_from_inp(base_path, work_dir, length_sets)
        prev_lengths = dict(start_lengths)
        az_local_rows = []
        for pair in sorted([p for p in pairs if p.get('family', p['group']) == 'AZ'], key=lambda p: p['num']):
            az_local_rows.append({
                'index': int(pair['num']),
                'control_lambda_key': pair['group'],
                'pressure_surface': pair['surface'],
                'local_length_set': pair['length_set'],
                'L0': float(case_get(original_l0, pair['length_set'])),
                'stage_start_L': float(case_get(start_lengths, pair['length_set'])),
                'P_ref': float(pair['p_ref']),
                'Pbase_memory': float(pair['p_base']),
            })
        with open(os.path.join(work_dir, 'V78_AZ_LOCAL_SURFACE_LENGTH_MAPPING.json'), 'w') as f:
            json.dump({
                'format': 'V79_INDEPENDENT_LOCAL_AZ_SURFACE_LENGTH_MAPPING_1',
                'stage_index': stage_index,
                'surface_count': len(az_local_rows),
                'common_AZ_lambda': False,
                'independent_AZ_lambda_per_surface': True,
                'rows': az_local_rows,
            }, f, indent=2, sort_keys=True, ensure_ascii=True)

        # Pbase is history metadata associated with the stress-free remeshed shape.
        # It is NOT written back to Abaqus.  Its equivalent lambda is evaluated
        # exactly once at the remesh/start geometry and then frozen for this stage.
        base_pressure = dict(historical_base_pressure)
        (base_equivalent_start_lambda, base_surface_start_lambda,
         inherited_control_lambdas_raw, inherited_control_lambdas,
         embedded_complete_at_stage_start) = embedded_base_progress_state(
            pairs, base_pressure, start_lengths, original_l0, GAMMA,
            handoff.get('group_lambda', {}), RAMP_MAX)
        initial_pressure = max(0.0, float(INITIAL_APPLIED_GUESS_MAGNITUDE))
        resume_same_trial = bool(controller_state.get('resume_trial_on_next_stage', False))
        if resume_same_trial:
            group_lambdas = dict(inherited_control_lambdas)
            active_group = controller_state.get('trial_active_group')
            planned_increment = 0.0
        else:
            coupled_advance = (controller_state.get('phase') == PHASE_COUPLED)
            group_lambdas, controller_state, active_group, planned_increment = plan_stage_trial_lambdas(
                inherited_control_lambdas, controller_state, _cfg,
                coupled_stage0_advance=coupled_advance)
        controller_state['resume_trial_on_next_stage'] = True
        initial_sync_budget = None
        if _sync_enabled(_cfg):
            COMMON.sync_lambdas(group_lambdas, group_lambdas, _cfg,
                completed_groups=COMMON.individual_completed_groups(controller_state, _cfg))
            if not resume_same_trial:
                initial_coefficients = absolute_target_pressures(
                    pairs, dict((g, 1.0) for g in GROUPS), start_lengths,
                    original_l0, GAMMA)
                group_lambdas, initial_sync_budget = _sync_pressure_command_budget(
                    pairs, inherited_control_lambdas, group_lambdas,
                    initial_coefficients, base_pressure, _cfg)
                _sync_record_trial(controller_state, inherited_control_lambdas,
                                   group_lambdas, _cfg)
                if active_group:
                    planned_increment = group_lambdas[active_group] - inherited_control_lambdas[active_group]
        stage_max_iter, adaptive_iter_audit = adaptive_feedback_iteration_limit(
            MAX_ITER, RAMP_MAX, group_lambdas, controller_state,
            active_group, planned_increment, _cfg)
        with open(os.path.join(
                work_dir, 'V87_ADAPTIVE_FEEDBACK_ITERATION_LIMIT.json'), 'w') as f:
            json.dump(adaptive_iter_audit, f, indent=2, sort_keys=True,
                      ensure_ascii=True)
        print('Adaptive feedback iteration limit: {0} (base={1})'.format(
            stage_max_iter, MAX_ITER))
        active_groups = active_groups_for_phase(controller_state, _cfg)
        accepted_resume_seed = None
        if _sync_enabled(_cfg) and controller_state.get('phase') == PHASE_COUPLED:
            pressure_at_first_job_lambda_on_start = absolute_target_pressures(
                pairs, group_lambdas, start_lengths, original_l0, GAMMA)
            current_applied, current_total, _initial_clipped = applied_pressures_from_target_history(
                pairs, pressure_at_first_job_lambda_on_start, base_pressure)
        elif controller_state.get('phase') == PHASE_COUPLED:
            current_applied, current_total, pressure_at_first_job_lambda_on_start =             bounded_initial_incremental_seed(
                    pairs, base_pressure, start_lengths, original_l0, GAMMA,
                    group_lambdas, initial_pressure)
        else:
            accepted_resume_seed = accepted_resume_initial_pressure_seed(
                handoff, pairs, group_lambdas, original_l0, GAMMA, base_pressure)
            if accepted_resume_seed is not None:
                pressure_at_first_job_lambda_on_start = dict(
                    accepted_resume_seed['target_pressure_by_surface'])
                current_applied = dict(
                    accepted_resume_seed['seeded_applied_pressure_by_surface'])
                current_total = history_totals_from_embedded_base_and_applied(
                    pairs, base_pressure, current_applied)
            else:
                pressure_at_first_job_lambda_on_start = absolute_target_pressures(
                    pairs, group_lambdas, start_lengths, original_l0, GAMMA)
                current_applied, current_total, _initial_clipped = applied_pressures_from_target_history(
                    pairs, pressure_at_first_job_lambda_on_start, base_pressure)
        current_applied = zero_inactive_applied(current_applied, pairs, active_groups)
        _sync_audit(work_dir, 'STAGE_START', pairs,
                    dict((p['surface'], 0.0) for p in pairs), current_applied,
                    inherited_control_lambdas, group_lambdas, base_pressure,
                    _cfg, initial_sync_budget)
        completed_seed = (
            accepted_resume_seed.get('accepted_applied_pressure_by_surface', {})
            if accepted_resume_seed is not None else {})
        current_applied, completed_initial_pressure_hold = \
            hold_equivalent_band_completed_applied_pressure(
                pairs, current_applied, completed_seed, controller_state)
        current_total = history_totals_from_embedded_base_and_applied(
            pairs, base_pressure, current_applied)
        seed_equivalent_start_lambda, seed_surface_start_lambda =         equivalent_lambdas_from_history_pressure(
                pairs, current_total, start_lengths, original_l0, GAMMA)
        first_sequential_lambda_alignment_pending = dict((group, True) for group in GROUPS)

        print('')
        print('V68 EMBEDDED-PBASE HISTORY + APPLIED INITIALIZATION')
        print('  L0 reference       : immutable original Job-3 L0')
        print('  Job-3new geometry  : stress-free remesh associated with remembered Pbase history')
        print('  lambda base        : inherited accepted command only; Pbase-equivalent is diagnostic')
        print('  V82 controller phase: ' + str(controller_state.get('phase')))
        print('  active controls     : ' + repr(active_groups))
        print('  first job lambda    : phase-planned command lambdas; failed trials resume without another increment')
        print('  first job pressure : nonnegative Papplied <= +{0:.8e} MPa at that sequential lambda'.format(initial_pressure))
        print('  history identity   : Phistory = Pbase_memory + Papplied; Abaqus receives Papplied only')
        print('  seed-equivalent lambda is diagnostic only and never changes control lambda')
        print('  negative BC        : forbidden; Papplied=max(0,Ptarget_history-Pbase_memory)')
        print('  later jobs         : phase-specific coupled/support progression; serial phases remesh after the configured accepted batch or target completion')
        print('  target completion  : no positive pressure deficit and existing length tolerance; no unloading, relaxation, or consecutive-pass rule')
        print('')
        for group in GROUPS:
            print('  lambda {0:<8s}: handoff={1:.8e}, Pbase-equivalent diagnostic={2:.8e}, used command={3:.8e}, seed-physical-equivalent={4:.8e}'.format(
                group, inherited_control_lambdas_raw[group],
                base_equivalent_start_lambda[group], inherited_control_lambdas[group],
                seed_equivalent_start_lambda[group]))

        with open(os.path.join(work_dir, 'V68_INITIAL_PRESSURE_ASSIGNMENT.json'), 'w') as f:
            json.dump({
                'format': 'V68_EMBEDDED_PBASE_HISTORY_INITIALIZATION_1',
                'base_input': os.path.abspath(base_path),
                'original_L0_by_set': original_l0,
                'job3new_initial_current_length_by_set': start_lengths,
                'inherited_control_lambda_raw': inherited_control_lambdas_raw,
                'pbase_equivalent_lambda_by_control_raw_at_remesh': base_equivalent_start_lambda,
                'embedded_complete_at_stage_start': embedded_complete_at_stage_start,
                'inherited_control_lambda': inherited_control_lambdas,
                'initial_positive_seed_ceiling_MPa': initial_pressure,
                'base_pressure_by_surface': base_pressure,
                'initial_applied_delta_pressure_by_surface': current_applied,
                'accepted_microstep_resume_pressure_seed_used': bool(
                    accepted_resume_seed is not None),
                'accepted_microstep_resume_pressure_seed': accepted_resume_seed,
                'initial_physical_total_pressure_by_surface': current_total,
                'equivalent_band_completed_initial_pressure_hold':
                    completed_initial_pressure_hold,
                'first_job_control_lambda': group_lambdas,
                'pressure_at_first_job_lambda_on_initial_geometry': pressure_at_first_job_lambda_on_start,
                'initial_geometry_seed_equivalent_lambda_by_control': seed_equivalent_start_lambda,
                'initial_geometry_seed_equivalent_lambda_by_surface': seed_surface_start_lambda,
                'fixed_base_pressure_by_surface': base_pressure,
                'target_lambda': RAMP_MAX,
            }, f, indent=2, sort_keys=True, ensure_ascii=True)

        invariant = {
            'format': 'V68_EMBEDDED_PBASE_HISTORY_INVARIANTS_1',
            'pressure_formula': 'V78 local AZ: each AZ_p_surface_XX uses its own mapped local L_XX/L0_XX; PEDI/TOP factor 1',
            'applied_formula': 'Papplied=max(0,Ptarget_history-Pbase_memory)',
            'history_formula': 'Phistory=Pbase_memory+Papplied; actual_Abaqus_load=Papplied',
            'first_job': 'stage0 targets the next lambda_increment grid point above inherited lambda; later remesh stages resume inherited lambda; Papplied=min(+seed,max(0,Ptarget_history-Pbase_memory))',
            'lambda_update': 'no seed-equivalent merge; V87 post-solve controller may promote each converged final-frame AZ equivalent lambda when command<equivalent<=1.1 and clamps accepted lambda to target; otherwise each control advances on its command grid',
            'target_completion_condition': 'at target lambda and not initialization job: pressure residual <= configured tolerance and relative length change <= configured tolerance',
            'target_pressure_update': 'RAW_REQUIRED_WITH_MONOTONIC_STAGE_ENDPOINT',
            'inherited_control_lambda_raw': inherited_control_lambdas_raw,
                'pbase_equivalent_lambda_by_control_raw_at_remesh': base_equivalent_start_lambda,
                'embedded_complete_at_stage_start': embedded_complete_at_stage_start,
                'inherited_control_lambda': inherited_control_lambdas,
            'negative_pressure_allowed': False,
            'embedded_Pbase_memory_used_for_increment': True,
            'original_L0_by_set': original_l0,
            'immutable_L0_by_set': original_l0,
            'immutable_l0_source': IMMUTABLE_L0_SOURCE_NAME,
            'immutable_l0_sha256': immutable_l0_hash,
            'job3new_current_length_by_set': start_lengths,
            'embedded_Pbase_memory_by_surface': base_pressure,
            'embedded_lambda_floor_is_fixed_within_stage': False,
            'pbase_equivalent_lambda_is_diagnostic_only': True,
            'command_lambda_source': 'ACCEPTED_INHERITED_COMMAND_OR_V87_CONVERGED_EQUIVALENT_LE_1.1_CLAMP_TARGET',
            'ignored_failed_base_length_metadata': ignored_failed_base_lengths,
        }
        with open(os.path.join(work_dir, 'V68_FEEDBACK_INVARIANTS.json'), 'w') as f:
            json.dump(invariant, f, indent=2, sort_keys=True, ensure_ascii=True)
        write_text(os.path.join(work_dir, 'V68_FEEDBACK_INVARIANTS.txt'), '\n'.join([
            'V68 EMBEDDED-PBASE HISTORY PRESSURE FEEDBACK',
            'Starting lambda is inherited from V48_HANDOFF.json and never reset by remeshing',
            'First job: positive pressure <= +{0:.8e} MPa'.format(initial_pressure),
            'Seed and Pbase-equivalent lambda are diagnostic; V87 post-solve converged AZ equivalent through 1.1 may become accepted lambda clamped to target',
            'Stage 0 first job targets the next lambda_increment grid point strictly above inherited lambda',
            'Later remesh first job resumes failed parent lambda without an extra increment',
            'The first sequential lambda is held for direct RAW correction until existing pressure/length conditions pass',
            'Every successful job below target advances lambda without blending',
            'At target lambda, keep or increase Papplied until no positive pressure deficit remains and the length condition passes',
            'No under-relaxation and no consecutive-pass rule are introduced',
            'Solved length is used immediately to calculate the raw required pressure; the same-stage endpoint cannot decrease',
            'If target lambda pressure is below 0.1 MPa, apply that smaller positive pressure',
            'Abaqus receives only nonnegative Papplied; embedded Pbase is history metadata' ,
            'Phistory=Pbase_memory+Papplied; Pbase-equivalent lambda is diagnostic only' ,
            'Every Abaqus controlled pressure value must be >= 0',
            '',
        ]))

        iter_log = os.path.join(work_dir, 'V68_iteration_log.csv')
        cell_log = os.path.join(work_dir, 'V68_cell_log.csv')
        with open(iter_log, 'w') as f:
            f.write('iter,job,solved,max_pressure_residual,max_length_change,target_lambda_job_solved,initialization_job,target_condition_pass\n')
        with open(cell_log, 'w') as f:
            f.write('iter,group,pressure_surface,length_set,lambda,P_ref,P_base_memory_at_remesh,P_applied,P_history_total,L0,L,L_over_L0,P_target_history,P_target_applied,P_next_history,P_next_applied,PA_residual,rel_dS,ordering\n')

        last_job = None
        for it in range(1, stage_max_iter + 1):
            # Case-neutral runtime name.  The package never infers MT/WT (or any
            # other model class) from the INP heading; the containing folder is
            # the user's case identity and its local Job-3.inp is authoritative.
            job = 'J3AZP_CASE_RB68_iter_{0:03d}'.format(it)
            inp_name = job + '.inp'
            odb_name = job + '.odb'
            measure_csv = 'V68_measures_iter_{0:03d}.csv'.format(it)
            initialization_job = (it == 1)

            for surface, value in current_applied.items():
                if float(value) < -1.0e-14:
                    raise RuntimeError('Negative pressure BC is forbidden: {0}={1}'.format(surface, value))

            print('')
            print('=' * 60)
            print('V82 PHASED SERIAL LOCAL-AZ PRESSURE ITERATION {0}/{1}'.format(it, stage_max_iter))
            print('Initialization positive seed job? ' + str(initialization_job))
            print('Pressure representation: remembered embedded Pbase history + nonnegative Abaqus delta only')
            print('History identity: Phistory = Pbase_memory + Papplied; actual *Dsload = Papplied')
            print('Independent control lambdas currently used:')
            for group in GROUPS:
                print('  {0:<8s}: {1:.8e}'.format(group, group_lambdas[group]))
            print('Embedded Pbase history tied to the stage-start remesh geometry (not an Abaqus load):')
            group_pressure_rows(pairs, base_pressure)
            print('Actual Abaqus applied delta pressure in this job:')
            group_pressure_rows(pairs, current_applied)
            print('Cumulative pressure-history value used for lambda bookkeeping: Pbase_memory + Papplied:')
            group_pressure_rows(pairs, current_total)
            print('=' * 60)

            state = {
                'format': 'V68_EMBEDDED_PBASE_HISTORY_STATE_1',
                'sync_reference_input_sha256': hashlib.sha256(base_text if isinstance(base_text, bytes) else base_text.encode('utf-8')).hexdigest(),
                'job': job,
                'iteration': it,
                'p_ref_by_surface': dict((pair['surface'], abs(pair['p_ref'])) for pair in pairs),
                'base_pressure_by_surface': base_pressure,
                'physical_total_by_surface': current_total,
                'applied_pressure_by_surface': current_applied,
                'group_lambda': group_lambdas,
                'inherited_control_lambda_floor': inherited_control_lambdas,
                'target_lambda': RAMP_MAX,
                'original_L0_by_set': original_l0,
                'immutable_L0_by_set': original_l0,
                'immutable_l0_source': IMMUTABLE_L0_SOURCE_NAME,
                'immutable_l0_sha256': immutable_l0_hash,
                'feedback_reference_policy': FEEDBACK_REFERENCE_POLICY,
                'job3new_role': JOB3NEW_ROLE,
                'job3new_initial_current_length_by_set': start_lengths,
                'job3new_length_used_as_reference': False,
                'base_length_by_set': handoff.get('base_length_by_set', {}),
                'surface_group': dict((pair['surface'], pair['group']) for pair in pairs),
                'surface_family': dict((pair['surface'], pair.get('family', pair['group'])) for pair in pairs),
                'surface_length_set': dict((pair['surface'], pair['length_set']) for pair in pairs),
                'initialization_job': initialization_job,
                'first_sequential_lambda_alignment_pending': first_sequential_lambda_alignment_pending,
                'nonnegative_applied_pressure_only': True,
                'embedded_Pbase_memory_used_for_increment': True,
                'target_instance': handoff.get('target_instance'),
                'v82_controller_state': controller_state,
                'v82_active_groups': active_groups,
            }
            for name in ['V60_STATE_{0}.json'.format(job), 'V48_STATE_{0}.json'.format(job)]:
                with open(os.path.join(work_dir, name), 'w') as f:
                    json.dump(state, f, indent=2, sort_keys=True, ensure_ascii=True)
            for name in ['V60_CURRENT_STATE.json', 'V48_CURRENT_STATE.json', 'V68_CURRENT_STATE.json']:
                with open(os.path.join(work_dir, name), 'w') as f:
                    json.dump(state, f, indent=2, sort_keys=True, ensure_ascii=True)
            # This immutable pretrial record survives overshoot-status rewriting and
            # lets the master recover the most recent accepted in-stage microstep.
            # It contains the planned trial metadata, never a failed result.
            pretrial_state_path = os.path.join(
                work_dir, 'V85_PRETRIAL_STATE_{0}.json'.format(job))
            with open(pretrial_state_path, 'w') as f:
                json.dump(state, f, indent=2, sort_keys=True, ensure_ascii=True)

            text = replace_pressure_lines(base_text, current_applied)
            local_postyield_mode = str(_cfg.get(
                'postyield_material_mode', '')).strip().upper() == \
                'LOCAL_LINEAR_ELASTIC_AFTER_PEEQ_ONSET'
            postyield_material_applied = (
                bool(controller_state.get('local_postyield_applied_groups', []))
                if local_postyield_mode else
                bool(controller_state.get('global_postyield_transition_requested')))
            postyield_increment_limit_active = bool(
                POSTYIELD_SOLVER_MAX_INCREMENTS > 0 and
                postyield_material_applied and
                (controller_state.get('phase') in (PHASE_SERIAL_ALL, PHASE_SUPPORT) or
                 (local_postyield_mode and controller_state.get('phase') == PHASE_SERIAL_PRE)))
            if postyield_increment_limit_active:
                text = limit_step_max_increments(
                    text, POSTYIELD_SOLVER_MAX_INCREMENTS)
                write_text(os.path.join(
                    work_dir, 'V100_POSTYIELD_STEP_INCREMENT_LIMIT.json'),
                    json.dumps({
                        'format': 'V100_POSTYIELD_STEP_INCREMENT_LIMIT_1',
                        'job': job,
                        'phase': controller_state.get('phase'),
                        'maximum_solver_increments':
                            POSTYIELD_SOLVER_MAX_INCREMENTS,
                        'equations_or_loads_changed': False,
                        'purpose': (
                            'RETURN_CUTBACK_FAILURE_EARLIER_TO_EXISTING_'
                            'LAST_CONVERGED_SAFE_FRAME_REMESH_POLICY'),
                    }, indent=2, sort_keys=True) + '\n')
                print('Post-yield solver maximum increments: %d' %
                      POSTYIELD_SOLVER_MAX_INCREMENTS)
            if RUNTIME_LOAD_DIRECTION_AUDIT:
                audit_generated_job_input(job, text, base_text, job3_text, pairs, current_applied, work_dir)
            if pre_step_model_signature(text) != base_model_signature:
                raise RuntimeError('V68 attempted to modify model definitions before *Step')
            # The inherited signature check above remains strict. Only tagged,
            # separately verified solver-side support blocks may be added below.
            completion_audit = dict(controller_state.get(
                'synchronized_az_completion_audit', {}) or {})
            accepted_equivalent = dict(completion_audit.get(
                'explicit_equivalent_lambda_by_region', {}) or {})
            text, outer_x_audit = COMMON.outer_x_hold_input(
                text, current_applied, _cfg,
                equivalent_lambda_by_region=accepted_equivalent)
            write_text(os.path.join(work_dir, 'OXH_INPUT_' + job + '.json'),
                       json.dumps(outer_x_audit, indent=2, sort_keys=True) + '\n')
            if outer_x_audit.get('nodes'):
                print('Outer AZ fixed X / relative Y: groups=%s nodes=%d; no OXH Y ground' %
                      (','.join(outer_x_audit['selected_groups']), len(outer_x_audit['nodes'])))
            print('Controlled pressure path in this job:')
            print('  normal Step RAMP: 0 -> nonnegative applied delta pressure at step end')
            for pair in pairs:
                print('  {0:<26s}: final applied delta pressure={1:.8e}'.format(
                    pair['surface'], current_applied[pair['surface']]))
            text = COMMON.apply_line_search_controls(text, _cfg)
            text = COMMON.gui_compatible_input(text)
            write_text(os.path.join(work_dir, inp_name), text)

            if REMOVE_OLD_LOCK_FILES:
                lck = os.path.join(work_dir, job + '.lck')
                if os.path.exists(lck):
                    os.remove(lck)
            cmd = '{0} job={1} input={2} interactive cpus={3}'.format(
                ABAQUS_CMD, job, inp_name, ABAQUS_CPUS)
            if int(ABAQUS_GPUS) > 0:
                cmd += ' gpus={0}'.format(int(ABAQUS_GPUS))
            cmd += ' mp_mode={0}'.format(ABAQUS_MP_MODE)
            run_abaqus_job(cmd, cwd=work_dir, job=job)
            if SHOW_STA_TAIL:
                sta_tail = tail(os.path.join(work_dir, job + '.sta'), 30)
                if sta_tail:
                    print(sta_tail)
            if os.path.isfile(os.path.join(work_dir, odb_name)):
                # Also guard converged frames of a failed solver before any
                # inherited safe-frame recovery can adopt them.
                outer_x_result = COMMON.outer_x_hold_odb_audit(
                    os.path.join(work_dir, odb_name), outer_x_audit, _cfg)
                write_text(os.path.join(work_dir, 'OXH_ODB_' + job + '.json'),
                           json.dumps(outer_x_result, indent=2, sort_keys=True) + '\n')
                if outer_x_result['status'] == 'FAIL':
                    raise RuntimeError('Outer-X/Y support verification failed; result not accepted: ' + job)
            if not job_success(work_dir, job):
                print_failure(work_dir, job)
                if controller_state.get('phase') in (PHASE_SERIAL_PRE, PHASE_SERIAL_ALL):
                    failure_lines = [
                        'V83 rejected this SERIAL trial because the incremental analysis failed.',
                        'Failed job: ' + job,
                        'The failed input contains only nonnegative applied delta pressure values.',
                        'SERIAL policy: do not promote failed Papplied into Pbase, do not remesh failed geometry, and do not commit failed PEEQ/thickness/lambda.',
                        'The full-auto master will reuse the exact accepted serial-start input/handoff, reduce the serial lambda increment, and run a fresh 0-to-positive-Papplied ramp for the same active AZ.',
                    ]
                else:
                    failure_lines = [
                        'V68 stopped this stage because the embedded-Pbase incremental analysis failed.',
                        'Failed job: ' + job,
                        'The failed input contains only nonnegative applied delta pressure values.',
                        'The full-auto master will set new Pbase_memory=old Pbase_memory+factor*Papplied, remesh, preserve lambda, and reevaluate the embedded lambda once on the new remesh geometry.'.format(initial_pressure),
                    ]
                write_text(os.path.join(work_dir, 'V68_STOPPED_AT_FAILURE.txt'), '\n'.join(failure_lines) + '\n')
                write_text(os.path.join(work_dir, 'V60_STOPPED_AT_FAILURE.txt'), '\n'.join(failure_lines) + '\n')
                write_stage_status(root, {
                    'status': 'failed',
                    'work_dir': os.path.abspath(work_dir),
                    'failed_job': job,
                    'failed_input': os.path.abspath(os.path.join(work_dir, inp_name)),
                    'failed_odb': os.path.abspath(os.path.join(work_dir, odb_name)),
                    'current_state': os.path.abspath(os.path.join(work_dir, 'V68_CURRENT_STATE.json')),
                    'pretrial_state': os.path.abspath(pretrial_state_path),
                })
                print('\n'.join(failure_lines))
                return 2

            ext_cmd = '{0} python {1} {2} measure_sets.txt {3}'.format(
                ABAQUS_CMD, EXTRACTOR + ' extract60', odb_name, measure_csv)
            if QUIET_EXTRACTION:
                ext_cmd += ' > V68_measure_iter_{0:03d}.log 2>&1'.format(it)
            rc = run_command(ext_cmd, cwd=work_dir)
            if rc != 0:
                raise RuntimeError('Length extraction failed for ' + job)
            measures = read_measure_csv(os.path.join(work_dir, measure_csv))
            lengths = dict((set_name, measures[set_name]['last']) for set_name in length_sets)

            probe_json_name = 'V82_PROBE_{0}.json'.format(job)
            probe_json_path = os.path.join(work_dir, probe_json_name)
            frame_selection_path = os.path.join(work_dir, 'V82_FRAME_SELECTION.json')
            probe_cmd = '{0} python {1} {2} {3} {4} {5} {6}'.format(
                ABAQUS_CMD, V82_PROBE + ' probe', job, inp_name,
                'V60_STATE_{0}.json'.format(job), probe_json_name, CONFIG_JSON)
            probe_rc = run_abaqus_artifact_command(
                probe_cmd, cwd=work_dir,
                artifact_paths=[probe_json_path, frame_selection_path])
            if probe_rc != 0:
                raise RuntimeError('V82 ODB plastic/overshoot probe failed for {0}; return code={1}'.format(job, probe_rc))
            # Some Abaqus Python launchers can return zero even when the child script
            # printed a traceback. The required output file is therefore the
            # authoritative success criterion.
            if not os.path.isfile(probe_json_path):
                raise RuntimeError(
                    'V82 probe returned zero but did not create required JSON: {0}. '
                    'Check that v60_report_core.py and v77_group_policy.py are present '
                    'in the stage work folder.'.format(probe_json_path))
            with open(probe_json_path, 'r') as f:
                v82_probe = json.load(f)
            if controller_state.get('phase') == PHASE_COUPLED:
                any_new_plastic = any(bool(row.get('plastic_started_after')) for row in v82_probe.get('final_plastic_by_region', {}).values())
                if not any_new_plastic and not COMMON.strict_equivalent_lambda_acceptance(_cfg):
                    v82_probe['overshoot_detected'] = False

            # First-job equivalent lambda is retained only as a diagnostic.
            # It must not merge into or jump the sequential control lambda.
            if initialization_job:
                solved_equivalent_lambda, solved_surface_lambda = \
                    equivalent_lambdas_from_history_pressure(
                        pairs, current_total, lengths, original_l0, GAMMA)
                print('First-job equivalent lambda diagnostic (NO CONTROL MERGE):')
                for group in GROUPS:
                    print('  {0:<8s}: control={1:.8e}, diagnostic-equivalent={2:.8e}'.format(
                        group, group_lambdas[group], solved_equivalent_lambda[group]))
                with open(os.path.join(work_dir, 'V77_INITIAL_JOB_LAMBDA_DIAGNOSTIC.json'), 'w') as f:
                    json.dump({
                        'source_job': job,
                        'stage_index': stage_index,
                        'inherited_control_lambda_raw': inherited_control_lambdas_raw,
                        'pbase_equivalent_lambda_by_control_raw_at_remesh': base_equivalent_start_lambda,
                        'inherited_control_lambda': inherited_control_lambdas,
                        'first_job_control_lambda': group_lambdas,
                        'base_pressure_by_surface': base_pressure,
                        'applied_delta_pressure_by_surface': current_applied,
                        'history_total_pressure_by_surface': current_total,
                        'solved_length_by_set': lengths,
                        'diagnostic_equivalent_lambda_by_control': solved_equivalent_lambda,
                        'diagnostic_equivalent_lambda_by_surface': solved_surface_lambda,
                        'control_rule': 'DIAGNOSTIC_ONLY_NO_MERGE_NO_LAMBDA_JUMP',
                        'target_lambda': RAMP_MAX,
                    }, f, indent=2, sort_keys=True, ensure_ascii=True)

            # Mismatch for the just-solved job. At target lambda these values are
            # mandatory convergence criteria, not diagnostic-only values.
            target_total = absolute_target_pressures(
                pairs, group_lambdas, lengths, original_l0, GAMMA)
            target_applied, target_physical, target_clipped =             applied_pressures_from_target_history(
                    pairs, target_total, base_pressure)
            max_pa_by_group = dict((group, 0.0) for group in GROUPS)
            dl_by_group = dict((group, 0.0) for group in GROUPS)
            for pair in pairs:
                surface = pair['surface']
                group = pair['group']
                residual = max(0.0, target_applied[surface] - current_applied[surface]) / max(abs(pair['p_ref']), 1.0e-30)
                if residual > max_pa_by_group[group]:
                    max_pa_by_group[group] = residual
                L = lengths[pair['length_set']]
                Lprev = float(case_get(prev_lengths, pair['length_set']))
                dl = abs(L - Lprev) / max(abs(Lprev), 1.0e-30)
                if dl > dl_by_group[group]:
                    dl_by_group[group] = dl

            advisory_stable = {}
            completed_groups = COMMON.individual_completed_groups(controller_state, _cfg)
            for group in GROUPS:
                advisory_stable[group] = (
                    (group in completed_groups or max_pa_by_group[group] <= TOL_PRESSURE) and
                    dl_by_group[group] <= TOL_LENGTH)

            all_current_conditions_pass = all(
                advisory_stable[group] for group in GROUPS)
            at_target_lambda = all(
                group_lambdas[group] >= RAMP_MAX - 1.0e-12 for group in GROUPS)

            applied_pressure_by_group = dict((group, 0.0) for group in GROUPS)
            for pair in pairs:
                group = pair['group']
                applied_pressure_by_group[group] = max(
                    float(applied_pressure_by_group.get(group, 0.0)),
                    float(current_applied[pair['surface']]))
            controller_after, accepted_lambdas, controlled_remesh, transition_reason = after_success(
                controller_state, group_lambdas, v82_probe, _cfg,
                stable_by_group=advisory_stable,
                applied_pressure_by_group=applied_pressure_by_group)
            sync_overshoot_groups, sync_overshoot_upper, sync_equivalents = \
                _sync_completion_overshoot(controller_after)
            if sync_overshoot_groups:
                # Do not release an outer-node support to recover overshoot.
                # Reject the complete converged trial and let the master retry
                # from the unchanged accepted stage start with a smaller step.
                v82_probe['overshoot_detected'] = True
                v82_probe['synchronized_passive_overshoot_detected'] = True
                v82_probe['synchronized_overshoot_groups'] = list(
                    sync_overshoot_groups)
                v82_probe['synchronized_overshoot_effective_upper_limit'] = \
                    sync_overshoot_upper
                v82_probe['synchronized_equivalent_lambda_by_region'] = dict(
                    sync_equivalents)
                v82_probe['overshoot_rejection_scope'] = \
                    'ALL_SYNCHRONIZED_AZ_GROUPS_INCLUDING_PASSIVE_RESPONSE'
                v82_probe['overshoot_support_release'] = False
            sync_accepted_state = _sync_save_accepted(
                work_dir, state, accepted_lambdas, controller_after, v82_probe, _cfg, lengths)
            batch_active = controller_after.get('serial_batch_last_active_group')
            batch_count = int(controller_after.get('serial_batch_last_success_count', 0))
            batch_required = int(controller_after.get(
                'serial_batch_last_required_successes',
                controller_cfg.get('serial_successes_before_remesh', 1)))
            batch_triggered = bool(controller_after.get('serial_batch_last_remesh_triggered', False))
            batch_next = controller_after.get('serial_batch_last_next_group')
            batch_plastic_ready = bool(controller_after.get(
                'serial_batch_last_plastic_progress_ready', True))
            batch_missing_plastic = list(controller_after.get(
                'serial_batch_last_missing_plastic_progress_groups', []) or [])
            batch_plastic_required = list(controller_after.get(
                'serial_batch_last_plastic_progress_required_groups', []) or [])
            batch_zero_pressure_exempt = list(controller_after.get(
                'serial_batch_last_zero_applied_pressure_exempt_groups', []) or [])
            batch_all_zero_pressure_exempt = bool(controller_after.get(
                'serial_batch_last_all_unfinished_zero_pressure_exempt', False))
            batch_preyield_zero_peeq = list(controller_after.get(
                'serial_batch_last_preyield_zero_peeq_groups', []) or [])
            batch_preyield_continue = bool(controller_after.get(
                'serial_batch_last_preyield_continue_without_remesh', False))
            batch_target_complete_peeq_exempt = list(controller_after.get(
                'serial_batch_last_target_complete_peeq_exempt_groups', []) or [])
            batch_applied_pressure = dict(controller_after.get(
                'serial_batch_last_applied_pressure_by_region', {}) or {})
            serial_continue_reasons = SERIAL_IN_STAGE_REPLAN_REASONS
            batch_audit = {
                'serial_batch_active_group': batch_active,
                'serial_batch_success_count': batch_count,
                'serial_batch_required_successes': batch_required,
                'serial_batch_remesh_triggered': batch_triggered,
                'serial_batch_same_az_continues': bool(
                    transition_reason in serial_continue_reasons),
                'serial_batch_next_group': batch_next,
                'serial_batch_plastic_progress_ready': batch_plastic_ready,
                'serial_batch_missing_plastic_progress_groups': batch_missing_plastic,
                'serial_batch_plastic_progress_required_groups': batch_plastic_required,
                'serial_batch_zero_applied_pressure_exempt_groups': batch_zero_pressure_exempt,
                'serial_batch_all_unfinished_zero_pressure_exempt': batch_all_zero_pressure_exempt,
                'serial_batch_preyield_zero_peeq_groups': batch_preyield_zero_peeq,
                'serial_batch_preyield_continue_without_remesh': batch_preyield_continue,
                'serial_batch_target_complete_peeq_exempt_groups': batch_target_complete_peeq_exempt,
                'serial_batch_applied_pressure_by_region': batch_applied_pressure,
                'parallel_peeq_localization_active': bool(controller_after.get(
                    'parallel_peeq_localization_active', False)),
                'parallel_peeq_localization_group': controller_after.get(
                    'parallel_peeq_localization_group'),
                'parallel_peeq_localization_reason': controller_after.get(
                    'parallel_peeq_localization_reason'),
                'parallel_peeq_localization_trigger_success_count': int(
                    controller_after.get(
                        'parallel_peeq_localization_trigger_success_count', 0)),
                'parallel_peeq_localization_trigger_missing_groups': list(
                    controller_after.get(
                        'parallel_peeq_localization_trigger_missing_groups', []) or []),
            }
            if batch_active:
                with open(os.path.join(work_dir, 'V84_SERIAL_BATCH_{0}.json'.format(job)), 'w') as f:
                    json.dump(batch_audit, f, indent=2, sort_keys=True, ensure_ascii=True)
            if (controller_state.get('phase') in (PHASE_SERIAL_PRE, PHASE_SERIAL_ALL) and
                    bool(v82_probe.get('overshoot_detected', False))):
                # V83: a serial overshoot is a rejected trial, not a remesh handoff.
                # Save diagnostics only.  The master will reuse the exact stage-start
                # input/handoff and reduce the serial lambda increment.
                rejected_state = dict(state)
                rejected_state['group_lambda'] = dict(handoff.get('group_lambda', {}))
                rejected_state['v82_controller_state'] = controller_after
                rejected_state['v82_probe'] = v82_probe
                rejected_state['v82_transition_reason'] = 'SERIAL_OVERSHOOT_REJECT_WHOLE_TRIAL'
                rejected_state['v83_failed_trial_committed'] = False
                for name in ['V60_STATE_{0}.json'.format(job), 'V48_STATE_{0}.json'.format(job),
                             'V60_CURRENT_STATE.json', 'V48_CURRENT_STATE.json', 'V68_CURRENT_STATE.json']:
                    with open(os.path.join(work_dir, name), 'w') as f:
                        json.dump(rejected_state, f, indent=2, sort_keys=True, ensure_ascii=True)
                write_stage_status(root, {
                    'status': 'serial_trial_rejected',
                    'work_dir': os.path.abspath(work_dir),
                    'failed_job': job,
                    'failed_input': os.path.abspath(os.path.join(work_dir, inp_name)),
                    'failed_odb': os.path.abspath(os.path.join(work_dir, odb_name)),
                    'current_state': os.path.abspath(os.path.join(work_dir, 'V60_CURRENT_STATE.json')),
                    'pretrial_state': os.path.abspath(pretrial_state_path),
                    'v82_phase_after': controller_after.get('phase'),
                    'v82_transition_reason': 'SERIAL_OVERSHOOT_REJECT_WHOLE_TRIAL',
                    'v82_selected_frame': v82_probe.get('selected_safe_frame_index'),
                    'v82_overshoot_detected': True,
                    'v83_no_remesh': True,
                    'v83_no_Pbase_promotion': True,
                    'v83_no_PEEQ_commit': True,
                    'v83_no_thickness_update': True,
                    'v83_no_lambda_commit': True,
                })
                print('V83 rejected serial overshoot trial; no remesh or state commit.')
                print('  same active AZ will retry from the accepted stage start.')
                return 4
            if controlled_remesh:
                accepted_state = dict(state)
                accepted_state['group_lambda'] = accepted_lambdas
                accepted_state['v82_controller_state'] = controller_after
                accepted_state['v82_probe'] = v82_probe
                accepted_state['v82_transition_reason'] = transition_reason
                for name in ['V60_STATE_{0}.json'.format(job), 'V48_STATE_{0}.json'.format(job),
                             'V60_CURRENT_STATE.json', 'V48_CURRENT_STATE.json', 'V68_CURRENT_STATE.json']:
                    with open(os.path.join(work_dir, name), 'w') as f:
                        json.dump(accepted_state, f, indent=2, sort_keys=True, ensure_ascii=True)
                write_stage_status(root, {
                    'status': 'controlled_remesh',
                    'work_dir': os.path.abspath(work_dir),
                    'failed_job': job,
                    'failed_input': os.path.abspath(os.path.join(work_dir, inp_name)),
                    'failed_odb': os.path.abspath(os.path.join(work_dir, odb_name)),
                    'current_state': os.path.abspath(os.path.join(work_dir, 'V60_CURRENT_STATE.json')),
                    'v82_phase_after': controller_after.get('phase'),
                    'v82_transition_reason': transition_reason,
                    'v82_selected_frame': v82_probe.get('selected_safe_frame_index'),
                    'v82_overshoot_detected': v82_probe.get('overshoot_detected'),
                    'serial_batch_active_group': batch_active,
                    'serial_batch_success_count': batch_count,
                    'serial_batch_required_successes': batch_required,
                    'serial_batch_remesh_triggered': batch_triggered,
                    'serial_batch_same_az_continues': False,
                    'serial_batch_next_group': batch_next,
                    'serial_batch_plastic_progress_ready': batch_plastic_ready,
                    'serial_batch_missing_plastic_progress_groups': batch_missing_plastic,
                    'serial_batch_plastic_progress_required_groups': batch_plastic_required,
                    'serial_batch_zero_applied_pressure_exempt_groups': batch_zero_pressure_exempt,
                    'serial_batch_all_unfinished_zero_pressure_exempt': batch_all_zero_pressure_exempt,
                    'serial_batch_target_complete_peeq_exempt_groups': batch_target_complete_peeq_exempt,
                    'serial_batch_applied_pressure_by_region': batch_applied_pressure,
                })
                print('V82 controlled remesh requested: ' + str(transition_reason))
                print('  next phase: ' + str(controller_after.get('phase')))
                print('  selected safe frame: ' + str(v82_probe.get('selected_safe_frame_index')))
                if batch_triggered:
                    print('V84 SERIAL BATCH COMPLETE')
                    print('  active AZ                 : ' + str(batch_active))
                    print('  consecutive successes     : {0} / {1}'.format(batch_count, batch_required))
                    print('  controlled remesh         : True')
                    print('  next round-robin AZ       : ' + str(batch_next))
                return 3

            controller_state = controller_after
            # after_success can promote a converged physical equivalent-band AZ to
            # bookkeeping target lambda=1.0 without requesting an immediate
            # remesh.  Commit that accepted result before planning the next trial;
            # retaining the pre-promotion command here created a contradictory
            # complete=True/lambda<1 state.
            group_lambdas = dict(accepted_lambdas)
            if transition_reason in serial_continue_reasons:
                print('V84 SERIAL BATCH PROGRESS')
                print('  active AZ                 : ' + str(batch_active))
                print('  accepted command lambda   : {0:.8f}'.format(float(group_lambdas.get(batch_active, 0.0))))
                print('  accepted microstep        : {0:.8f}'.format(float(
                    (controller_after.get('serial_increment_by_region', {}) or {}).get(batch_active, 0.0))))
                print('  consecutive successes     : {0} / {1}'.format(batch_count, batch_required))
                print('  remesh now?               : False')
                print('  next active AZ            : ' + str(batch_active))
                if not batch_plastic_ready:
                    print('  waiting for local plastic : ' + ','.join(batch_missing_plastic))
            target_condition_pass = False
            if controller_state.get('phase') == PHASE_COMPLETE:
                target_condition_pass = (
                    not _sync_enabled(_cfg) or
                    bool(controller_state.get('sync_collective_complete', False)))
            elif controller_state.get('phase') == PHASE_COUPLED:
                target_condition_pass = (
                    at_target_lambda and not initialization_job and
                    all_current_conditions_pass)
                if _sync_enabled(_cfg):
                    target_condition_pass = target_condition_pass and bool(
                        controller_state.get('sync_collective_complete', False))
            target_job_solved = target_condition_pass

            next_lambda = dict(group_lambdas)
            if controller_state.get('phase') == PHASE_COUPLED:
                next_lambda = advance_lambdas_by_stability(
                    group_lambdas, advisory_stable, RAMP_STEP, RAMP_MAX)
            elif controller_state.get('phase') == PHASE_SUPPORT:
                for group in controller_cfg['support_groups']:
                    if advisory_stable.get(group, False):
                        next_lambda[group] = min(RAMP_MAX, group_lambdas[group] + controller_cfg['support_increment'])
            elif (controller_state.get('phase') in (PHASE_SERIAL_PRE, PHASE_SERIAL_ALL) and
                  transition_reason in serial_continue_reasons):
                # A successful in-batch serial microstep stays in this stage, so the
                # next same-AZ trial must be planned here.  Without this re-plan the
                # accepted lambda is solved repeatedly, trial_active_group remains
                # empty, and after_success can count a synthetic None region.
                next_lambda, controller_state, planned_active, planned_increment = \
                    plan_stage_trial_lambdas(group_lambdas, controller_state, _cfg)
                if planned_active is None:
                    raise RuntimeError(
                        'Serial continuation has no unfinished active AZ. '
                        'The controller must complete or request the explicit '
                        'target-elastic exemption transition before replanning.')
                advanced_controls = trial_advanced_groups(
                    controller_state, _cfg)
                balanced_peer_catchup = bool(
                    controller_cfg.get('balanced_postplastic_loading') and
                    advanced_controls and
                    planned_active not in advanced_controls)
                balanced_active_rotation = bool(
                    controller_cfg.get('balanced_postplastic_loading') and
                    planned_active != batch_active and
                    planned_active in advanced_controls)
                if (planned_active != batch_active and
                        not balanced_active_rotation and
                        not balanced_peer_catchup):
                    raise RuntimeError(
                        'Serial batch continuation changed or lost the active AZ: '
                        'accepted={0!r}, planned={1!r}'.format(batch_active, planned_active))
                if (float(next_lambda.get(planned_active, 0.0)) <=
                        float(group_lambdas.get(planned_active, 0.0)) and
                        not balanced_peer_catchup and not _sync_enabled(_cfg)):
                    raise RuntimeError(
                        'Serial batch continuation did not increase command lambda for {0}: '
                        '{1:.16e} -> {2:.16e}'.format(
                            planned_active,
                            float(group_lambdas.get(planned_active, 0.0)),
                            float(next_lambda.get(planned_active, 0.0))))
                active_groups = active_groups_for_phase(controller_state, _cfg)
                print('V84 SERIAL NEXT MICROSTEP PLANNED')
                print('  active AZ                 : ' + str(planned_active))
                print('  next command lambda       : {0:.8f}'.format(float(next_lambda[planned_active])))
                print('  planned microstep         : {0:.8f}'.format(float(planned_increment)))
                if balanced_active_rotation:
                    print('  V88 balance action        : rotate bookkeeping active to lagging AZ')
                    print('  previous bookkeeping AZ   : ' + str(batch_active))
                if balanced_peer_catchup:
                    print('  V88 balance action        : lagging peers catch up; bookkeeping AZ held')
                if balanced_active_rotation or balanced_peer_catchup:
                    print('  advanced balanced controls: ' + ','.join(
                        advanced_controls))
            next_lambda = COMMON.sync_lambdas(
                group_lambdas, next_lambda, _cfg, advisory_stable,
                completed_groups=COMMON.individual_completed_groups(controller_state, _cfg))
            sync_coefficients = absolute_target_pressures(
                pairs, dict((g, 1.0) for g in GROUPS), lengths, original_l0, GAMMA)
            next_lambda, sync_budget = _sync_pressure_command_budget(
                pairs, group_lambdas, next_lambda, sync_coefficients,
                base_pressure, _cfg)
            _sync_record_trial(controller_state, group_lambdas, next_lambda, _cfg)
            for group in GROUPS:
                if advisory_stable[group]:
                    first_sequential_lambda_alignment_pending[group] = False

            next_target_total = absolute_target_pressures(
                pairs, next_lambda, lengths, original_l0, GAMMA)
            required_next_applied, required_next_total, next_clipped = applied_pressures_from_target_history(
                pairs, next_target_total, base_pressure)
            required_next_applied, completed_next_pressure_hold = \
                hold_equivalent_band_completed_applied_pressure(
                    pairs, required_next_applied, current_applied,
                    controller_state)
            required_next_applied = zero_inactive_applied(
                required_next_applied, pairs, active_groups_for_phase(controller_state, _cfg))
            next_applied, positive_deficit = monotonic_stage_applied_pressures(
                pairs, current_applied, required_next_applied)
            next_applied = zero_inactive_applied(
                next_applied, pairs, active_groups_for_phase(controller_state, _cfg))
            next_total = history_totals_from_embedded_base_and_applied(
                pairs, base_pressure, next_applied)
            _sync_audit(work_dir, job, pairs, current_applied, next_applied,
                        group_lambdas, next_lambda, base_pressure, _cfg, sync_budget)
            if at_target_lambda:
                feedback_label = 'RAW REQUIRED / INDEPENDENT LOCAL TARGET HOLD'
            else:
                feedback_label = 'RAW REQUIRED / INDEPENDENT LOCAL HOLD-OR-NEXT-GRID'
            negative = [(surface, value) for surface, value in next_applied.items() if value < -1.0e-14]
            if negative:
                raise RuntimeError('V77 internal error: negative next pressure ' + str(negative))

            max_pa = max(max_pa_by_group.values())
            max_dl = max(dl_by_group.values())

            print('Feedback update after this solved job:')
            print('  current-lambda required Papplied=max(0,Ptarget_history-Pbase_memory):')
            group_pressure_rows(pairs, target_applied)
            print('Independent control-lambda progression:')
            for group in GROUPS:
                print('  {0:<8s}: lambda {1:.6f} -> {2:.6f}, condition_pass={3}, R_P={4:.3e}, rel_dL={5:.3e}'.format(
                    group, group_lambdas[group], next_lambda[group], advisory_stable[group],
                    max_pa_by_group[group], dl_by_group[group]))
            print('Next pressure mode: ' + feedback_label)
            if completed_next_pressure_hold:
                print('Equivalent-band completed pressure hold: ' + str(
                    completed_next_pressure_hold))
            group_pressure_rows(pairs, next_applied)
            print('Independent alignment pending by control: ' + str(first_sequential_lambda_alignment_pending))
            print('Target completion condition passed this job? ' + str(target_condition_pass))
            print('Successful target-lambda job completed? ' + str(target_job_solved))

            with open(iter_log, 'a') as f:
                f.write('{0},{1},True,{2:.16e},{3:.16e},{4},{5},{6}\n'.format(
                    it, job, max_pa, max_dl, target_job_solved, initialization_job,
                    target_condition_pass))
            with open(cell_log, 'a') as f:
                for pair in pairs:
                    surface = pair['surface']
                    group = pair['group']
                    set_name = pair['length_set']
                    L0 = float(case_get(original_l0, set_name))
                    L = lengths[set_name]
                    Lprev = float(case_get(prev_lengths, set_name))
                    dl = abs(L - Lprev) / max(abs(Lprev), 1.0e-30)
                    residual = max(0.0, target_applied[surface] - current_applied[surface]) / max(abs(pair['p_ref']), 1.0e-30)
                    f.write('{0},{1},{2},{3},{4:.16e},{5:.16e},{6:.16e},{7:.16e},{8:.16e},{9:.16e},{10:.16e},{11:.16e},{12:.16e},{13:.16e},{14:.16e},{15:.16e},{16:.16e},{17:.16e},{18}\n'.format(
                        it, group, surface, set_name, group_lambdas[group], abs(pair['p_ref']),
                        base_pressure[surface], current_applied[surface], current_total[surface],
                        L0, L, L / max(abs(L0), 1.0e-30), target_total[surface],
                        target_applied[surface], next_total[surface], next_applied[surface],
                        residual, dl, measures[set_name].get('ordering', '')))

            last_job = job
            if target_job_solved:
                result_lines = [
                    'V82 FINAL RESULT',
                    'final_job=' + job,
                    'final_odb=' + os.path.abspath(os.path.join(work_dir, job + '.odb')),
                    'target_lambda_job_solved=True',
                    'target_condition_enforced=True',
                    'target_pressure_update=V88_COUPLED_THEN_BALANCED_ALL_GROUPS_NONNEGATIVE_DELTA',
                    'pressure_residual_tolerance={0:.16e}'.format(TOL_PRESSURE),
                    'relative_length_change_tolerance={0:.16e}'.format(TOL_LENGTH),
                    'pressure_representation=embedded_Pbase_history_plus_nonnegative_applied_delta',
                    'feedback_mode=V82_PHASED_SERIAL_LOCAL_AZ',
                    'v82_final_phase=' + str(controller_state.get('phase')),
                    'Pbase_memory_subtraction_for_increment=True',
                    'initial_absolute_pressure={0:.16e}'.format(initial_pressure),
                ]
                final_rows = {}
                final_errors = []
                for pair in pairs:
                    surface = pair['surface']
                    required = float(target_applied[surface])
                    actual = float(current_applied[surface])
                    err = max(0.0, required - actual)
                    excess = max(0.0, actual - required)
                    final_rows[surface] = {
                        'group': pair['group'],
                        'length_set': pair['length_set'],
                        'L0': float(case_get(original_l0, pair['length_set'])),
                        'L_final': float(lengths[pair['length_set']]),
                        'Pbase_memory': float(base_pressure[surface]),
                        'target_history_total': float(target_total[surface]),
                        'required_Papplied': required,
                        'actual_Papplied': actual,
                        'positive_pressure_deficit': err,
                        'applied_pressure_excess_due_to_no_unloading': excess,
                        'normalized_pressure_error': err / max(abs(pair['p_ref']), 1.0e-30),
                    }
                    enforce_final_pressure = True
                    if controller_state.get('phase') == PHASE_COMPLETE:
                        equivalent_complete = bool((controller_state.get(
                            'equivalent_target_complete_by_region', {}) or {}).get(
                                pair['group'], False))
                        enforce_final_pressure = (
                            pair['group'] in controller_cfg['plastic_groups'] and
                            not equivalent_complete)
                    if enforce_final_pressure and final_rows[surface]['normalized_pressure_error'] > TOL_PRESSURE + 1.0e-15:
                        final_errors.append('final pressure residual too large for ' + surface)
                if max_dl > TOL_LENGTH + 1.0e-15:
                    final_errors.append('final relative length change exceeds tolerance')
                final_audit = {
                    'format': 'V77_FINAL_TARGET_CONDITION_AUDIT_1',
                    'status': 'PASS' if not final_errors else 'FAIL',
                    'final_job': job,
                    'target_lambda': RAMP_MAX,
                    'pressure_residual_tolerance': TOL_PRESSURE,
                    'relative_length_change_tolerance': TOL_LENGTH,
                    'max_pressure_residual': max_pa,
                    'max_relative_length_change': max_dl,
                    'target_condition_pass': target_condition_pass,
                    'equivalent_target_complete_by_region': dict(
                        controller_state.get(
                            'equivalent_target_complete_by_region', {}) or {}),
                    'surface_rows': final_rows,
                    'errors': final_errors,
                }
                with open(os.path.join(work_dir, 'V77_FINAL_TARGET_CONDITION_AUDIT.json'), 'w') as f:
                    json.dump(final_audit, f, indent=2, sort_keys=True, ensure_ascii=True)
                if final_errors:
                    raise RuntimeError('V77 attempted to finish with a failed final target-condition audit: ' + str(final_errors))
                for group in GROUPS:
                    result_lines.append('lambda_{0}={1:.16e}'.format(group, group_lambdas[group]))
                write_text(os.path.join(work_dir, 'V68_FINAL_RESULT.txt'), '\n'.join(result_lines) + '\n')
                write_text(os.path.join(work_dir, 'V60_FINAL_RESULT.txt'), '\n'.join(result_lines) + '\n')
                _sync_publish_final_state(work_dir, sync_accepted_state, _cfg)
                write_stage_status(root, {
                    'status': 'success',
                    'work_dir': os.path.abspath(work_dir),
                    'final_job': job,
                    'final_input': os.path.abspath(os.path.join(work_dir, inp_name)),
                    'final_odb': os.path.abspath(os.path.join(work_dir, job + '.odb')),
                    'final_result': os.path.abspath(os.path.join(work_dir, 'V68_FINAL_RESULT.txt')),
                })
                with open(os.path.join(work_dir, 'V82_FINAL_CONTROLLER_STATE.json'), 'w') as f:
                    json.dump(controller_state, f, indent=2, sort_keys=True, ensure_ascii=True)
                print('V82 completed the phased coupled/support/serial local-AZ continuation.')
                print('Final ODB:', os.path.abspath(os.path.join(work_dir, job + '.odb')))
                return 0

            if ABAQUS_INTER_JOB_COOLDOWN_SECONDS > 0.0:
                print('Abaqus inter-job cooldown: {0:.1f}s'.format(ABAQUS_INTER_JOB_COOLDOWN_SECONDS))
                sleep_uninterrupted(ABAQUS_INTER_JOB_COOLDOWN_SECONDS)
            prev_lengths = dict(lengths)
            group_lambdas = next_lambda
            current_total = next_total
            current_applied = next_applied

        write_stage_status(root, {
            'status': 'max_iter_not_converged',
            'work_dir': os.path.abspath(work_dir),
            'last_job': last_job,
            'last_odb': os.path.abspath(os.path.join(work_dir, last_job + '.odb')) if last_job else None,
            'message': 'Adaptive iteration limit reached before target-lambda pressure/length completion conditions passed',
            'base_max_iter': MAX_ITER,
            'effective_max_iter': stage_max_iter,
            'adaptive_iteration_audit': adaptive_iter_audit,
        })
        raise RuntimeError('V87 reached adaptive iteration limit before the target-lambda positive-pressure-deficit/length conditions passed')


    if __name__ == "__main__":
        try:
            rc = main()
            sys.exit(0 if rc is None else rc)
        except Exception:
            text = traceback.format_exc()
            try:
                write_text("V60_RUNNER_ERROR.txt", text)
            except Exception:
                pass
            # Do not leave the parent stage marked as 'running' after a Python-side
            # failure. This lets v69 report the real runner failure deterministically.
            try:
                prior = {}
                status_path = os.path.join(os.getcwd(), STAGE_STATUS)
                if os.path.isfile(status_path):
                    with open(status_path, 'r') as f:
                        prior = json.load(f)
                prior['status'] = 'runner_error'
                prior['error_file'] = os.path.abspath('V60_RUNNER_ERROR.txt')
                prior['traceback_tail'] = text[-4000:]
                write_stage_status(os.getcwd(), prior)
            except Exception:
                pass
            print(text)
            sys.exit(1)

else:
    raise SystemExit('Unknown V58 subcommand: ' + _v58_command)
