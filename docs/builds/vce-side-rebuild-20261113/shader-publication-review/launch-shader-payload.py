import subprocess,json,pathlib,hashlib
base=pathlib.Path('/srv/data1/tabor-build/linux-live-001/work')
parent=base/'mesa-native-constants-20261113-001';dest=base/'mesa-shader-payload-20261113-001'
assert not dest.exists()
print(pathlib.Path('/proc/meminfo').read_text().splitlines()[2]);print(subprocess.check_output(['docker','ps','--format','{{.Names}}'],text=True))
dest.mkdir()
for name in ['mesa-source','build','spe-cross.ini']:
 subprocess.run(['cp','-a','--reflink=auto',str(parent/name),str(dest/name)],check=True)
patches={'fix-aco-end-marker-publication.patch': '--- a/src/gallium/drivers/radeonsi/si_shader.c\n+++ b/src/gallium/drivers/radeonsi/si_shader.c\n@@ -1166,6 +1166,24 @@\n       unsigned data_size = bin[i]->code_size - bin[i]->exec_size;\n       if (data_size) {\n          memcpy(rx_ptr + data_offset, bin[i]->code_buffer + bin[i]->exec_size, data_size);\n+#if UTIL_ARCH_BIG_ENDIAN\n+         /* ACO puts five native s_code_end words after exec_size for full\n+          * shaders with append_endpgm. They precede the raw constant bytes;\n+          * the executable-prefix loop above does not cover them. Shader\n+          * parts include their markers in exec_size and are already encoded.\n+          */\n+         struct si_shader *owner = bin[i] == &shader->binary ? shader : shader->previous_stage;\n+         if (owner && bin[i] == &owner->binary &&\n+             (owner->selector->stage != MESA_SHADER_FRAGMENT || owner->is_monolithic)) {\n+            assert(data_size >= 5 * sizeof(uint32_t));\n+            const uint32_t *native = (const uint32_t *)(bin[i]->code_buffer + bin[i]->exec_size);\n+            uint32_t *gpu = (uint32_t *)(rx_ptr + data_offset);\n+            for (unsigned j = 0; j < 5; j++) {\n+               assert(native[j] == 0xbf9f0000u);\n+               gpu[j] = util_cpu_to_le32(native[j]);\n+            }\n+         }\n+#endif\n          data_offset += data_size;\n       }\n    }\n'}
for name,body in patches.items():
 p=dest/name;p.write_text(body)
 subprocess.run(['git','apply','--check',str(p)],cwd=dest/'mesa-source',check=True)
 subprocess.run(['git','apply',str(p)],cwd=dest/'mesa-source',check=True)
r=json.loads((parent/'receipt.json').read_text());argv=r['argv']
argv=[x.replace(str(parent),str(dest)).replace('tabor-mesa-native-constants-20261113-001','tabor-mesa-shader-payload-20261113-001') for x in argv]
argv[-1]='set -eu\nw=/work/radeonsi-aco-20261109-001\ntrap \'r=$?; echo "$r" > "$w/build.exit"\' EXIT\nninja -C "$w/build" -j2 > "$w/build.log" 2>&1\nDESTDIR="$w/output" ninja -C "$w/build" install > "$w/install.log" 2>&1\n'
p=subprocess.run(argv,capture_output=True,text=True);print(p.stdout,p.stderr)
r={'parent':str(parent),'target_gcc':r['target_gcc'],'patches':{n:hashlib.sha256(s.encode()).hexdigest() for n,s in patches.items()},'argv':argv,'status':'building' if p.returncode==0 else 'launch-failed','diagnostic_only':True,'render_fix_claimed':False}
(dest/'receipt.json').write_text(json.dumps(r,indent=2)+'\n');assert p.returncode==0
