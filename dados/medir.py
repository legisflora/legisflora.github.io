import json,re,sys,zipfile,collections
from pathlib import Path
regs={}
for arq in sorted(Path(sys.argv[1]).rglob('*')):
    if arq.suffix=='.zip':
        z=zipfile.ZipFile(arq); ds=[json.load(z.open(i)) for i in z.infolist() if i.filename.endswith('.json')]
    elif arq.suffix=='.json': ds=[json.load(open(arq))]
    else: continue
    for d in ds:
        for x in d: regs[(arq.parent.name,x['id'])]=x
    print(arq, arq.stat().st_size>>20,'MB',sum(map(len,ds)))
c=collections.Counter(); t=collections.Counter()
for (o,_),x in regs.items(): c[o,x['siglaClasse']]+=1; t[o,x['siglaClasse']]+=len(x['ementa'] or '')
for k,n in c.most_common(45): print(k,n,t[k]>>10,'KB')
uf=collections.defaultdict(collections.Counter)
UFS='AC|AL|AP|AM|BA|CE|DF|ES|GO|MA|MT|MS|MG|PA|PB|PR|PE|PI|RJ|RN|RS|RO|RR|SC|SP|SE|TO'
pad=re.compile(r'\b(REsp|RESP)\s*(?:n[.ºo°]*\s*)?([\d.]{5,10})\s*(?:/|-|–)\s*('+UFS+r')\b')
amostra=[]
for x in regs.values():
    s=' '.join(json.dumps(x.get(k),ensure_ascii=False) if x.get(k) else '' for k in('jurisprudenciaCitada','acordaosSimilares','ementa','notas','informacoesComplementares','decisao'))
    if x.get('jurisprudenciaCitada') and len(amostra)<4: amostra.append(json.dumps(x['jurisprudenciaCitada'],ensure_ascii=False)[:500])
    if x.get('acordaosSimilares') and len(amostra)<8: amostra.append(json.dumps(x['acordaosSimilares'],ensure_ascii=False)[:400])
    for m in pad.finditer(s): uf[m[2].replace('.','')][m[3]]+=1
print('\n'.join(amostra))
rs=[x for x in regs.values() if x['siglaClasse']=='REsp']
print('REsp',len(rs),'numeros',len({x['numeroProcesso'] for x in rs}),'com UF',sum(x['numeroProcesso'] in uf for x in rs),'conflito',sum(len(uf.get(x['numeroProcesso'],()))>1 for x in rs))
print('datas',collections.Counter((x['dataDecisao'] or '')[:4] for x in rs).most_common(40))
print(collections.Counter(re.sub(r'\d','9',x['dataPublicacao'] or '')[:40] for x in regs.values()).most_common(12))
for n in('984106','1612887','871172'): print(json.dumps([x for x in rs if x['numeroProcesso']==n],ensure_ascii=False)[:3500])
