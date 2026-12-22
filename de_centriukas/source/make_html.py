from pathlib import Path
import gzip,base64,json
p=Path('output/viewer_shell.html').read_text()
d=Path('output/viewer_data.json').read_bytes()
s=base64.b64encode(gzip.compress(d,compresslevel=7,mtime=0)).decode()
parts=[s[i:i+900000] for i in range(0,len(s),900000)]
js=Path('viewer.js').read_text()
lib=Path('pako_inflate.js').read_text()
html=p+'<script>'+lib+'</script><script>(async()=>{const parts='+json.dumps(parts,separators=(',',':'))+';const chunks=parts.map(atob);const bytes=new Uint8Array(chunks.reduce((n,c)=>n+c.length,0));let off=0;for(const c of chunks){for(let i=0;i<c.length;i++)bytes[off++]=c.charCodeAt(i)};const data=JSON.parse(window.centriukasInflate(bytes,{to:"string"}));window.centriukasData=data.meta;\n'+js+'\n})().catch(err=>{console.error(err);document.getElementById("ready").textContent="Nepavyko paleisti modelio: "+err.message});</script></body></html>'
Path('output/index.html').write_text(html,encoding='utf-8')
