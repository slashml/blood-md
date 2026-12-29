import subprocess,json,re,urllib.request,pathlib
out=pathlib.Path('capture')
css=json.load(open('fixture/build-manifest.json'))['assets']['styles.css']
rows=[]
for path in ['/demo',css]:
 for i in range(6):
  for port in ([8101,8102] if i%2==0 else [8102,8101]):
   url=f'http://127.0.0.1:{port}'+path
   assert urllib.request.urlopen(url).read()==pathlib.Path('fixture'+('/demo/index.html' if path=='/demo' else path)).read_bytes()
   raw=subprocess.check_output(['wrk','-t1','-c8','-d2s','--latency','-s','quantiles.lua',url],text=True)
   assert 'errors' not in raw and 'Non-2xx' not in raw,raw
   row=[path,port,i,float(re.search(r'Requests/sec:\s+([\d.]+)',raw)[1]),*map(float,re.search(r'tails (\d+) (\d+)',raw).groups())]
   print(row,flush=True)
   rows.append(row)
   (out/'wrk.json').write_text(json.dumps(rows))
