import json, pathlib, subprocess, sys, tempfile, time, statistics
with tempfile.TemporaryDirectory() as tmp:
    path=pathlib.Path(tmp)
    (path/'biome.json').write_text(json.dumps({'linter':{'domains':{'project':'all'}}}))
    for i in range(6000):
        (path/f'src{i}.js').write_text(f'export const value = {i};\n')
    for flag in ['--skip=project','--only=suspicious/noDebugger']:
        samples={k:[] for k in ['before','after']}
        for j in range(4):
            for name in list(samples)[::1 if j%2==0 else -1]:
                exe=pathlib.Path(name).resolve()
                start=time.perf_counter()
                p=subprocess.run([exe,'check',flag,'src42.js'],cwd=tmp,capture_output=True,text=True)
                elapsed=time.perf_counter()-start
                if p.returncode: raise RuntimeError(p.stdout+p.stderr)
                assert 'Checked 1 file' in p.stdout+p.stderr
                if j: samples[name].append(round(elapsed,4))
        print('MEASURE',flag,samples,{k: statistics.median(v) for k,v in samples.items()})
