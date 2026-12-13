import sys, os, numpy as np, trimesh
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import skyfacet as sf, render as R
parts, info = sf.build(24)
k = info['k']
bed = trimesh.creation.box((250, 210, 1.0)); bed.apply_translation((0, 0, -0.5))
body = sf.to_trimesh(parts['body']); body.apply_translation((0, 40, 0))
scene = [(bed, R.flat(np.array([0.16, 0.16, 0.17]), 0.25))]
mm = parts['body'].to_mesh(); tri = np.array(mm.tri_verts); ri = np.array(mm.run_index); ro = np.array(mm.run_original_id)
fid = np.zeros(len(tri), int)
for j in range(len(ro)): fid[ri[j] // 3: ri[j + 1] // 3] = ro[j]
bt = trimesh.Trimesh(np.array(mm.vert_properties, float)[:, :3] + [0, 40, 0], tri, process=False)
blue = R.BLUE; black = R.BLACK
def body_col(c, n):
    col = np.tile(blue, (len(c), 1)); gl = np.full(len(c), 0.6)
    low = c[:, 2] < info['colour_change_z']; col[low] = black
    return col, gl
scene.append((bt, body_col))
w = sf.to_trimesh(parts['wheel'])
for i, x in enumerate((-75, -37, 1, 39)):
    t = w.copy(); t.apply_translation((x, -55, 0)); scene.append((t, R.flat(R.TYRE * 1.6, 0.3)))
a = sf.to_trimesh(parts['axle'])
for i, y in enumerate((-80, -90)):
    t = a.copy(); t.apply_translation((80 - 36.2 + 0, y + 0, 0)); t.apply_translation((-20, 0, 0)); scene.append((t, R.flat(R.STEEL, 0.5)))
print(R.render(scene, (230, -260, 260), (0, -5, 5), 'out/preview_print_plate.png', fov=30, ground=False))
