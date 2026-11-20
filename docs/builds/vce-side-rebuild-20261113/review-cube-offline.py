from pathlib import Path
import json,re,ast,hashlib,subprocess,os,pwd
base=Path('/srv/data1/tabor-build/linux-live-001/work');w=base/'cube-shader-review-20261113-002';w.mkdir(exist_ok=False)
src=base/'kmscube-build-20261109-001/source/cube-smooth.c';s=src.read_text()
def shader(name):
 block=re.search(r'static const char \*'+name+r'\s*=\s*(.*?);\s*\n',s,re.S).group(1)
 return ''.join(ast.literal_eval(x) for x in re.findall(r'"(?:[^"\\]|\\.)*"',block))
def data(name):
 text=re.search(r'static const GLfloat '+name+r'\[\]\s*=\s*\{(.*?)\};',s,re.S).group(1)
 text=re.sub(r'//[^\n]*','',text)
 return [float(x.strip().rstrip('f')) for x in text.split(',') if x.strip()]
p,n,c=[data(x) for x in ['vVertices','vNormals','vColors']]
rows=[' '.join(map(str,p[i:i+3]+n[i:i+3]+c[i:i+3])) for i in range(0,72,3)]
test='[require]\nGL ES >= 2.0\nGLSL ES >= 1.00\n\n[vertex shader]\n'+shader('vertex_shader_source')+'\n[fragment shader]\n'+shader('fragment_shader_source')+'\n[vertex data]\nin_position/float/3 in_normal/float/3 in_color/float/3\n'+'\n'.join(rows)+'\n[test]\nuniform mat4 modelviewMatrix 1 0 0 0 0 1 0 0 0 0 1 0 0 0 -8 1\nuniform mat4 modelviewprojectionMatrix 1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1\nuniform mat3 normalMatrix 1 0 0 0 1 0 0 0 1\n'+''.join('draw arrays GL_TRIANGLE_STRIP '+str(i)+' 4\n' for i in range(0,24,4))
(w/'cube.shader_test').write_text(test);(w/'COPYING-cube-source').write_text(s[:s.index('#include')])
owner=pwd.getpwnam('owner');os.chown(w,owner.pw_uid,owner.pw_gid)
recipe=json.loads((base/'f2f-contract-20261109-001/offline-spe-run-023.json').read_text())['argv']
results=[]
for kind,lib in [('baseline',base/'native-vertex-contract-20261109-001/offline-spe-output/usr/lib'),('corrected',base/'f2f-contract-20261109-001/offline-spe-output/usr/lib')]:
 cap=w/kind;cap.mkdir();os.chown(cap,owner.pw_uid,owner.pw_gid)
 cmd=[]
 for x in recipe:
  x=x.replace('tabor-f2f-offline-spe-20261109-023','tabor-cube-offline-20261113-'+kind)
  x=x.replace(str(base/'f2f-contract-20261109-001/offline-spe-captures-023'),str(cap))
  x=x.replace(str(base/'f2f-contract-20261109-001/offline-spe-output/usr/lib'),str(lib))
  if x.endswith('/tests/sanity.shader_test'):x=str(w/'cube.shader_test')
  cmd.append(x)
 with (w/(kind+'.log')).open('wb') as f:r=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,timeout=60)
 text=(w/(kind+'.log')).read_text(errors='replace');errors=[line for line in text.splitlines() if any(t in line for t in ['ACO ERROR','never defined','Unimplemented','Failed to','shader_test:'])]
 result={'variant':kind,'exit':r.returncode,'compiler_errors':errors,'libgallium_sha256':hashlib.sha256((lib/'libgallium-25.0.7.so').read_bytes()).hexdigest(),'captures':len(list(cap.iterdir())),'gpu_execution':False}
 results.append(result);print(json.dumps(result),flush=True)
(w/'result.json').write_text(json.dumps(results,indent=2)+'\n')
