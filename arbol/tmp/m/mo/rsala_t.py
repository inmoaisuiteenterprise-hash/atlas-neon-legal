# rsala2.py muestras: fotogramas clave de la sala (todos mientras se mueve la tapa; 1 de cada 3 cuando solo se mueve la cámara) y su geometría
import sys, json, os, time; mu = int(sys.argv[1]); sys.argv = ['x']; exec(open('/home/user/desp/codigo/sala_n.py').read().rsplit('if __name__', 1)[0])
D = '/home/user/desp/r/'; N, m0, m1 = 240, 116, 174; ll = sorted(set(range(0, m1 + 1)) | set(range(m1, N, 3)) | set(range(66, 107)) | {0, N - 1}); BASE = base(mu, 100); s, cam = BASE; f = sala(); s.render.use_persistent_data = True; C = {}; F = []
for k in range(N): p, R_, _ = CA.mesa(k / 30); e = np.eye(4); e[:3, :3] = R_; e[:3, 3] = p; C[k] = e.tolist(); F.append(float(CA.LENTE(k / 30)))
open(D+'cam_nuevo.json','w').write(json.dumps(dict(llenos=ll, N=N, m0=m0, lente=F, cam=C)))
def tris(T, out):
    if os.path.exists(out): return
    f(T); [setattr(o, 'hide_viewport', o.hide_render) for o in bpy.data.objects]; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); dg.update(); TT = []
    for q in dg.object_instances:
        o = q.object
        if o.type not in ('MESH', 'CURVE', 'FONT') or q.object.original.hide_render: continue
        m4 = np.array(q.matrix_world); me = o.to_mesh()
        if me is None or not len(me.vertices): continue
        me.calc_loop_triangles(); V = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3) @ m4[:3, :3].T + m4[:3, 3]; t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', t); TT.append(V[t].reshape(-1, 9).astype(np.float32)); o.to_mesh_clear()
    T_ = np.concatenate(TT); T_.tofile(out); print('tris', len(T_), flush=True); [setattr(o, 'hide_viewport', False) for o in bpy.data.objects]
tris(0., D + 'tris0.bin'); tris(7.0, D + 'tris1.bin')
ll = [41] + [k for k in ll if not os.path.exists(f'{D}c{k:04d}.png')]
if 1:
    pass
for k in sorted(ll, key=lambda k: (k not in (0, 65, 133, 173), k % 12 != 1, k)):
    o = f'{D}c{k:04d}.png' if k!=41 else D+'prueba41.png'
    if os.path.exists(o): continue
    a = time.time(); f(k / 30); s.cycles.seed = 7; s.render.filepath = D + 'tmp.png'; bpy.ops.render.render(write_still=True); os.rename(D + 'tmp.png', o); print('F', k, round(time.time() - a, 1), flush=True)
