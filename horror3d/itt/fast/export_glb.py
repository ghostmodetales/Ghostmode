"""Export one EP02 place (built by ep02.py, nothing rendered) to a GLB for the Three.js fast renderer.
Output stays in /home/user/softgb_private/fast (it contains the SoftGB meshes/textures: never commit)."""
import sys, os, runpy, time
HERE = os.path.dirname(os.path.abspath(__file__)); EP = os.path.join(HERE, '..', 'ep02')
PLACE = sys.argv[sys.argv.index('--') + 1]
OUT = '/home/user/softgb_private/fast'; os.makedirs(OUT, exist_ok=True)
sys.argv = [os.path.join(EP, 'ep02.py'), '--', '--place', PLACE, '--list', '1']
try: runpy.run_path(os.path.join(EP, 'ep02.py'), run_name='__main__')
except SystemExit: pass
import bpy
sc = bpy.context.scene; sc.frame_set(30)
t = time.time()
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, PLACE + '_static.glb'), export_format='GLB', export_apply=True,
                          export_animations=False, export_lights=True, export_cameras=False, export_yup=True,
                          export_image_format='JPEG', export_jpeg_quality=90)
print('EXPORT %.1fs' % (time.time() - t), os.path.getsize(os.path.join(OUT, PLACE + '_static.glb')) // 1024, 'KB')
