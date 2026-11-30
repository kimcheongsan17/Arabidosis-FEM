"""Whole SAX1 remesh history postprocessor. No solver execution."""
from __future__ import print_function
import csv
import hashlib
import json
import math
import os
import re

from abaqusConstants import (CENTROID, NODAL, SCALAR, VECTOR, INTEGRATION_POINT,
                            TENSOR_2D_PLANAR, MISES, MAX_PRINCIPAL, MIN_PRINCIPAL,
                            ON, OFF)
from odbAccess import openOdb

SPECS = (
    ('LNCUM_ALL', 'Whole shell meridional centreline logarithmic strain from original material coordinates'),
    ('ENGCUM_ALL', 'Whole shell meridional centreline engineering strain from original material coordinates'),
    ('LNHOOP_ALL', 'Whole SAX1 midpoint circumferential logarithmic strain from original radius'),
    ('SVM_PATHMAX', 'Maximum element Mises in selected ancestry ODB frames through each accepted endpoint'),
    ('SVM_PRE_RESET', 'Mapped element maximum Mises at the last accepted remesh source frame'),
    ('PEEQ_HSUM', 'Main-solver-only PEEQ sum; excludes diagnostic PEEQ and is zero for elastic main solves'),
    ('ORIG_ELEM', 'Original material ancestor element label'),
)
TOL = 0.0002  # ODB single-precision coordinates near y=560 have ~3e-5 rounding.
ACC_FIELDS = (
    ('S_ACC_APPROX', 'Approximate reset-segment stress sum in corotating SAX1 material directions'),
    ('LE_ACC_APPROX', 'Approximate reset-segment logarithmic strain component sum; not exact finite-strain composition'),
    ('SVM_ACC_APPROX', 'Mises calculated from the summed stress tensor at each saved section point'),
    ('LE11_ACC_APPROX', 'Approximate cumulative meridional logarithmic strain; dimensionless, signed'),
    ('LE22_ACC_APPROX', 'Approximate cumulative hoop logarithmic strain; dimensionless, signed'),
)
STRAIN_COMPONENTS = (('LE11_ACC_APPROX', 0), ('LE22_ACC_APPROX', 1))


def distance(a, b):
    return math.sqrt(sum((x-y)**2 for x, y in zip(a, b)))


def read_json(path):
    with open(path) as handle:
        return json.load(handle)


def relative_run_file(stored, run_root):
    parts = str(stored).replace('\\', '/').split('/')
    indices = [i for i, name in enumerate(parts) if re.match(r'^run(?:_\d+)?$', name, re.I)]
    if not indices:
        raise RuntimeError('Path lacks run-relative identity: ' + str(stored))
    path = os.path.join(run_root, *parts[indices[-1]+1:])
    if not os.path.isfile(path):
        raise RuntimeError('Required history file is missing: ' + path)
    return path


def owning_run(path):
    directory = os.path.dirname(os.path.abspath(path))
    while directory != os.path.dirname(directory):
        if re.match(r'^run(?:_\d+)?$', os.path.basename(directory), re.I):
            return directory
        directory = os.path.dirname(directory)
    raise RuntimeError('Cannot identify containing run for ' + path)


def input_mesh(path, target_part='part-2'):
    nodes, elements = {}, {}
    in_part, mode = False, None
    with open(path) as handle:
        for line in handle:
            line = line.strip()
            if not line or line.startswith('**'):
                continue
            if line.startswith('*'):
                low = line.lower()
                mode = None
                if low.startswith('*part,'):
                    name = re.search(r'\bname\s*=\s*([^,]+)', low)
                    in_part = bool(name and name.group(1).strip() == target_part.lower())
                elif low.startswith('*end part'):
                    in_part = False
                elif in_part and low == '*node':
                    mode = 'node'
                elif in_part and low.startswith('*element,'):
                    if not re.search(r'\btype\s*=\s*sax1\b', low):
                        raise RuntimeError('Only validated two-node SAX1 material mapping is supported')
                    mode = 'element'
                continue
            parts = [x.strip() for x in line.split(',') if x.strip()]
            if mode == 'node':
                nodes[int(parts[0])] = tuple(float(x) for x in parts[1:3])
            elif mode == 'element':
                elements[int(parts[0])] = tuple(int(x) for x in parts[1:])
    if not nodes or not elements:
        raise RuntimeError('No SAX1 target mesh in ' + path)
    return nodes, elements


def mesh_error(a_nodes, a_elements, b_nodes, b_elements):
    if a_elements != b_elements or set(a_nodes) != set(b_nodes):
        return None
    return max(distance(a_nodes[k], b_nodes[k]) for k in a_nodes)


def scalar_max(field, instance_name, kind):
    result = {}
    if field is None:
        return result
    for value in field.values:
        if value.instance is None or value.instance.name != instance_name:
            continue
        if kind == 'mises':
            x = float(value.mises)
        elif kind == 'abs_components':
            x = max(abs(float(x)) for x in value.data)
        else:
            x = float(value.data)
        result[value.elementLabel] = max(result.get(value.elementLabel, 0.0), x)
    return result


def section_locations(instance):
    """Match layer and relative through-layer position, not mutable section numbers."""
    categories, result = {}, {}
    for element in instance.elements:
        category = element.sectionCategory
        if category.name not in categories:
            layers = {}
            for point in category.sectionPoints:
                match = re.search(r'Layer\s*=\s*(\d+)', point.description, re.I)
                layer = int(match.group(1)) if match else 0
                fraction = re.search(r'fraction\s*=\s*([-+0-9.eE]+)', point.description, re.I)
                if not fraction:
                    raise RuntimeError('Section point lacks a thickness fraction')
                layers.setdefault(layer, []).append((float(fraction.group(1)), point.number))
            locations = {}
            for layer, points in layers.items():
                lo, hi = min(x[0] for x in points), max(x[0] for x in points)
                if hi <= lo:
                    raise RuntimeError('Undefined through-layer coordinate')
                for fraction, number in points:
                    locations[number] = (layer, round((fraction-lo)/(hi-lo), 6))
            categories[category.name] = locations
        result[element.label] = categories[category.name]
    return result


def tensor_values(frame, instance, locations, name):
    field = frame.fieldOutputs[name]
    if str(field.type) != 'TENSOR_2D_PLANAR' or tuple(field.componentLabels) != tuple(name+s for s in ('11','22','33','12')):
        raise RuntimeError('Unsupported SAX1 tensor layout for ' + name)
    result = {}
    for value in field.getSubset(region=instance).values:
        if value.position != INTEGRATION_POINT or value.integrationPoint != 1:
            raise RuntimeError('Only one-point SAX1 tensor mapping is supported')
        matrix = value.localCoordSystem
        if matrix is None or any(abs(matrix[i][j]-(1.0 if i == j else 0.0)) > 1.e-6 for i in range(3) for j in range(3)):
            raise RuntimeError('Non-default SAX1 material axes require explicit orientation mapping')
        key = locations[value.elementLabel][value.sectionPoint.number]
        row = result.setdefault(value.elementLabel, {})
        if key in row:
            raise RuntimeError('Duplicate material section point')
        row[key] = tuple(float(x) for x in value.data)
        if any(math.isnan(x) or math.isinf(x) for x in row[key]):
            raise RuntimeError('Nonfinite tensor value')
    if set(result) != set(locations):
        raise RuntimeError('Tensor element coverage is incomplete for ' + name)
    return result


def mises(components):
    a, b, c, shear = components
    return math.sqrt(0.5*((a-b)**2+(b-c)**2+(c-a)**2)+3.0*shear**2)


def add_reset_tensors(source, target, parents, previous):
    """Transport in corotating meridional/hoop axes, not fixed global X/Y axes."""
    result = dict((name, {}) for name in ('S', 'LE'))
    minimum_cosine = 1.0
    for child, parent in parents.items():
        a, b = source['elements'][parent]
        c, d = target['elements'][child]
        v = tuple(source['deformed'][b][i]-source['deformed'][a][i] for i in range(2))
        u = tuple(target['nodes'][d][i]-target['nodes'][c][i] for i in range(2))
        cosine = sum(u[i]*v[i] for i in range(2))/(distance(u,(0.,0.))*distance(v,(0.,0.)))
        minimum_cosine = min(minimum_cosine, cosine)
        if cosine < 0.99999:
            raise RuntimeError('Remesh reversed/changed shell direction; cannot preserve section sides')
        for name in ('S', 'LE'):
            old, new = previous[name][parent], target['tensors'][name][child]
            if set(old) != set(new):
                raise RuntimeError('Missing matching saved layer/section point for %s element %d' % (name,child))
            # ponytail: one integration point per SAX1 parent -> piecewise-constant child transfer.
            result[name][child] = dict((key, tuple(old[key][i]+new[key][i] for i in range(4))) for key in new)
    return result, minimum_cosine


def snapshot(path, step_name=None, frame_index=None, instance_name='PART-2-1'):
    odb = openOdb(path=path, readOnly=True)
    try:
        instance = odb.rootAssembly.instances[instance_name.upper()]
        if any(element.type != 'SAX1' for element in instance.elements):
            raise RuntimeError('Non-SAX1 target elements require a different strain mapping')
        nodes = dict((n.label, tuple(n.coordinates[:2])) for n in instance.nodes)
        elements = dict((e.label, tuple(e.connectivity)) for e in instance.elements)
        step = odb.steps[step_name] if step_name else list(odb.steps.values())[-1]
        index = len(step.frames)-1 if frame_index is None else int(frame_index)
        frame = step.frames[index]
        disp = dict((v.nodeLabel, tuple(v.data[:2])) for v in frame.fieldOutputs['U'].values
                    if v.instance is not None and v.instance.name == instance.name)
        if set(nodes) - set(disp):
            raise RuntimeError('Displacement output is incomplete for ' + path)
        deformed = dict((k, tuple(nodes[k][i]+disp[k][i] for i in range(2))) for k in nodes)
        current = {}
        for key, kind in [('S', 'mises'), ('PEEQ', 'scalar'), ('LE', 'abs_components')]:
            field = frame.fieldOutputs[key] if key in frame.fieldOutputs else None
            current[key] = scalar_max(field, instance.name, kind)
        if set(current['S']) != set(elements):
            raise RuntimeError('Stress coverage is incomplete for ' + path)
        peak = dict((e, 0.0) for e in elements)
        for item_index in range(index+1):
            item = step.frames[item_index]
            if 'S' in item.fieldOutputs:
                stress = scalar_max(item.fieldOutputs['S'], instance.name, 'mises')
                for e, x in stress.items():
                    peak[e] = max(peak[e], x)
        sections = {}
        for assignment in instance.sectionAssignments:
            for element in assignment.region.elements:
                sections[element.label] = assignment.sectionName
        locations = section_locations(instance)
        if abs(step.frames[0].frameValue) > 1.e-12:
            raise RuntimeError('Initial frame is missing; cannot verify stress/strain reset')
        tensors = dict((name, tensor_values(frame, instance, locations, name)) for name in ('S', 'LE'))
        initial_max = {}
        for name in ('S', 'LE'):
            initial = tensor_values(step.frames[0], instance, locations, name)
            initial_max[name] = max(abs(x) for row in initial.values() for data in row.values() for x in data)
            if initial_max[name] > 1.e-8:
                raise RuntimeError('Nonzero initial %s state; endpoint summation could double-count history' % name)
        if any(set(tensors['S'][e]) != set(tensors['LE'][e]) for e in elements):
            raise RuntimeError('Stress and strain section-point coverage differs')
        return dict(path=path, nodes=nodes, elements=elements, deformed=deformed,
                    current=current, peak=peak, sections=sections, step=step.name,
                    frame=index, time=frame.frameValue, instance=instance.name,
                    tensors=tensors, section_locations=locations, initial_tensor_max=initial_max)
    finally:
        odb.close()


def remesh_records(run_root):
    records = []
    for directory, _, files in os.walk(run_root):
        for filename in files:
            if not filename.endswith('_REMESH_RESULT.txt'):
                continue
            path = os.path.join(directory, filename)
            with open(path) as handle:
                record = dict(line.strip().split('=', 1) for line in handle if '=' in line)
            if record.get('state_mode_used') != 'RESET_ONLY':
                raise RuntimeError('Unsupported remesh state mode in ' + path)
            record['report'] = path
            for key in ('output_inp', 'source_odb', 'remesh_map'):
                record[key] = relative_run_file(record[key], run_root)
            record['mesh'] = input_mesh(record['output_inp'])
            records.append(record)
    return records


def select_remesh_record(current, records, run_root):
    """Use the incoming accepted handoff; geometry validates, not identifies, a reset."""
    lineage_path = os.path.join(os.path.dirname(current['path']), 'V69_STAGE_INPUT_LINEAGE.json')
    if os.path.isfile(lineage_path):
        lineage = read_json(lineage_path)
        canonical = relative_run_file(lineage['canonical_stage_filename'], run_root)
        with open(canonical, 'rb') as handle:
            if hashlib.sha256(handle.read()).hexdigest() != lineage['canonical_stage_sha256']:
                raise RuntimeError('Ancestry stage input hash mismatch: ' + canonical)
        error = mesh_error(current['nodes'], current['elements'], *input_mesh(canonical))
        if error is None or error > TOL:
            raise RuntimeError('ODB mesh differs from its canonical stage input: ' + current['path'])
        # rf/V48_HANDOFF.json is outgoing. The canonical stage's handoff is incoming.
        handoff_path = os.path.join(os.path.dirname(canonical), 'V48_HANDOFF.json')
        handoff = read_json(handoff_path)
        source = relative_run_file(handoff['source_odb'], run_root)
        matches = [record for record in records
                   if os.path.normcase(record['source_odb']) == os.path.normcase(source)
                   and record['source_step'] == handoff['source_step']
                   and int(record['source_frame_index']) == int(handoff['source_frame_index'])
                   and abs(float(record['source_frame_time']) - float(handoff['source_frame_time'])) <= 1.e-6]
        if lineage.get('source_remesh_raw_input'):
            raw = relative_run_file(lineage['source_remesh_raw_input'], run_root)
            matches = [record for record in matches
                       if os.path.normcase(record['output_inp']) == os.path.normcase(raw)]
        if len(matches) != 1:
            raise RuntimeError('Missing/ambiguous accepted remesh provenance for ' + current['path'])
        record = matches[0]
        error = mesh_error(current['nodes'], current['elements'], *record['mesh'])
        if error is None or error > TOL:
            raise RuntimeError('Accepted remesh output mesh mismatch for ' + current['path'])
        record['ancestry_selection'] = 'INCOMING_ACCEPTED_HANDOFF'
        record['incoming_lineage'] = lineage_path
        record['incoming_handoff'] = handoff_path
        return error, record

    # An initial ODB must not acquire a future reset merely because its mesh is unchanged.
    authority = os.path.join(run_root, 'IMMUTABLE_SOURCE_Job-3.inp')
    if os.path.isfile(authority):
        error = mesh_error(current['nodes'], current['elements'], *input_mesh(authority))
        if error is not None and error <= TOL:
            return None
    matches = []
    for record in records:
        error = mesh_error(current['nodes'], current['elements'], *record['mesh'])
        if error is not None and error <= TOL:
            matches.append((error, record))
    if len(matches) > 1:
        raise RuntimeError('Ambiguous remesh ancestry without accepted provenance for ' + current['path'])
    if matches:
        matches[0][1]['ancestry_selection'] = 'LEGACY_UNIQUE_MESH'
        return matches[0]
    return None


def trace_ancestry(final_path):
    run_root = owning_run(final_path)
    records = remesh_records(run_root)
    stages, links, visited = [snapshot(final_path)], [], set()
    while True:
        current = stages[-1]
        selected = select_remesh_record(current, records, run_root)
        if selected is None:
            break
        error, record = selected
        if record['report'] in visited:
            raise RuntimeError('Cycle in remesh ancestry')
        visited.add(record['report'])
        previous = snapshot(record['source_odb'], record['source_step'], int(record['source_frame_index']))
        if abs(previous['time'] - float(record['source_frame_time'])) > 1.e-6:
            raise RuntimeError('Accepted remesh frame time mismatch')
        record['matched_coordinate_error'] = error
        stages.append(previous)
        links.append(record)
    authority = os.path.join(os.path.dirname(stages[-1]['path']), 'IMMUTABLE_SOURCE_Job-3.inp')
    if not os.path.isfile(authority):
        authority = os.path.join(run_root, 'IMMUTABLE_SOURCE_Job-3.inp')
    if not os.path.isfile(authority):
        raise RuntimeError('Initial immutable input is missing beside first ancestry ODB')
    error = mesh_error(stages[-1]['nodes'], stages[-1]['elements'], *input_mesh(authority))
    if error is None or error > TOL:
        raise RuntimeError('History does not reach the immutable initial mesh')
    return list(reversed(stages)), list(reversed(links)), authority


def child_parents(mapping):
    result = {}
    for parent, children in mapping['parent_to_children'].items():
        for child in children:
            result[int(child)] = int(parent)
    for span in mapping.get('uniform_az_spans', []):
        if not span.get('source_polyline_vertices_preserved'):
            raise RuntimeError('Moving/coarsened AZ vertices have no exact split-only mapping')
        old_nodes = span['source_node_labels']
        new_nodes = span['new_node_labels']
        parents = span['source_parent_elements']
        cursor = 0
        if len(new_nodes) != len(span['children'])+1:
            raise RuntimeError('Malformed AZ span')
        for i, child in enumerate(span['children']):
            if cursor >= len(parents):
                raise RuntimeError('AZ parent range exhausted')
            result[int(child)] = int(parents[cursor])
            if new_nodes[i+1] == old_nodes[cursor+1]:
                cursor += 1
        if cursor != len(parents):
            raise RuntimeError('AZ span failed to preserve every original vertex')
    return result


def transfer_nodes(source, target, parents, reference):
    result = {}
    largest_error = 0.0
    for child, conn in target['elements'].items():
        parent = parents[child]
        a, b = source['elements'][parent]
        p, q = source['deformed'][a], source['deformed'][b]
        vector = tuple(q[i]-p[i] for i in range(2))
        norm2 = sum(x*x for x in vector)
        if norm2 < 1.e-16:
            raise RuntimeError('Collapsed source element')
        for node in conn:
            point = target['nodes'][node]
            t = sum((point[i]-p[i])*vector[i] for i in range(2))/norm2
            projection = tuple(p[i]+t*vector[i] for i in range(2))
            error = distance(projection, point)
            largest_error = max(largest_error, error)
            if error > TOL or t < -TOL/math.sqrt(norm2) or t > 1+TOL/math.sqrt(norm2):
                raise RuntimeError('Remesh material projection outside parent for node %d' % node)
            t = max(0.0, min(1.0, t))
            if node in reference and node in source['nodes']:
                mapped = reference[node]
            else:
                mapped = tuple(reference[a][i]+t*(reference[b][i]-reference[a][i]) for i in range(2))
            if node in result and distance(result[node], mapped) > TOL:
                raise RuntimeError('Conflicting original material coordinates at shared node')
            result[node] = mapped
    if set(result) != set(target['nodes']):
        raise RuntimeError('Reference node coverage is incomplete')
    return result, largest_error


def whole_fields(final_path):
    stages, links, authority = trace_ancestry(final_path)
    root = stages[0]
    reference = dict(root['nodes'])
    ancestors = dict((e, e) for e in root['elements'])
    peeq = dict((e, root['current']['PEEQ'].get(e, 0.0)) for e in ancestors)
    peak = dict(root['peak'])
    prior_stress = dict((e, 0.0) for e in ancestors)
    tensor_sum = root['tensors']
    audit = []
    for index, link in enumerate(links):
        source, target = stages[index], stages[index+1]
        mapping = read_json(link['remesh_map'])
        parents = child_parents(mapping)
        if set(parents) != set(target['elements']):
            raise RuntimeError('Whole-element remesh map coverage mismatch')
        if any(parent not in source['elements'] for parent in parents.values()):
            raise RuntimeError('Unresolved source parent element')
        reference, error = transfer_nodes(source, target, parents, reference)
        tensor_sum, minimum_cosine = add_reset_tensors(source, target, parents, tensor_sum)
        ancestors = dict((child, ancestors[parent]) for child, parent in parents.items())
        peeq = dict((child, peeq[parent]+target['current']['PEEQ'].get(child, 0.0))
                    for child, parent in parents.items())
        peak = dict((child, max(peak[parent], target['peak'][child])) for child, parent in parents.items())
        prior_stress = dict((child, source['current']['S'][parent]) for child, parent in parents.items())
        audit.append(dict(report=link['report'], source_odb=source['path'],
                          ancestry_selection=link.get('ancestry_selection'),
                          incoming_lineage=link.get('incoming_lineage'),
                          incoming_handoff=link.get('incoming_handoff'),
                          accepted_step=source['step'], accepted_frame=source['frame'],
                          accepted_time=source['time'], parent_elements=len(source['elements']),
                          child_elements=len(target['elements']), mapped_elements=len(parents),
                          maximum_projection_error=error, minimum_axis_alignment_cosine=minimum_cosine))
    final = stages[-1]
    final['tensor_sum'] = tensor_sum
    samples = []
    for section in sorted(set(final['sections'].values())):
        element = min(e for e in final['elements'] if final['sections'][e] == section)
        lineage = [element]
        for link in reversed(links):
            lineage.append(child_parents(read_json(link['remesh_map']))[lineage[-1]])
        lineage.reverse()
        for key in sorted(tensor_sum['S'][element]):
            sample = dict(section=section, final_element=element, layer=key[0], through_layer_fraction=key[1],
                          ancestor_element_by_segment=lineage)
            for name in ('S','LE'):
                contributions = [stage['tensors'][name][e][key] for stage,e in zip(stages,lineage)]
                direct_sum = tuple(math.fsum(row[i] for row in contributions) for i in range(4))
                if any(abs(a-b) > 1.e-10*max(1.,abs(b)) for a,b in zip(tensor_sum[name][element][key],direct_sum)):
                    raise RuntimeError('Direct ancestry sum verification failed')
                sample[name+'_contributions'] = contributions
                sample[name+'_sum'] = direct_sum
            samples.append(sample)
    values = dict((name, {}) for name, _ in SPECS)
    displacements = dict((n, tuple(final['deformed'][n][i]-reference[n][i] for i in range(2)))
                         for n in reference)
    for e, (a, b) in final['elements'].items():
        l0 = distance(reference[a], reference[b])
        length = distance(final['deformed'][a], final['deformed'][b])
        if min(l0, length) <= 0.0:
            raise RuntimeError('Zero material element length')
        values['LNCUM_ALL'][e] = math.log(length/l0)
        values['ENGCUM_ALL'][e] = length/l0-1.0
        r0 = 0.5*(reference[a][0]+reference[b][0])
        radius = 0.5*(final['deformed'][a][0]+final['deformed'][b][0])
        if min(r0, radius) > 1.e-10:
            values['LNHOOP_ALL'][e] = math.log(radius/r0)
        values['SVM_PATHMAX'][e] = peak[e]
        values['SVM_PRE_RESET'][e] = prior_stress[e]
        values['PEEQ_HSUM'][e] = peeq[e]
        values['ORIG_ELEM'][e] = float(ancestors[e])
    return final, values, displacements, dict(
        immutable_input=authority, remesh_count=len(links), remesh_chain=audit,
        physical_elements=len(final['elements']), physical_nodes=len(final['nodes']),
        excluded='Assembly connector, mass and rotary-inertia elements are not material shell fields',
        missing_hoop_axis_elements=len(final['elements'])-len(values['LNHOOP_ALL']),
        approximate_sum=dict(
            segment_count=len(stages),
            selected_endpoints=[dict(odb=s['path'], step=s['step'], frame=s['frame'], time=s['time'],
                                     initial_tensor_max=s['initial_tensor_max']) for s in stages],
            basis='Corotating SAX1 material 1=meridional, 2=hoop. No fixed-global-axis stress summation.',
            method='One accepted endpoint per RESET_ONLY segment plus final endpoint. Same layer and relative section location. Parent IP values copied to children.',
            fields=dict(ACC_FIELDS),
            verified_samples=samples,
            points_per_field=sum(len(row) for row in tensor_sum['S'].values()),
            element_count=len(tensor_sum['S']),
            limitations='Approximate tensor-component sum, not continuous-analysis equilibrium stress or exact finite-strain composition. Only saved section points; no invented internal ply values.'),
        stress_history_scope='Only ancestry ODB saved frames up to each selected accepted endpoint. No rejected frames or unrelated trials.',
        limitations=['Centreline/hoop geometry strains are not full through-thickness LE tensors.',
                     'PEEQ_HSUM sums main-solver stage element maxima only. It excludes separate diagnostic PEEQ, is zero for elastic main solves, and is not an upper bound on diagnostic history or a recovered material-point PEEQ tensor.',
                     'SVM_PATHMAX is a historical scalar envelope, not a stress sum or restored final equilibrium stress.'])


def write_tensor_sum(frame, instance, final):
    fields = {}
    for name, source, engineering in [('S_ACC_APPROX','S',OFF), ('LE_ACC_APPROX','LE',ON)]:
        fields[source] = frame.FieldOutput(name=name, description=dict(ACC_FIELDS)[name],
            type=TENSOR_2D_PLANAR, componentLabels=tuple(name+s for s in ('11','22','33','12')),
            validInvariants=((MISES,MAX_PRINCIPAL,MIN_PRINCIPAL) if source == 'S'
                             else (MAX_PRINCIPAL,MIN_PRINCIPAL)), isEngineeringTensor=engineering)
    svm = frame.FieldOutput(name='SVM_ACC_APPROX', description=dict(ACC_FIELDS)['SVM_ACC_APPROX'], type=SCALAR)
    groups = {}
    for element in instance.elements:
        by_number = dict((p.number,p) for p in element.sectionCategory.sectionPoints)
        reverse = dict((key,number) for number,key in final['section_locations'][element.label].items())
        for key in final['tensor_sum']['S'][element.label]:
            number = reverse[key]
            group = groups.setdefault((element.sectionCategory.name,number), dict(point=by_number[number], rows=[]))
            group['rows'].append((element.label,key))
    for group in groups.values():
        rows = sorted(group['rows'])
        labels = tuple(e for e,key in rows)
        for name in ('S','LE'):
            fields[name].addData(position=INTEGRATION_POINT, instance=instance, labels=labels,
                sectionPoint=group['point'], data=tuple(final['tensor_sum'][name][e][key] for e,key in rows),
                localCoordSystem=((1.,0.,0.),(0.,1.,0.),(0.,0.,1.)))
        svm.addData(position=INTEGRATION_POINT, instance=instance, labels=labels, sectionPoint=group['point'],
                    data=tuple((mises(final['tensor_sum']['S'][e][key]),) for e,key in rows))
    # Native scalar extraction preserves signed values and saved section points.
    for name, index in STRAIN_COMPONENTS:
        frame.FieldOutput(name=name, description=dict(ACC_FIELDS)[name],
            field=fields['LE'].getScalarField(componentLabel=fields['LE'].componentLabels[index]))


def validate_tensor_sum(frame, final):
    if set(frame.fieldOutputs['LE_ACC_APPROX'].validInvariants) != set((MAX_PRINCIPAL, MIN_PRINCIPAL)):
        raise RuntimeError('Cumulative strain must offer principal values, not Mises')
    if MISES not in frame.fieldOutputs['S_ACC_APPROX'].validInvariants:
        raise RuntimeError('Cumulative stress must retain Mises')
    components = dict(STRAIN_COMPONENTS)
    for name, source in ([('S_ACC_APPROX','S'),('LE_ACC_APPROX','LE'),('SVM_ACC_APPROX','S')]
                         + [(name,'LE') for name, _ in STRAIN_COMPONENTS]):
        field = frame.fieldOutputs[name]
        if name in components and (field.type != SCALAR or field.validInvariants):
            raise RuntimeError('Direct strain component must be scalar without invariants')
        seen = set()
        for value in field.values:
            e = value.elementLabel
            key = final['section_locations'][e][value.sectionPoint.number]
            if (e,key) in seen or value.integrationPoint != 1:
                raise RuntimeError('Duplicate/wrong integration point in ' + name)
            seen.add((e,key))
            expected = final['tensor_sum'][source][e][key]
            actual = (float(value.data),) if field.type == SCALAR else tuple(value.data)
            if name == 'SVM_ACC_APPROX':
                expected = (mises(expected),)
            elif name in components:
                expected = (expected[components[name]],)
            if any(abs(a-b) > 2.e-5*max(1.0,abs(b)) for a,b in zip(actual,expected)):
                raise RuntimeError('Reopened tensor sum mismatch in ' + name)
            if name == 'S_ACC_APPROX' and abs(float(value.mises)-mises(expected)) > 2.e-5*max(1.,mises(expected)):
                raise RuntimeError('ODB Mises differs from tensor-derived Mises')
        expected_keys = set((e,key) for e,row in final['tensor_sum'][source].items() for key in row)
        if seen != expected_keys:
            raise RuntimeError('Reopened tensor section-point coverage mismatch')


def apply(output_path, source_path, output_dir):
    final, values, displacements, audit = whole_fields(source_path)
    odb = openOdb(path=output_path, readOnly=False)
    try:
        instance = odb.rootAssembly.instances[final['instance']]
        frame = odb.steps[final['step']].frames[final['frame']]
        for name, description in SPECS:
            labels = sorted(values[name])
            field = frame.FieldOutput(name=name, description=description, type=SCALAR)
            field.addData(position=CENTROID, instance=instance, labels=labels,
                          data=tuple((values[name][e],) for e in labels))
        labels = sorted(displacements)
        field = frame.FieldOutput(name='UCUM', description='Total displacement from original material coordinates; use U for existing ODB deformed-shape display', type=VECTOR)
        field.addData(position=NODAL, instance=instance, labels=labels,
                      data=tuple(displacements[n]+(0.0,) for n in labels))
        write_tensor_sum(frame, instance, final)
        odb.steps[final['step']].setDefaultField(frame.fieldOutputs['LE11_ACC_APPROX'])
        odb.save()
    finally:
        odb.close()
    odb = openOdb(path=output_path, readOnly=True)
    try:
        frame = odb.steps[final['step']].frames[final['frame']]
        validate_tensor_sum(frame, final)
        instance = odb.rootAssembly.instances[final['instance']]
        for name in ('S','LE'):
            if tensor_values(frame,instance,final['section_locations'],name) != final['tensors'][name]:
                raise RuntimeError('Original copied field changed: ' + name)
        for name, _ in SPECS:
            actual = dict((v.elementLabel, float(v.data)) for v in frame.fieldOutputs[name].values)
            if set(actual) != set(values[name]):
                raise RuntimeError('Reopened whole-field coverage mismatch for ' + name)
            if any(abs(actual[e]-values[name][e]) > 1.e-5*max(1.0, abs(values[name][e])) for e in actual):
                raise RuntimeError('Reopened value mismatch for ' + name)
        actual_u = dict((v.nodeLabel, tuple(v.data[:2])) for v in frame.fieldOutputs['UCUM'].values)
        if set(actual_u) != set(displacements):
            raise RuntimeError('Reopened UCUM node coverage mismatch')
        if any(distance(actual_u[n], displacements[n]) > 1.e-5*max(1.0, distance(displacements[n], (0., 0.))) for n in actual_u):
            raise RuntimeError('Reopened UCUM value mismatch')
    finally:
        odb.close()
    rows = []
    for e in sorted(final['elements']):
        row = dict(element=e, section=final['sections'].get(e, 'UNASSIGNED'))
        row.update((name, values[name].get(e, '')) for name, _ in SPECS)
        row['SVM_CURRENT'] = final['current']['S'][e]
        rows.append(row)
    if any(row['section'] == 'UNASSIGNED' for row in rows):
        raise RuntimeError('A shell element has no section assignment')
    # Record the saved section-point sums separately from element-max summaries.
    with open(os.path.join(output_dir, 'APPROX_RESET_TENSOR_SUM.csv'), 'wb') as handle:
        writer = csv.writer(handle)
        writer.writerow(['element','section','layer','through_layer_fraction','section_point','segment_count',
                         'S11_APPROX','S22_APPROX','S33_APPROX','S12_APPROX','MISES_APPROX',
                         'LE11_APPROX','LE22_APPROX','LE33_APPROX','LE12_APPROX'])
        for e in sorted(final['elements']):
            numbers = dict((key,number) for number,key in final['section_locations'][e].items())
            for key in sorted(final['tensor_sum']['S'][e]):
                stress, strain = final['tensor_sum']['S'][e][key], final['tensor_sum']['LE'][e][key]
                writer.writerow([e,final['sections'][e],key[0],key[1],numbers[key],audit['approximate_sum']['segment_count']]
                                +list(stress)+[mises(stress)]+list(strain))
    with open(os.path.join(output_dir, 'WHOLE_STRUCTURE_ELEMENTS.csv'), 'wb') as handle:
        writer = csv.DictWriter(handle, fieldnames=['element', 'section', 'SVM_CURRENT']+[s[0] for s in SPECS])
        writer.writeheader()
        writer.writerows(rows)
    audit['section_element_counts'] = dict((section, sum(1 for row in rows if row['section'] == section))
                                         for section in sorted(set(row['section'] for row in rows)))
    audit['status'] = 'PASS'
    audit['strain_display'] = dict(default_field='LE11_ACC_APPROX',
        direct_components=dict((name,index+1) for name,index in STRAIN_COMPONENTS),
        strain_invariants=['MAX_PRINCIPAL','MIN_PRINCIPAL'], units='dimensionless',
        scalar_values_and_section_point_coverage_verified=True)
    audit['fields'] = dict(SPECS)
    audit['field_element_counts'] = dict((name, len(values[name])) for name, _ in SPECS)
    audit['UCUM_nodes'] = len(displacements)
    with open(os.path.join(output_dir, 'WHOLE_HISTORY_AUDIT.json'), 'w') as handle:
        json.dump(audit, handle, indent=2, sort_keys=True)
    return audit


def self_check():
    mapping = dict(parent_to_children={'1': [1, 2, 3], '2': []}, uniform_az_spans=[dict(
        source_polyline_vertices_preserved=True, source_node_labels=[10, 11, 12],
        new_node_labels=[10, 13, 11, 12], source_parent_elements=[1, 2], children=[1, 2, 3])])
    parents = child_parents(mapping)
    assert parents == {1: 1, 2: 1, 3: 2}
    source = dict(nodes={10:(0.,0.),11:(1.,0.),12:(2.,0.)},
                  deformed={10:(3.,4.),11:(3.,6.),12:(3.,8.)},elements={1:(10,11),2:(11,12)})
    target = dict(nodes={10:(3.,4.),13:(3.,5.),11:(3.,6.),12:(3.,8.)},
                  elements={1:(10,13),2:(13,11),3:(11,12)})
    reference, error = transfer_nodes(source, target, parents, source['nodes'])
    assert reference[13] == (0.5,0.) and error == 0.
    for e, (a,b) in target['elements'].items():
        assert abs(math.log(distance(target['nodes'][a],target['nodes'][b])/distance(reference[a],reference[b]))-math.log(2.)) < 1.e-12
    point = (0,0.)
    previous = dict(S=dict((e,{point:(10.,0.,0.,0.)}) for e in source['elements']),
                    LE=dict((e,{point:(.1,0.,0.,0.)}) for e in source['elements']))
    target['tensors'] = dict(S=dict((e,{point:(-3.,0.,0.,0.)}) for e in target['elements']),
                            LE=dict((e,{point:(.2,0.,0.,0.)}) for e in target['elements']))
    total, cosine = add_reset_tensors(source,target,parents,previous)
    assert cosine == 1. and mises(total['S'][2][point]) == 7.
    assert abs(total['LE'][3][point][0]-.3) < 1.e-12
    assert abs(mises((0.,0.,0.,1.))-math.sqrt(3.)) < 1.e-12
    target['tensors']['LE'][1] = {(1,0.):(.2,0.,0.,0.)}
    try:
        add_reset_tensors(source,target,parents,previous)
    except RuntimeError:
        pass
    else:
        raise AssertionError('Missing layer guard did not reject inconsistent data')
    target['tensors']['LE'][1] = {point:(.2,0.,0.,0.)}
    target['elements'][1] = tuple(reversed(target['elements'][1]))
    try:
        add_reset_tensors(source,target,parents,previous)
    except RuntimeError:
        pass
    else:
        raise AssertionError('Reversed material direction was not rejected')
    print('PASS split ancestry, rotation, stretch, signed tensor sum, Mises-after-sum, and section-point guard')


if __name__ == '__main__':
    import sys
    if len(sys.argv) == 2:
        final, values, disp, audit = whole_fields(sys.argv[1])
        print(json.dumps(audit, indent=2, sort_keys=True))
    else:
        self_check()
