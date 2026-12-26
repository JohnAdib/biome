import json,pathlib,subprocess,tempfile,time,statistics
for width in [64,256,1024]:
    with tempfile.TemporaryDirectory() as tmp:
        path=pathlib.Path(tmp)
        (path/'biome.json').write_text(json.dumps({'linter':{'rules':{'recommended':False}}}))
        entries=[f'entry{i}.ts' for i in range(24)]
        for e in entries:
            (path/e).write_text('import "./hub.ts";\nexport type Entry = string;\n')
        (path/'types.ts').write_text(''.join(f'export type {{ Entry as Entry{i} }} from "./{e}";\n' for i,e in enumerate(entries)))
        (path/'hub.ts').write_text(''.join(f'import "./leaf{i}.ts";\n' for i in range(width)))
        for i in range(width):
            (path/f'leaf{i}.ts').write_text('import type { Entry0 } from "./types.ts";\nexport type Leaf = Entry0;\n')
        def run(name,targets):
            exe=pathlib.Path(name).resolve()
            start=time.perf_counter()
            r=subprocess.run([exe,'lint','--only=suspicious/noImportCycles','--colors=off',*targets],cwd=tmp,capture_output=True,text=True,timeout=120)
            return time.perf_counter()-start,r
        samples={k:[] for k in ['before','after']}
        for j in range(6):
            for name in list(samples)[::1 if j%2==0 else -1]:
                elapsed,p=run(name,entries)
                assert p.returncode==0 and 'Checked 24 files' in p.stdout+p.stderr and 'part of a cycle' not in p.stdout+p.stderr, (p.stdout+p.stderr)[:500]
                if j: samples[name].append(round(elapsed,4))
        print('MEASURE',width,samples,{k: statistics.median(v) for k,v in samples.items()},flush=True)
        with (path/'hub.ts').open('a') as f:f.write('import "./entry0.ts";\n')
        first=run('before',entries[:1])[1]
        second=run('after',entries[:1])[1]
        assert first.returncode==second.returncode
        assert 'This import is part of a cycle' in first.stderr and first.stderr==second.stderr,(first.stderr,second.stderr)
        print('IDENTICAL cycle diagnostic',width)
