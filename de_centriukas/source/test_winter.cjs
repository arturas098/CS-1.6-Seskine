const fs=require('fs'),vm=require('vm');let data=JSON.parse(fs.readFileSync('output/viewer_data.json'));let ctx={data,THREE:{},document:{},window:{},atob:s=>Buffer.from(s,'base64').toString('binary'),console};vm.createContext(ctx);vm.runInContext(fs.readFileSync('viewer.js','utf8').split("let mode='orbit'")[0],ctx);let c=ctx.window.centriukasCollision,m=data.meta;
let failed=[];for(let b of m.buildings.filter(b=>b.inside_playable&&!b.open_canopy))if(!c.blocked(...b.center))failed.push(b.id);console.log('Solid buildings',m.buildings.filter(b=>b.inside_playable&&!b.open_canopy).length,'fail',failed);
for(let key of ['bus','fountain']){let [x,z]=m.details[key].center;console.log(key,'playable',c.playable(x,z),'collider',c.blocked(x,z)?.id)}
let a=m.ramp.points;for(let [aa,bb] of [[a[0],a.at(-1)],[a.at(-1),a[0]]]){let p={x:aa[0],z:aa[1],y:aa[2],level:'ramp'},arr=aa===a[0]?a:[...a].reverse();let n=0;for(let q of arr.slice(1)){c.move(p,q[0]-p.x,q[1]-p.z);if(Math.hypot(p.x-q[0],p.z-q[1])<.6)n++;}
console.log('ramp direction reached',n,'/',a.length-1,'end error',Math.hypot(p.x-bb[0],p.z-bb[1]),p)}
console.log('details',m.details);if(failed.length)process.exit(1);
