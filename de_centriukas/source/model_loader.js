/* V01 model loading; small parallel chunks, integrity checks, direct gzip inflate,
   and descriptive recovery UI. No external runtime/network dependencies. */
(() => {
 const manifest=/* ASSET_MANIFEST */[];
 const REV='20261222-loader2', partCount=manifest.length-1;
 const fail=(err)=>{
   const el=document.getElementById('ready');
   el.hidden=false;
   el.replaceChildren();
   const panel=document.createElement('div'),title=document.createElement('strong'),message=document.createElement('p'),retry=document.createElement('button');
   title.textContent='Nepavyko užkrauti žemėlapio.';
   message.textContent=err.message || String(err);
   retry.type='button';retry.textContent='Bandyti dar kartą';
   retry.style.cssText='padding:12px 18px;border-radius:10px;background:#1d3736;color:white;font-weight:bold';
   retry.onclick=()=>{const url=new URL(location.href);url.searchParams.set('retry',Date.now().toString());location.replace(url.href)};
   panel.append(title,message,retry);el.append(panel);
   console.error('V01 loader:',err);
 };
 window.centriukasLoadFailed=fail;
 function checksum(s){
   let h=2166136261;
   for(let i=0;i<s.length;i++)h=Math.imul(h^s.charCodeAt(i),16777619);
   return h>>>0;
 }
 function status(msg){const el=document.getElementById('ready');if(el)el.textContent=msg}
 const get=(i)=>i===partCount?window.MONO35_PATCH:window.v01Parts[i];
 const clear=(i)=>{if(i===partCount)delete window.MONO35_PATCH;else delete window.v01Parts[i]};
 function verify(i){const p=get(i),f=manifest[i];return typeof p==='string'&&p.length===f.length&&checksum(p)===f.hash;}
 function requestPart(i,attempt){
   return new Promise((resolve,reject)=>{
     const script=document.createElement('script');
     const f=manifest[i];
     // A new query after a failed transfer defeats cached partial responses.
     const version=REV+(attempt?'&retry='+Date.now()+'-'+attempt:'');
     script.src='assets/'+f.file+'?rev='+version;
     let done=false,timer=null;
     const finish=(error)=>{
       if(done)return;done=true;clearTimeout(timer);script.onload=script.onerror=null;script.remove();
       if(error)reject(new Error(f.file+': '+error));else resolve();
     };
     script.onload=()=>finish(verify(i)?null:'duomenų patikra nepavyko');
     script.onerror=()=>finish('failo nepavyko atsisiųsti');
     timer=setTimeout(()=>finish('baigėsi įkėlimo laikas'),35000);
     document.head.append(script);
   });
 }
 let loaded=0;
 async function loadPart(i){
   let error;
   for(let attempt=0;attempt<3;attempt++){
     if(verify(i))return;
     clear(i);
     try{await requestPart(i,attempt);return}
     catch(e){error=e;status('Kartojamas modelio dalies įkėlimas… ('+(loaded+1)+'/'+manifest.length+')')}
   }
   throw error;
 }
 // Convert each base64 part directly into its own slice of a preallocated
 // Uint8Array. No giant concatenated string or Uint8Array.from() allocations.
 function decodeParts(parts){
   let n=0;
   for(const p of parts)n+=p.length/4*3-(p.endsWith('==')?2:p.endsWith('=')?1:0);
   const out=new Uint8Array(n);let off=0;
   for(const p of parts){
     const binary=atob(p);
     for(let j=0;j<binary.length;j++)out[off++]=binary.charCodeAt(j);
   }
   if(off!==n)throw Error('Modelio duomenų dydis nesutampa.');
   return out;
 }
 function unpack(buf,label){
   try{
     return JSON.parse(window.centriukasInflate(buf,{to:'string'}));
   }catch(e){throw Error(label+' – nepavyko išskleisti duomenų: '+(e.message||e))}
 }
 window.loadCentriukasModel=async()=>{
   if(!partCount)throw Error('Nėra modelio failų sąrašo.');
   window.v01Parts=[];delete window.MONO35_PATCH;
   loaded=0;let next=0;
   status('Kraunamas Šeškinės centro modelis… 0/'+manifest.length);
   const jobs=Array.from({length:3},async()=>{
     while(next<manifest.length){let i=next++;await loadPart(i);loaded++;status('Kraunamas modelis… '+loaded+'/'+manifest.length)}
   });
   await Promise.all(jobs);
   status('Paruošiami 3D duomenys…');
   let base=decodeParts(window.v01Parts);window.v01Parts=[];
   let patchBytes=decodeParts([window.MONO35_PATCH]);delete window.MONO35_PATCH;
   let data=unpack(base,'Žemėlapis');base=null;
   const mp=unpack(patchBytes,'Monolitas');patchBytes=null;
   data.meshes=data.meshes.filter(x=>x.group!==mp.removeGroup).concat(mp.meshes);
   Object.assign(data.textures,mp.textures);data.meta.playable=mp.playable;data.meta.details=mp.details;data.meta.obstacles=mp.obstacles;
   data.meta.buildings=data.meta.buildings.map(x=>x.id===mp.building.id?mp.building:x);
   status('Kuriamas 3D vaizdas…');
   return data;
 };
})();
