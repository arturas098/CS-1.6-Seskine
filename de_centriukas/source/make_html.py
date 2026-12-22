from pathlib import Path
import gzip,base64,json
p=Path('output/viewer_shell.html').read_text()
d=Path('output/viewer_data.json').read_bytes()
s=base64.b64encode(gzip.compress(d,compresslevel=7,mtime=0)).decode()
js=Path('viewer.js').read_text()
html=p+'<script>(async()=>{const packed='+json.dumps(s)+';const input=Uint8Array.from(atob(packed),c=>c.charCodeAt(0));const raw=await new Response(new Blob([input]).stream().pipeThrough(new DecompressionStream("gzip"))).text();const data=JSON.parse(raw);window.centriukasData=data.meta;\n'+js+'\n})().catch(err=>{console.error(err);document.getElementById("ready").textContent="Nepavyko paleisti modelio: "+err.message});</script></body></html>'
Path('output/index.html').write_text(html,encoding='utf-8')
