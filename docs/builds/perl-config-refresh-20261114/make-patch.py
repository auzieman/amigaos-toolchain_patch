from pathlib import Path
import json,re,hashlib,difflib,subprocess,tarfile
b=Path('/srv/data1/tabor-build/linux-live-001');w=b/'work/perl-native-config-probe-20261114-001'
r=json.loads((w/'receipt.json').read_text());assert r['status']=='measured-configs-require-review'
q=w/'refreshed-cross';q.mkdir(exist_ok=True)
sdk='/srv/data1/tabor-shared-sdk/26ffb70b80ed99a56a5a8f091efb40162d61786ed00a0e138dea90228c746f3f/usr/lib/tabor-spe-toolchain'
configs={}
for flavour in ['static','shared','debug']:
 p=w/'source'/('build-'+flavour)/'config.sh';raw=p.read_text();assert hashlib.sha256(p.read_bytes()).hexdigest()==r['flavours'][flavour]['config_sha256']
 vals=dict(re.findall("^([a-zA-Z0-9_]+)='(.*)'$",raw,re.M))
 expected={'version':'5.40.1','gccversion':'14.2.0','ptrsize':'4','intsize':'4','longsize':'4','ivsize':'8','nvsize':'8','longdblsize':'16','byteorder':'87654321','i_db':'define','i_gdbm':'define'}
 for k,v in expected.items():assert vals[k]==v,(flavour,k,vals[k])
 assert '__SPE__=1' in vals['cppsymbols'] and '__NO_FPRS__=1' in vals['cppsymbols'] and '__x86_64__' not in vals['cppsymbols']
 s=raw.replace(str(w/'probe-sysroot'),'').replace(str(w/'source'),'/dummy/build/dir').replace(sdk,'/usr/lib/tabor-spe-toolchain')
 for key,value in {'cf_by':'Debian','cf_email':'perl@packages.debian.org','myhostname':'localhost','mydomain':'','myuname':'linux localhost 6.12.0 #1 smp debian 6.12.0 ppc gnulinux '}.items():s=re.sub("^"+key+"='.*'$",key+"='"+value+"'",s,flags=re.M)
 s=re.sub(r'^# Configured by.*$', '# Configured by     : Debian',s,flags=re.M)
 s=re.sub(r'^# Target system.*$', '# Target system     : linux localhost 6.12.0 ppc gnulinux',s,flags=re.M)
 assert '/srv/' not in s and '/home/owner' not in s
 configs[flavour]=s
(q/'config.sh.static').write_text(configs['static']+'# Generated from measured GCC14 SPE5 Perl 5.40.1 Configure probes; see docs/builds/perl-config-refresh-20261114.\n')
for flavour in ['shared','debug']:
 target=configs[flavour]
 patch=''.join(difflib.unified_diff((q/'config.sh.static').read_text().splitlines(True),target.splitlines(True),fromfile='config.sh.static',tofile='config.sh.'+flavour,n=0))
 (q/('config.sh.'+flavour+'.patch')).write_text(patch)
 test=q/('test-'+flavour);test.mkdir(exist_ok=True);(test/'config.sh').write_bytes((q/'config.sh.static').read_bytes())
 subprocess.run(['patch','config.sh',str(q/('config.sh.'+flavour+'.patch'))],cwd=test,check=True,capture_output=True)
 assert (test/'config.sh').read_text()==target
f=b/'work/port-netinstall-base-20261113-002-desktop-services-perl/sources/perl_5.40.1-6+deb13u1.debian.tar.xz'
chunks=[]
with tarfile.open(f) as t:
 for name in ['config.sh.static','config.sh.shared.patch','config.sh.debug.patch']:
  path='debian/cross/powerpcspe/'+name;old=t.extractfile(path).read().decode();new=(q/name).read_text()
  chunks.append(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='a/'+path,tofile='b/'+path)))
p=q/'0001-refresh-spe-config-for-perl-5.40.patch';p.write_text(''.join(chunks))
(q/'receipt.json').write_text(json.dumps({'status':'generated-cross-configs-reviewed-patch-roundtrip-passed','probe_receipt_sha256':hashlib.sha256((w/'receipt.json').read_bytes()).hexdigest(),'checks':expected,'patch_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'normalizations':'Probe sysroot to target filesystem; source paths to Debian dummy directory; SDK to clean-root location; generic build identities; no feature answers overridden'},indent=2))
print('SPE config patch generated; both flavour patches verified',p.stat().st_size)
