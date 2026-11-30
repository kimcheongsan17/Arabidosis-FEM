# -*- coding: utf-8 -*-
"""V58 remesh, ODB extraction and audit command dispatcher."""
from __future__ import print_function
import sys
import traceback
import V58_COMMON as COMMON

COMMANDS = {
    'local_section': ('local_section.py', COMMON.LOCAL_SECTION),
    'extract31': ('extract31.py', COMMON.EXTRACT_31),
    'extract60': ('extract60.py', COMMON.EXTRACT_60),
    'probe': ('probe.py', COMMON.PROBE),
    'report_failed': ('report_failed.py', COMMON.REPORT_FAILED),
    'pbase_audit': ('pbase_audit.py', COMMON.PBASE_AUDIT),
    'remesh': ('remesh.py', COMMON.REMESH),
    'apply_plastic': ('apply_plastic.py', COMMON.APPLY_PLASTIC),
    'apply_thickness': ('apply_thickness.py', COMMON.APPLY_THICKNESS),
    'audit_remesh': ('audit_remesh.py', COMMON.AUDIT_REMESH),
    'audit_input': ('audit_input.py', COMMON.AUDIT_INPUT),
    'guard': ('guard.py', COMMON.CONSOLE_GUARD),
}

def main(argv=None):
    argv = list(sys.argv if argv is None else argv)
    if len(argv) < 2 or argv[1].lower() not in COMMANDS:
        print('Usage: abaqus python V58_REMESH.py <command> [args]')
        print('Commands: ' + ', '.join(sorted(COMMANDS)))
        return 2
    command = argv[1].lower()
    virtual_name, namespace = COMMANDS[command]
    sys.argv = [virtual_name] + argv[2:]
    return namespace.main() or 0

if __name__ == '__main__':
    try:
        sys.exit(main() or 0)
    except SystemExit:
        raise
    except Exception:
        print(traceback.format_exc())
        sys.exit(1)
