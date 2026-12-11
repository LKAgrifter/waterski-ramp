# Coupler FEA driver v2: gmsh (PrePoMax's gmsh-4.13.dll) -> CalculiX (PrePoMax's ccx_dynamic.exe)
# Loads are self-equilibrated (no rigid bolt-hole fixtures):
#   Link: uniform bearing pressure on motor-slot flanks (drive) + jack-slot flanks (reaction)
#   Hub : key flank pressure + balancing bore push (drive) + cosine bearing on stub bolt hole (reaction)
#   3-2-1 statically determinate supports on far-away nodes only remove rigid-body motion (reactions ~0).
# Pure Python (no numpy). Units: mm, N, MPa.
import ctypes, os, subprocess, math, json, time, sys, traceback

W = os.path.dirname(os.path.abspath(__file__))  # this folder: .geo in, .inp/.frd/results out
PPM = os.environ.get('PREPOMAX', r'D:\PrePoMax v3.0.0\PrePoMax v3.0.0')  # PrePoMax install (set PREPOMAX to override)
CCX = os.path.join(PPM, 'Solver', 'ccx_dynamic.exe')
ONLY = sys.argv[1] if len(sys.argv) > 1 else 'all'
LOG = open(os.path.join(W, 'log.txt'), 'w')
def L(*a):
    print(*a, file=LOG, flush=True)

T = 17600.0  # N*mm rated motor torque (13 lbf*ft)

G = dict(
    jslot_half=8.3375/2, jslot_h=6.4654, jack_pin_z=0.0,
    mslot_half=9.9/2, mslot_h=6.4654, motor_pin_z=53.14,
    key_half=(5.05+0.15)/2, key_top=17.1-15/2+0.15, bore_r=(15+0.15)/2,
    hub_top=99.44, hub_base=68.44, key_len=25.0, stub_r=15.0,
    stub_hole_r=(9.5+0.2)/2,
)
MATS = {
    # E1=E2 (layer plane), E3 (Z, across layers), nu12, nu13, nu23, G12, G13, G23
    'ASA':     (2450., 2450., 2120., 0.35, 0.33, 0.33, 2450./2.7, 2120./2.7, 2120./2.7),
    'PA612CF': (8139., 8139., 2267., 0.35, 0.30, 0.30, 8139./2.7, 900., 900.),
}
FACES = {1: (0, 1, 2), 2: (0, 3, 1), 3: (1, 3, 2), 4: (2, 3, 0)}  # C3D10 corner-node faces

def mesh_parts(parts):
    try:
        os.add_dll_directory(os.path.join(PPM, 'lib'))
    except Exception:
        pass
    os.environ['PATH'] = os.path.join(PPM, 'lib') + os.pathsep + os.environ['PATH']
    g = ctypes.CDLL(os.path.join(PPM, 'lib', 'gmsh-4.13.dll'))
    ierr = ctypes.c_int(0)
    g.gmshInitialize(0, None, 0, 0, ctypes.byref(ierr))
    for part in parts:
        t0 = time.time()
        g.gmshOpen(os.path.join(W, part + '.geo').encode(), ctypes.byref(ierr))
        L('meshed', part, 'ierr', ierr.value, 'secs', round(time.time() - t0, 1))
        g.gmshClear(ctypes.byref(ierr))
    g.gmshFinalize(ctypes.byref(ierr))

def read_inp(fn):
    nodes, elems, mode, buf = {}, [], None, []
    with open(fn) as f:
        for line in f:
            s = line.strip()
            if not s or s.startswith('**'):
                continue
            if s.startswith('*'):
                u = s.upper()
                mode = 'n' if u.startswith('*NODE') else ('e' if (u.startswith('*ELEMENT') and 'C3D10' in u) else None)
                continue
            if mode == 'n':
                p = s.split(',')
                nodes[int(p[0])] = (float(p[1]), float(p[2]), float(p[3]))
            elif mode == 'e':
                buf += [int(x) for x in s.split(',') if x.strip()]
                if len(buf) >= 11:
                    elems.append(buf[:11]); buf = []
    return nodes, elems

def tri_area(a, b, c):
    u = [b[i]-a[i] for i in range(3)]; v = [c[i]-a[i] for i in range(3)]
    return 0.5*math.sqrt((u[1]*v[2]-u[2]*v[1])**2 + (u[2]*v[0]-u[0]*v[2])**2 + (u[0]*v[1]-u[1]*v[0])**2)

def boundary_faces(elems):
    """All faces that belong to exactly one element (outer surface)."""
    cnt = {}
    for e in elems:
        cn = e[1:5]
        for fid, (a, b, c) in FACES.items():
            k = tuple(sorted((cn[a], cn[b], cn[c])))
            if k in cnt:
                cnt[k] = None
            else:
                cnt[k] = (e[0], fid, (cn[a], cn[b], cn[c]))
    return [v for v in cnt.values() if v]

def faces_where(nodes, bfaces, pred):
    out = []
    for eid, fid, tri in bfaces:
        pts = [nodes[n] for n in tri]
        if all(pred(p) for p in pts):
            c = [sum(p[i] for p in pts)/3 for i in range(3)]
            out.append((eid, fid, tri_area(*pts), c))
    return out

def nearest(nodes, q):
    return min(nodes, key=lambda n: (nodes[n][0]-q[0])**2 + (nodes[n][1]-q[1])**2 + (nodes[n][2]-q[2])**2)

def write_model(name, nodes, elems, mat, supports, dloads):
    """supports: [(node, (dofs...))]; dloads: [(eid, fid, p)]"""
    with open(os.path.join(W, name + '.inp'), 'w') as f:
        f.write('*NODE\n')
        for nid, (x, y, z) in nodes.items():
            f.write('%d,%.6f,%.6f,%.6f\n' % (nid, x, y, z))
        f.write('*ELEMENT,TYPE=C3D10,ELSET=EALL\n')
        for e in elems:
            f.write(','.join(str(v) for v in e) + '\n')
        f.write('*NSET,NSET=SUPP\n' + ','.join(str(n) for n, _ in supports) + '\n')
        c = MATS[mat]
        f.write('*MATERIAL,NAME=%s\n*ELASTIC,TYPE=ENGINEERING CONSTANTS\n' % mat)
        f.write('%g,%g,%g,%g,%g,%g,%g,%g\n%g,0.\n' % c)
        f.write('*SOLID SECTION,ELSET=EALL,MATERIAL=%s\n*BOUNDARY\n' % mat)
        for n, dofs in supports:
            for d in dofs:
                f.write('%d,%d,%d\n' % (n, d, d))
        f.write('*STEP\n*STATIC\n*DLOAD\n')
        for eid, fid, p in dloads:
            f.write('%d,P%d,%.6f\n' % (eid, fid, p))
        f.write('*NODE PRINT,NSET=SUPP\nRF\n*NODE FILE\nU\n*EL FILE\nS\n*END STEP\n')

def run_ccx(name):
    env = dict(os.environ)
    env['PATH'] = os.path.join(PPM, 'Solver') + os.pathsep + env['PATH']
    env['OMP_NUM_THREADS'] = str(max(1, (os.cpu_count() or 4) // 2))
    t0 = time.time()
    r = subprocess.run([CCX, '-i', name], cwd=W, env=env, capture_output=True, text=True, creationflags=0x08000000)
    with open(os.path.join(W, name + '_ccx.log'), 'w') as f:
        f.write(r.stdout[-20000:]); f.write(r.stderr[-5000:])
    L('ccx', name, 'rc', r.returncode, 'secs', round(time.time() - t0, 1))

def reactions(name):
    rf, on = [], False
    try:
        for line in open(os.path.join(W, name + '.dat')):
            if 'forces' in line:
                on = True; continue
            if on:
                p = line.split()
                if len(p) == 4:
                    rf.append([float(x) for x in p[1:]])
    except Exception:
        return None
    return [round(max(abs(r[i]) for r in rf), 3) for i in range(3)] if rf else None

def read_frd(fn):
    disp, stress, blk = {}, {}, None
    with open(fn) as f:
        for line in f:
            if line.startswith(' -4'):
                blk = 'U' if 'DISP' in line else ('S' if 'STRESS' in line else None); continue
            if line.startswith(' -3'):
                blk = None; continue
            if blk and line.startswith(' -1'):
                nid = int(line[3:13])
                n = (len(line.rstrip('\n')) - 13) // 12
                (disp if blk == 'U' else stress)[nid] = [float(line[13+12*i:25+12*i]) for i in range(n)]
    return disp, stress

def grid_near(points, cell):
    gset = {}
    for p in points:
        gset.setdefault(tuple(int(math.floor(v/cell)) for v in p), []).append(p)
    def near(q, d):
        k = tuple(int(math.floor(v/cell)) for v in q)
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for m in (-1, 0, 1):
                    for p in gset.get((k[0]+i, k[1]+j, k[2]+m), ()):
                        if (p[0]-q[0])**2 + (p[1]-q[1])**2 + (p[2]-q[2])**2 < d*d:
                            return True
        return False
    return near

def summarize(name, nodes, load_pts, sup_pts, regions):
    disp, S = read_frd(os.path.join(W, name + '.frd'))
    near_load = grid_near(load_pts, 1.0)
    near_sup = grid_near(sup_pts, 3.0)
    res = {'nodes': len(nodes), 'max_disp_mm': round(max(math.sqrt(u[0]**2+u[1]**2+u[2]**2) for u in disp.values()), 4),
           'support_reactions_max_N': reactions(name)}
    def metrics(ids):
        best = {k: (0.0, None) for k in ('vm', 'layer_shear', 'szz_tens', 'inplane_comp')}
        for nid in ids:
            s = S.get(nid)
            if not s:
                continue
            sxx, syy, szz, sxy, syz, szx = s[:6]
            vm = math.sqrt(0.5*((sxx-syy)**2+(syy-szz)**2+(szz-sxx)**2) + 3*(sxy**2+syz**2+szx**2))
            tl = math.sqrt(syz**2 + szx**2)
            c = 0.5*(sxx+syy); r = math.sqrt((0.5*(sxx-syy))**2 + sxy**2)
            for k, v in (('vm', vm), ('layer_shear', tl), ('szz_tens', szz), ('inplane_comp', -(c-r))):
                if v > best[k][0]:
                    best[k] = (v, nodes[nid])
        return {k: [round(v[0], 2), [round(c, 1) for c in v[1]] if v[1] else None] for k, v in best.items()}
    ids_ok = [n for n in nodes if not near_sup(nodes[n], 3.0)]                       # drop support points only
    ids_far = [n for n in ids_ok if not near_load(nodes[n], 1.0)]                    # also drop 1 mm at load faces
    res['peak_all'] = metrics(list(nodes))
    res['peak_excl_supports'] = metrics(ids_ok)
    res['peak_excl_supports_and_1mm_of_loads'] = metrics(ids_far)
    for rname, pred in regions.items():
        res['region_' + rname] = metrics([n for n in ids_ok if pred(nodes[n])])
        res['region_' + rname + '_off_load_faces'] = metrics([n for n in ids_far if pred(nodes[n])])
    return res

def link_case(results, tol=0.03):
    nodes, elems = read_inp(os.path.join(W, 'link_mesh.inp'))
    bf = boundary_faces(elems)
    L('link mesh', len(nodes), 'nodes', len(elems), 'elems', len(bf), 'boundary faces')
    zm, yf, hm = G['motor_pin_z'], G['mslot_half'], G['mslot_h']/2 + 0.02
    zj, xf, hj = G['jack_pin_z'], G['jslot_half'], G['jslot_h']/2 + 0.02
    # drive: bolt pushes +y on flank y=+4.95 (x>0) and -y on flank y=-4.95 (x<0)
    m1 = faces_where(nodes, bf, lambda p: abs(p[1]-yf) < tol and p[0] > 0 and abs(p[2]-zm) <= hm)
    m2 = faces_where(nodes, bf, lambda p: abs(p[1]+yf) < tol and p[0] < 0 and abs(p[2]-zm) <= hm)
    # reaction: jack bolt pushes +x on flank x=+4.17 (y>0) and -x on flank x=-4.17 (y<0)
    j1 = faces_where(nodes, bf, lambda p: abs(p[0]-xf) < tol and p[1] > 0 and abs(p[2]-zj) <= hj)
    j2 = faces_where(nodes, bf, lambda p: abs(p[0]+xf) < tol and p[1] < 0 and abs(p[2]-zj) <= hj)
    dl = []
    # each set of faces carries exactly half the torque: moment of uniform pressure about z = p * sum(A * arm)
    for fs, arm in ((m1, lambda c: c[0]), (m2, lambda c: -c[0])):
        p = (T/2) / sum(a*arm(c) for _, _, a, c in fs)
        dl += [(e, f, p) for e, f, _, _ in fs]; L('link drive set p', round(p, 3), 'area', round(sum(a for _, _, a, _ in fs), 1))
    for fs, arm in ((j1, lambda c: c[1]), (j2, lambda c: -c[1])):
        p = (T/2) / sum(a*arm(c) for _, _, a, c in fs)
        dl += [(e, f, p) for e, f, _, _ in fs]; L('link reaction set p', round(p, 3), 'area', round(sum(a for _, _, a, _ in fs), 1))
    # 3-2-1 supports on the outer surface mid-tube (z = 30), far from both slot pairs
    R = 25.99
    A = nearest(nodes, (R, 0, 30)); B = nearest(nodes, (-R, 0, 30)); C = nearest(nodes, (0, R, 30))
    sup = [(A, (1, 2, 3)), (B, (2, 3)), (C, (3,))]
    emap = {e[0]: e for e in elems}
    load_pts = [nodes[emap[e][1+k]] for e, f, _ in dl for k in FACES[f]]
    sup_pts = [nodes[n] for n, _ in sup]
    regs = {'jack_slots': lambda p: abs(p[2]-zj) < 12, 'motor_slots': lambda p: abs(p[2]-zm) < 12,
            'mid_tube': lambda p: 15 < p[2] < 40}
    for mat in MATS:
        name = 'link_' + mat
        write_model(name, nodes, elems, mat, sup, dl)
        run_ccx(name)
        results[name] = summarize(name, nodes, load_pts, sup_pts, regs)
        L(name, json.dumps(results[name]))
        json.dump(results, open(os.path.join(W, 'results.json'), 'w'), indent=1)

def hub_case(results, tol=0.03):
    nodes, elems = read_inp(os.path.join(W, 'hub_mesh.inp'))
    bf = boundary_faces(elems)
    L('hub mesh', len(nodes), 'nodes', len(elems), 'elems', len(bf), 'boundary faces')
    kx, br = G['key_half'], G['bore_r']
    ky0, ky1 = math.sqrt(br**2 - kx**2) - 0.05, G['key_top'] + 0.01
    z1, z0 = G['hub_top'] - 2.0, G['hub_top'] - 2.0 - G['key_len']
    # key pushes -x on flank x=-2.6 -> moment about z = +y * F
    kf = faces_where(nodes, bf, lambda p: abs(p[0]+kx) < tol and ky0 <= p[1] <= ky1 and z0 <= p[2] <= z1)
    if not kf:
        kf = faces_where(nodes, bf, lambda p: abs(p[0]-kx) < tol and ky0 <= p[1] <= ky1 and z0 <= p[2] <= z1); L('keyway: +x flank')
    Ak = sum(a for _, _, a, _ in kf)
    Mk = sum(a*c[1] for _, _, a, c in kf)
    # shaft push on the +x half of the bore (radial, so no moment about z); net +x force balances the key force
    bfc = faces_where(nodes, bf, lambda p: abs(math.hypot(p[0], p[1]) - br) < 0.05 and p[0] > 0.3 and abs(p[1]) <= 6.0 and z0 <= p[2] <= z1)  # symmetric about y=0 (keyway removes +y side)
    Sx = sum(a*c[0]/math.hypot(c[0], c[1]) for _, _, a, c in bfc)
    pk = T / Mk
    Fk = pk * Ak
    pb = Fk / Sx
    # reaction: cosine bearing on stub bolt hole (axis along X at y=0, z=zm)
    zm, rh = G['motor_pin_z'], G['stub_hole_r']
    hole = faces_where(nodes, bf, lambda p: abs(math.hypot(p[1], p[2]-zm) - rh) < 0.08 and abs(p[0]) < G['stub_r'] + 0.5)
    dl_h, Mh = [], 0.0
    for e, f, a, c in hole:
        ny = c[1]/math.hypot(c[1], c[2]-zm)
        w = max(0.0, -ny) if c[0] > 0 else max(0.0, ny)     # cos(theta) about the bearing direction
        if w > 0:
            dl_h.append((e, f, w)); Mh += a*w*c[0]*ny        # Fy = p*w*A*ny  ->  Mz = x*Fy
    p0 = T / abs(Mh)
    dl = [(e, f, pk) for e, f, _, _ in kf] + [(e, f, pb) for e, f, _, _ in bfc] + [(e, f, p0*w) for e, f, w in dl_h]
    L('hub key faces', len(kf), 'area', round(Ak, 1), 'p_key', round(pk, 2), 'F_key', round(Fk, 1),
      '| bore faces', len(bfc), 'p_bore', round(pb, 2), '| hole faces', len(dl_h), 'p0 cos-bearing', round(p0, 2))
    # 3-2-1 supports on the hub top face, away from the keyway (keyway is at +y)
    top = G['hub_top']
    A = nearest(nodes, (17, -3, top)); B = nearest(nodes, (-17, -3, top)); C = nearest(nodes, (0, -17, top))
    sup = [(A, (1, 2, 3)), (B, (2, 3)), (C, (3,))]
    emap = {e[0]: e for e in elems}
    load_pts = [nodes[emap[e][1+k]] for e, f, _ in dl for k in FACES[f]]
    sup_pts = [nodes[n] for n, _ in sup]
    hb = G['hub_base']
    regs = {'keyway': lambda p: p[1] > 5 and abs(p[0]) < 8 and p[2] > hb,
            'step_fillet': lambda p: abs(p[2]-hb) < 4,
            'stub_hole': lambda p: abs(p[2]-zm) < 9 and p[2] < hb - 3}
    for mat in MATS:
        name = 'hub_' + mat
        write_model(name, nodes, elems, mat, sup, dl)
        run_ccx(name)
        results[name] = summarize(name, nodes, load_pts, sup_pts, regs)
        results[name]['applied'] = {'p_key': round(pk, 2), 'F_key_N': round(Fk, 1), 'key_area_mm2': round(Ak, 1),
                                    'p_bore': round(pb, 2), 'p0_hole_cos': round(p0, 2)}
        L(name, json.dumps(results[name]))
        json.dump(results, open(os.path.join(W, 'results.json'), 'w'), indent=1)

def main():
    results = {}
    parts = ('link', 'hub') if ONLY == 'all' else (ONLY,)
    mesh_parts(parts)
    if 'link' in parts:
        link_case(results)
    if 'hub' in parts:
        hub_case(results)
    L('DONE')

if __name__ == '__main__':
    try:
        main()
    except Exception:
        L(traceback.format_exc())
