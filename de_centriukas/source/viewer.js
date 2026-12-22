const $=s=>document.getElementById(s),T=THREE,M=Math,clamp=(n,a,b)=>M.max(a,M.min(b,n)),m=data.meta;
const decode=(s,Type)=>{let b=atob(s),a=new Uint8Array(b.length);for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);return new Type(a.buffer)};
const gh=decode(m.ground_grid.p,Float32Array),nx=m.ground_grid.nx,ny=m.ground_grid.ny,wx=m.width_m/2,wz=m.height_m/2;
function ground(x,z){let a=clamp((x+wx)/(2*wx)*(nx-1),0,nx-1),b=clamp((wz-z)/(2*wz)*(ny-1),0,ny-1),i=M.min(nx-2,M.floor(a)),j=M.min(ny-2,M.floor(b)),u=a-i,v=b-j;return gh[j*nx+i]*(1-u)*(1-v)+gh[j*nx+i+1]*u*(1-v)+gh[(j+1)*nx+i]*(1-u)*v+gh[(j+1)*nx+i+1]*u*v}
function ring(x,z,r){let yes=false;for(let i=0,j=r.length-1;i<r.length;j=i++){const a=r[i],b=r[j];if((a[1]>z)!=(b[1]>z)&&x<(b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0])yes=!yes}return yes}
function inPoly(x,z,p){return ring(x,z,p[0])&&!p.slice(1).some(r=>ring(x,z,r))}
function inShape(x,z,s){return s.some(p=>inPoly(x,z,p))}
function segment(x,z,a,b){let dx=b[0]-a[0],dz=b[1]-a[1],t=clamp(((x-a[0])*dx+(z-a[1])*dz)/(dx*dx+dz*dz||1),0,1);return {t,d:M.hypot(x-a[0]-dx*t,z-a[1]-dz*t)}}
function distance(x,z,p){let d=Infinity;for(let r of p)for(let i=0;i<r.length;i++)d=M.min(d,segment(x,z,r[i],r[(i+1)%r.length]).d);return d}
const buildingBounds=m.buildings.filter(b=>!b.open_canopy).map(b=>{let v=b.geometry.flat(2);return {b,minx:M.min(...v.map(p=>p[0])),maxx:M.max(...v.map(p=>p[0])),minz:M.min(...v.map(p=>p[1])),maxz:M.max(...v.map(p=>p[1]))}});
const R=.31;
const obstacleBounds=(m.obstacles||[]).map(o=>{let v=o.poly.flat(1);return {o,minx:M.min(...v.map(p=>p[0])),maxx:M.max(...v.map(p=>p[0])),minz:M.min(...v.map(p=>p[1])),maxz:M.max(...v.map(p=>p[1]))}});
function blocked(x,z,r=R,y=null){for(let q of buildingBounds){if(x<q.minx-r||x>q.maxx+r||z<q.minz-r||z>q.maxz+r)continue;if(q.b.geometry.some(p=>inPoly(x,z,p)||distance(x,z,p)<r))return q.b;}for(let q of obstacleBounds){if(x<q.minx-r||x>q.maxx+r||z<q.minz-r||z>q.maxz+r||y!==null&&(y>q.o.hi+.2||y+1.65<q.o.lo))continue;if(inPoly(x,z,q.o.poly)||distance(x,z,q.o.poly)<r)return q.o;}return null}
function playable(x,z,r=R){return m.playable.some(p=>inPoly(x,z,p)&&distance(x,z,p)>=r)}
function bh(x,z){let t=segment(x,z,m.bridge.a,m.bridge.b).t;return m.bridge.hA*(1-t)+m.bridge.hB*t}
const t=m.tunnel;
function stairAt(x,z,margin=0){let best=null;for(let s of t.stairs){let q=segment(x,z,s.a,s.b);if(q.d<2.1-margin&&inShape(x,z,s.poly)&&(!best||q.d<best.d))best={y:s.top+(s.floor-s.top)*q.t,t:q.t,s,d:q.d};}return best;}
function tunnelAt(x,z){let q=segment(x,z,t.centerline[0],t.centerline[1]);let inside=(t.walkable||t.shape).some(p=>inPoly(x,z,p)&&distance(x,z,p)>=R*.75);return inside&&(q.d<2.2&&(inShape(x,z,t.shape)||q.d<1.6)||(t.landings||[]).some(p=>inPoly(x,z,p)))}
function rampAt(x,z,margin=0){let a=m.ramp?.points||[],best=null;for(let i=0;i<a.length-1;i++){let p=a[i],q=a[i+1],s=segment(x,z,p,q);if(s.d>m.ramp.width_m/2-margin)continue;if(!best||s.d<best.d)best={y:p[2]*(1-s.t)+q[2]*s.t,d:s.d,t:s.t,i};}return best;}
// Walkable original monolith: coordinates are in the source building's frame.
const ma=m.details?.monolith_access;
function ml(x,z){let a=x-ma.origin[0],b=z-ma.origin[1],d=ma.u[0]*ma.v[1]-ma.u[1]*ma.v[0];return [(a*ma.v[1]-b*ma.v[0])/d,(b*ma.u[0]-a*ma.u[1])/d]}
function mw(u,v){return [ma.origin[0]+u*ma.u[0]+v*ma.v[0],ma.origin[1]+u*ma.u[1]+v*ma.v[1]]}
function monFloor(x,z,level){
 if(!ma)return null;let [u,v]=ml(x,z),a=ma.a,b=ma.b,c=ma.c,f=ma.base;
 if(level==='monoRoof'){
  let y=null;
  if(u>-4.29&&u<-2.18&&((v>-.77&&v<1.04)||(v>2.12&&v<4.4)))y=a;
  else if(v>6.56&&v<8.51&&u>-4.5&&u<1.43)y=a+(c-a)*clamp(M.ceil((u+4.5)/.31)/19,0,1);
  else if(v>5.47&&v<=6.56&&u>-.12&&u<1.39)y=c;
  else if(v>1.92&&v<6.12&&u>4.22&&u<5.97)y=b+(a-b)*clamp(M.ceil((v-2)/.25)/16,0,1);
  else if(u>-3.83&&u<3.83&&v>-5.73&&v<5.77&&!(M.abs(u)>1.87&&M.abs(v)>3.72))y=c;
  else if(u>-10.49&&u<5.65&&v<13.52&&(v>6.05||u<-4.28&&v>-1.55))y=a;
  else if(u<10.49&&u>-5.65&&v>-13.52&&(v<-6.05||u>4.28&&v<1.65))y=b;
  // Continuous link between the actual top stair and the terrace.
  if(y===null&&u>=-.05&&u<1.39&&v>=5.45&&v<6.70)y=c;
  if(y===null&&u>-4.65&&u<-3.8&&v>6.2&&v<8.5)y=a;
  return y===null?null:{y,level:'monoRoof'};
 }
 if(level==='ikiRoof'){
  let b=m.buildings.find(o=>o.id===ma.iki);if(!inShape(x,z,b.geometry)||!b.geometry.some(p=>inPoly(x,z,p)&&distance(x,z,p)>.45))return null;
  let y=b.roof_abs_m-m.vertical_datum_base_m;
  for(let p of b.roof_patches)if(inShape(x,z,p.geometry))y=M.max(y,p.height_abs_m-m.vertical_datum_base_m);
  return {y,level:'ikiRoof'}
 }
 if(u>=-14.44&&u<-12.44&&v>.97&&v<3.05){return {y:f+(.86+M.floor((u+14.44)/.333)*.166-ma.oldBase)*ma.scale,level:'monoLobby'}}
 if(u>=-12.44&&u<-9.05&&M.abs(v-1.97)<.89||
    u>=-9.05&&u<-4.4&&v>-.93&&v<4.62||
    u>=-4.4&&u<-2.18&&(v>-.79&&v<1.03||v>2.12&&v<4.4))return {y:f,level:'monoLobby'};
 return null;
}

function floorAt(x,z,oldY,level){
 let mf=monFloor(x,z,level);
 if(mf)return mf;
 if(level==='monoRoof'||level==='ikiRoof'||level==='monoLift'||level==='monoZip')return null;

 let g=ground(x,z),ps=m.plaza_steps;
 if(ps&&inShape(x,z,ps.geometry)){let q=segment(x,z,ps.a,ps.b);return {y:ps.bottom+(ps.top-ps.bottom)*q.t,level:'plazaSteps'}}
 let s=stairAt(x,z,R*.65),tu=tunnelAt(x,z),br=inShape(x,z,m.bridge.poly),b=bh(x,z);
 if(s&&((level==='tunnel'||level==='stairs')&&M.abs(oldY-s.y)<.72||s.t<.15||M.abs(oldY-s.y)<.65))return {y:s.y,level:'stairs'};
 if(tu&&(level==='tunnel'||level==='stairs'||M.abs(oldY-t.floor)<.55))return {y:t.floor,level:'tunnel'};
 if(level==='tunnel'||level==='stairs'){
   if(!s&&!tu&&M.abs(g-oldY)<.65&&oldY>t.floor+1.6)return {y:g,level:'ground'};
   if(level==='stairs'&&!s&&!tu&&M.abs(g-oldY)<.85)return {y:g,level:'ground'};
   return null;
 }
 let ra=rampAt(x,z,R*.65);
 if(ra&&(level==='ramp'||M.abs(oldY-ra.y)<.65))return {y:ra.y,level:'ramp'};
 if(level==='ramp'&&!ra&&M.abs(g-oldY)>.65)return null;
 if(br&&(level==='bridge'||M.abs(oldY-b)<1.1))return {y:b,level:'bridge'};
 if(level==='bridge'&&!br&&M.abs(g-oldY)>1.05)return null;
 if(stairAt(x,z)&&!s)return null; // stair retaining wall
 if(s&&M.abs(g-s.y)>1.1)return null; // cannot drop through the side
 return {y:g,level:'ground'};
}
function valid(x,z,oldY,level){if(!playable(x,z))return null;const n=floorAt(x,z,oldY,level);return n&&(n.level.startsWith('mono')||n.level==='ikiRoof'||!blocked(x,z,R,n.y))&&M.abs(n.y-oldY)<.72?n:null}
function move(pos,dx,dz){let n=M.max(1,M.ceil(M.hypot(dx,dz)/.16));for(let i=0;i<n;i++){let x=pos.x+dx/n,z=pos.z+dz/n,f=valid(x,z,pos.y,pos.level);if(f){Object.assign(pos,{x,z,...f});continue}for(let [xx,zz] of [[x,pos.z],[pos.x,z]]){f=valid(xx,zz,pos.y,pos.level);if(f)Object.assign(pos,{x:xx,z:zz,...f})}}return pos}
// Public, deterministic checks. Collision is independent of visual layer visibility.
window.centriukasCollision={playable,blocked,valid,move,ground,floorAt};
let gallery=null,galleryRide=null;const mono=m.details?.monoliths?.find(x=>x.full);
let mode='orbit',angle=.92,pitch=.83,span=395,center=new T.Vector3(0,13,0),selected='',showBuildings=true,showTags=true,showBounds=true,photo=false,dirty=true,W=innerWidth,H=innerHeight;
let player={x:0,z:0,y:0,level:'ground'},yaw=0,look=0,keys={};let meshes=[],can,renderer,cpu=false,ctx,rw,rh,lastRender=0,photoPixels=null,mouseDown=null;
const scene=new T.Scene(),group=new T.Group(),boundGroup=new T.Group(),pointGroup=new T.Group();scene.add(group,boundGroup,pointGroup);
const ortho=new T.OrthographicCamera(-1,1,1,-1,.1,2200),eye=new T.PerspectiveCamera(72,1,.08,1200);
// Cold overcast sky, softened low winter sun and a little aerial perspective.
scene.add(new T.HemisphereLight(0xeaf0f6,0xc3bcae,2.35));
let sun=new T.DirectionalLight(0xffefd9,1.26);sun.position.set(-144,240,184);scene.add(sun);
scene.fog=new T.FogExp2(0xcfd6d9,0);
let materialMaps={},sampleMaps={};for(let [cat,src] of Object.entries(data.textures||{})){
 let img=new Image(),url='data:image/jpeg;base64,'+src,texture=new T.TextureLoader().load(url,()=>{texture.colorSpace=T.SRGBColorSpace;texture.wrapS=texture.wrapT=T.RepeatWrapping;texture.anisotropy=4;dirty=true});
 texture.colorSpace=T.SRGBColorSpace;texture.wrapS=texture.wrapT=T.RepeatWrapping;materialMaps[cat]=texture;
 img.onload=()=>{let c=document.createElement('canvas');c.width=img.width;c.height=img.height;let x=c.getContext('2d');x.drawImage(img,0,0);sampleMaps[cat]={w:c.width,h:c.height,p:x.getImageData(0,0,c.width,c.height).data,repeat:true};dirty=true};img.src=url;
}
let photoTex=new T.TextureLoader().load('data:image/jpeg;base64,'+data.ortho,()=>{photoTex.colorSpace=T.SRGBColorSpace;dirty=true});photoTex.colorSpace=T.SRGBColorSpace;
let photoImage=new Image();photoImage.onload=()=>{let c=document.createElement('canvas');c.width=photoImage.width;c.height=photoImage.height;let x=c.getContext('2d');x.drawImage(photoImage,0,0);photoPixels={w:c.width,h:c.height,p:x.getImageData(0,0,c.width,c.height).data};dirty=true};photoImage.src='data:image/jpeg;base64,'+data.ortho;
for(let d of data.meshes){const p=decode(d.p,Float32Array),i=decode(d.i,Uint32Array),g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(p,3));g.setIndex(new T.BufferAttribute(i,1));g.computeVertexNormals();let uv=new Float32Array(p.length/3*2);for(let k=0;k<p.length/3;k++){uv[k*2]=(p[k*3]+wx)/(2*wx);uv[k*2+1]=(wz-p[k*3+2])/(2*wz)}if(d.uv)uv=decode(d.uv,Float32Array);g.setAttribute('uv',new T.BufferAttribute(uv,2));
 let mat=new T.MeshStandardMaterial({transparent:d.cat==='shelterGlass',opacity:d.cat==='shelterGlass'?.44:1,depthWrite:d.cat!=='shelterGlass',color:materialMaps[d.cat]?'#ffffff':d.color,map:materialMaps[d.cat]||null,roughness:d.cat==='puddle'?.17:['road','parking','pave','glass','glass2','window'].includes(d.cat)?.64:.91,metalness:['metal','darkMetal','puddle'].includes(d.cat)?.18:0,emissive:d.cat==='light'?'#77766b':d.cat==='busSign'?'#7d6015':'#000000',side:T.DoubleSide}),obj=new T.Mesh(g,mat);obj.userData=d;group.add(obj);let c=parseInt(d.color.slice(1),16);g.computeBoundingBox();let bounds=g.boundingBox;meshes.push({d,p,i,uv,obj,mat,bounds,RGB:[c>>16,(c>>8)&255,c&255]});}
const photoMat=new T.MeshBasicMaterial({map:photoTex,side:T.DoubleSide});
let cloud=decode(data.pointData,Float32Array),pg=new T.BufferGeometry(),colors=new Float32Array(cloud.length);function ramp(y){let u=clamp((y-6)/40,0,1);if(u<.5)return [0.18+u*1.25,.52+u*.8,.62-u*.45];return [.81+(u-.5)*.37,.92-(u-.5)*.65,.40-(u-.5)*.38]}
for(let i=0;i<cloud.length;i+=3)colors.set(ramp(cloud[i+1]),i);pg.setAttribute('position',new T.BufferAttribute(cloud,3));pg.setAttribute('color',new T.BufferAttribute(colors,3));pointGroup.add(new T.Points(pg,new T.PointsMaterial({vertexColors:true,size:1.55,sizeAttenuation:false})));
const lineRecords=[];
function line(r,color,raise=.28){let pts=[];for(let j=0;j<r.length;j++){let a=r[j],b=r[(j+1)%r.length],n=M.max(1,M.ceil(M.hypot(b[0]-a[0],b[1]-a[1])/2));for(let k=0;k<n;k++){let x=a[0]+(b[0]-a[0])*k/n,z=a[1]+(b[1]-a[1])*k/n;pts.push(new T.Vector3(x,ground(x,z)+raise,z));}}pts.push(pts[0].clone());let obj=new T.Line(new T.BufferGeometry().setFromPoints(pts),new T.LineBasicMaterial({color,depthTest:false,transparent:true,opacity:.91}));obj.renderOrder=10;boundGroup.add(obj);lineRecords.push({pts,color})}
line([[-wx,-wz],[wx,-wz],[wx,wz],[-wx,wz]],'#c44236');for(let p of m.playable)for(let r of p)line(r,'#e5bf16',.38);
// The model is static. Bake contact shading once from its actual outlines. A
// single-channel texture for the whole site keeps this independent of screen size.
function contactMap(){
 const w=1536,h=M.round(w*wz/wx),scale=w/(2*wx);
 const paint=document.createElement('canvas'),out=document.createElement('canvas');
 paint.width=out.width=w;paint.height=out.height=h;
 const pen=paint.getContext('2d'),mix=out.getContext('2d',{willReadFrequently:true});
 pen.setTransform(scale,0,0,scale,w/2,h/2);pen.lineJoin='round';pen.lineCap='round';
 function cover(loops,opacity,pad=0){
  pen.beginPath();for(let path of loops){if(!path.length)continue;pen.moveTo(...path[0]);for(let i=1;i<path.length;i++)pen.lineTo(...path[i]);pen.closePath()}
  pen.globalAlpha=opacity;pen.fill('evenodd');if(pad){pen.lineWidth=2*pad;pen.stroke()}
 }
 for(const b of m.buildings)for(const p of b.geometry)cover(p,b.open_canopy?.32:.93,b.open_canopy?0:.14);
 for(const o of m.obstacles||[])cover(o.poly,.80,o.id==='tree trunk'?.32:.18);
 // Cast a soft footprint under each bench from its slat geometry.
 for(const o of meshes)if(o.d.cat==='benchWood'&&o.d.name==='Slatted bench seat')
  for(let i=0;i+23<o.p.length;i+=24)cover([[0,1,5,4].map(j=>[o.p[i+j*3],o.p[i+j*3+2]])],.48,.13);
 mix.fillStyle='white';mix.fillRect(0,0,w,h);
 if('filter' in mix){
  for(const [radius,strength] of [[2.3,.51],[.48,.6]]){mix.filter='blur('+(scale*radius)+'px)';mix.globalAlpha=strength;mix.drawImage(paint,0,0)}
 }else{mix.globalAlpha=.5;mix.shadowBlur=scale*2;mix.shadowColor='black';mix.drawImage(paint,0,0)}
 const raw=mix.getImageData(0,0,w,h).data,red=new Uint8Array(w*h);
 for(let i=0;i<red.length;i++)red[i]=raw[i*4];
 const web2=renderer.capabilities.isWebGL2,tex=new T.DataTexture(red,w,h,web2?T.RedFormat:T.LuminanceFormat);
 tex.channel=1;tex.generateMipmaps=web2;tex.magFilter=T.LinearFilter;
 tex.minFilter=web2?T.LinearMipmapLinearFilter:T.LinearFilter;tex.needsUpdate=true;
 return tex
}
// A faint, view-dependent winter sky reflection, with no second camera or
// network textures. The dark opaque glazing still masks all closed interiors.
function reflectSky(shader){
 shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>',`
  vec3 eyeRay = isOrthographic ? vec3(0.,0.,1.) : normalize(vViewPosition);
  vec3 reflected = reflect(-eyeRay,normal);
  float skyline = dot(reflected,viewMatrix[1].xyz);
  float grazing = 1.0 - clamp(dot(eyeRay,normal),0.,1.);
  float skyMix = smoothstep(-.08,.14,skyline);
  vec3 skyColour = mix(vec3(.062,.075,.079),vec3(.62,.705,.78),skyMix);
  outgoingLight = mix(outgoingLight,skyColour,.093+.25*grazing*grazing);
  #include <opaque_fragment>`);
}
// Analytic falloff follows the existing fluorescent fixtures, independent of
// the number of lights, with a fade to daylight at the actual ceiling edges.
function lightPassage(shader){
 const a=t.centerline[0],b=t.centerline[1],axis=new T.Vector2(b[0]-a[0],b[1]-a[1]);
 shader.uniforms.passageAxis={value:new T.Vector4(a[0],a[1],axis.x/axis.length(),axis.y/axis.length())};
 shader.uniforms.passageExtent={value:new T.Vector3(axis.length(),t.floor,t.ceiling)};
 shader.vertexShader='varying vec3 passagePos;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n passagePos = position;');
 shader.fragmentShader='varying vec3 passagePos; uniform vec4 passageAxis; uniform vec3 passageExtent;\n'+shader.fragmentShader.replace('#include <opaque_fragment>',`
  vec2 offsetXZ = passagePos.xz-passageAxis.xy;
  float s = dot(offsetXZ,passageAxis.zw);
  float side = abs(dot(offsetXZ,vec2(-passageAxis.w,passageAxis.z)));
  float inHall = smoothstep(-.15,3.8,min(s,passageExtent.x-s))*(1.-smoothstep(2.07,2.4,side));
  float dx = max(0.,abs(mod(s-1.3+1.95,3.9)-1.95)-.58);
  float dy = max(0.,passageExtent.z-passagePos.y);
  float dist2 = dx*dx + side*side + dy*dy;
  float atCorner = smoothstep(1.25,2.12,side)*(1.-smoothstep(.0,.68,min(dy,passagePos.y-passageExtent.y)));
  vec3 inc = vec3(.90,.95,1.0) * (.58-.29*atCorner) + vec3(2.68,2.63,2.45)/(1.0+dist2*.48);
  outgoingLight = mix(outgoingLight, outgoingLight*inc + vec3(.052,.047,.034)/(1.0+dist2*1.35),inHall);
  #include <opaque_fragment>`);
}
// A small, repeatable cloud panorama for the walking camera. Its horizon
// stays level as the visitor looks up and down. No remote skybox assets.
function winterSky(){
 const w=512,h=256,pixels=new Uint8Array(w*h*4);
 let seed=54381;const rand=()=>((seed=M.imul(seed,1664525)+1013904223>>>0)/4294967296)-.5;
 const cloud=new Float32Array(w*h);
 for(let [cols,rows,weight] of [[10,10,21],[24,24,14],[56,40,9],[128,96,5],[256,180,3]]){
  const grid=Float32Array.from({length:cols*(rows+1)},rand);
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){
   const u=x*cols/w,v=y*rows/h,i=M.floor(u),j=M.floor(v),a=j*cols+i,b=j*cols+(i+1)%cols;
   const f=(u-i)**2*(3-2*(u-i)),g=(v-j)**2*(3-2*(v-j));
   cloud[y*w+x]+=weight*((grid[a]*(1-f)+grid[b]*f)*(1-g)+(grid[a+cols]*(1-f)+grid[b+cols]*f)*g)
  }
 }
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){
  const t=(y/h-.5)*2,above=clamp(t*2.15,0,1),below=clamp(-t*12,0,1),i=y*w+x;
  const n=cloud[i]*clamp(t*9,0,1)*clamp((1-t)*5,0,1);
  pixels.set([230-37*above-69*below+n,234-30*above-70*below+n,235-24*above-77*below+n,255],i*4)
 }
 const tex=new T.DataTexture(pixels,w,h);tex.colorSpace=T.SRGBColorSpace;tex.wrapS=T.RepeatWrapping;
 tex.magFilter=tex.minFilter=T.LinearFilter;tex.needsUpdate=true;
 const dome=new T.Mesh(new T.SphereGeometry(600,48,20),new T.MeshBasicMaterial({map:tex,side:T.BackSide,depthWrite:false,fog:false}));
 dome.renderOrder=900;dome.frustumCulled=false;dome.visible=false;scene.add(dome);return dome
}
let skyDome=null;
function shadeExterior(){
 const contact=contactMap();
 const groundMats=new Set(['ground','road','lane','parking','pave','cycle','soil','grass','squarePaving','squareBand','leafLitter','puddle','curb','snow']);
 const glassMats=new Set(['glass','glass2','window','ikiEntry','balconyGlazing','puddle']);
 for(const {obj,mat,d,p} of meshes){
  obj.castShadow=!!d.group&&d.group!=='tunnel';obj.receiveShadow=true;
  const grade=!d.group&&groundMats.has(d.cat);
  mat.flatShading=!grade&&d.group!=='trees'&&d.cat!=='bark'&&d.cat!=='twig';
  if(grade){
   let uv1=new Float32Array(p.length/3*2);
   for(let j=0,k=0;j<p.length;j+=3){uv1[k++]=.5+p[j]/(2*wx);uv1[k++]=.5+p[j+2]/(2*wz)}
   obj.geometry.setAttribute('uv1',new T.BufferAttribute(uv1,2));mat.aoMap=contact;
  }
  if(d.group==='tunnel'){
   if(d.cat==='light')mat.emissive.set('#fffde6');
   else mat.onBeforeCompile=lightPassage;
  }else if(glassMats.has(d.cat)){mat.roughness=d.cat==='puddle'?.23:.39;mat.onBeforeCompile=reflectSky}
  if(d.cat==='frame'&&d.group!=='tunnel')mat.emissive.set('#575d60');
  if(['brick','salmonRender','towerRed'].includes(d.cat)){mat.emissive.set('#572d24');mat.emissiveMap=mat.map}
  if(d.cat.startsWith('sign_')){mat.emissive.set('#646464');mat.emissiveMap=mat.map}
 }
}

try{
 renderer=new T.WebGLRenderer({antialias:true,alpha:true,powerPreference:'high-performance'});
 renderer.setPixelRatio(M.min(devicePixelRatio,1.75));renderer.outputColorSpace=T.SRGBColorSpace;renderer.setClearColor(0,0);
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;renderer.shadowMap.autoUpdate=false;renderer.shadowMap.needsUpdate=true;
 sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);
 Object.assign(sun.shadow.camera,{left:-255,right:255,top:238,bottom:-238,near:1,far:620});
 sun.shadow.camera.updateProjectionMatrix();sun.shadow.bias=-.00016;sun.shadow.normalBias=.17;
 shadeExterior();skyDome=winterSky();can=renderer.domElement;
}
catch(e){cpu=true;can=document.createElement('canvas');ctx=can.getContext('2d',{alpha:true});console.warn('CPU 3D',e)}
$('viewport').replaceChildren(can);
function setupCamera(){if(mode==='walk'){eye.aspect=W/H;eye.updateProjectionMatrix();eye.position.set(player.x,player.y+1.7,player.z);eye.rotation.order='YXZ';eye.rotation.set(look,-yaw,0);eye.updateMatrixWorld();return eye}
 let ar=W/H;ortho.left=-span*ar/2;ortho.right=span*ar/2;ortho.top=span/2;ortho.bottom=-span/2;ortho.updateProjectionMatrix();let p=mode==='plan'?M.PI/2-.0001:pitch,a=mode==='plan'?0:angle;ortho.position.copy(center).add(new T.Vector3(M.sin(a)*M.cos(p),M.sin(p),M.cos(a)*M.cos(p)).multiplyScalar(700));ortho.up.set(0,1,0);ortho.lookAt(center);ortho.updateMatrixWorld();return ortho}
function visible(o,full=false){
 if(mode==='gallery')return o.d.group===mono?.id;
 if(mode==='walk'&&!full&&o.bounds){let b=o.bounds,distX=M.max(b.min.x-player.x,player.x-b.max.x,0),distZ=M.max(b.min.z-player.z,player.z-b.max.z,0);if(M.hypot(distX,distZ)>140)return false}
 return (showBuildings||!o.d.group||['bridge','tunnel','ramp','bus','stop','fountain','trees','plazaSteps','parkedCars','street'].includes(o.d.group))&&(!photo||mode==='walk'||o.d.cat==='ground'||o.d.cat==='side'||['bridge','tunnel','ramp'].includes(o.d.group)||selected===o.d.group)}
function screenProject(v,cam){let q=v.clone().project(cam);return [(q.x+1)*W/2,(1-q.y)*H/2,q.z]}
function updateUI(cam){$('n').style.transform='rotate('+angle+'rad)';let l=[1,2,5,10,20,50,100,200].filter(i=>i*H/span<112).pop()||1;$('meter').textContent=l+' m';$('scale').style.width=l*H/span+'px';$('stats').textContent=mode==='lidar'?m.points.toLocaleString('lt-LT')+' LiDAR taškų':M.round(m.width_m)+' × '+M.round(m.height_m)+' m · '+m.building_count+' tūriai'+(cpu?' · CPU':'');
 // Keep adjacent labels distinct while the stem still ends at the mapped point.
 const placed=[];
 for(const p of pins){
  const [x,y]=screenProject(p.pos,cam);
  p.el.hidden=!showTags||mode==='walk'||mode==='lidar'||mode==='gallery'||!!selected||x<6||x>W-6||y<70||y>H-55;
  if(p.el.hidden) continue;
  let bx=clamp(x,20,W-20), by=y;
  const overlaps=(u,v)=>placed.some(([a,b])=>M.abs(a-u)<37&&M.abs(b-v)<33);
  if(overlaps(bx,by)){
   const candidates=[];
   for(let dy of [0,-35,35,-70])for(let dx of [0,19,-19,38,-38,57,-57]){
    const u=clamp(x+dx,20,W-20),v=y+dy;
    if(v>=70&&v<H-55&&!overlaps(u,v)) candidates.push([u,v,M.hypot(u-x,dy)+M.abs(dy)*.8]);
   }
   if(candidates.length)[bx,by]=candidates.sort((a,b)=>a[2]-b[2])[0];
  }
  placed.push([bx,by]);const dx=x-bx,dy=y-by;
  p.el.style.left=bx+'px';p.el.style.top=by+'px';
  p.el.style.setProperty('--leader',M.hypot(dx,16+dy)+'px');
  p.el.style.setProperty('--bearing',M.atan2(-dx,16+dy)+'rad');
  p.el.style.setProperty('--end-x',dx+'px');p.el.style.setProperty('--end-y',dy+'px');
 }
 if(mode==='walk')$('tips').textContent=(player.level==='monoLobby'?'Monolito laiptinė · E – liftas':player.level==='monoRoof'?'Monolito stogas · laiptai jungia 3 lygius':player.level==='monoLift'?'Liftas juda':player.level==='monoZip'?'Lynas į IKI':player.level==='ikiRoof'?'IKI stogas':player.level==='tunnel'?'Požeminė perėja':player.level==='stairs'?'Laiptai':player.level==='bridge'?'Viadukas':player.level==='ramp'?'Metalinė rampa':player.level==='plazaSteps'?'Aikštės laiptai':'Žemės lygis')+' · WASD / rodyklės · geltona riba ir pastatai nepraleidžia';
}
const smokeGroup=new T.Group();scene.add(smokeGroup);let smokeInfo=m.details?.bus;let smokeParticles=[];
if(smokeInfo){let c=document.createElement('canvas');c.width=c.height=64;let g=c.getContext('2d'),r=g.createRadialGradient(32,32,1,32,32,31);r.addColorStop(0,'rgba(164,171,172,.35)');r.addColorStop(.4,'rgba(167,174,175,.22)');r.addColorStop(1,'rgba(170,175,177,0)');g.fillStyle=r;g.fillRect(0,0,64,64);let tex=new T.CanvasTexture(c);for(let i=0;i<14;i++){let p=new T.Sprite(new T.SpriteMaterial({map:tex,transparent:true,opacity:.45,depthWrite:false}));smokeGroup.add(p);smokeParticles.push(p)}}
function updateSmoke(now){smokeGroup.visible=mode!=='lidar'&&mode!=='gallery'&&!photo;for(let i=0;i<smokeParticles.length;i++){let a=((now/4000+i/smokeParticles.length)%1),p=smokeParticles[i],o=smokeInfo.smoke_origin,d=smokeInfo.smoke_direction;p.position.set(o[0]+d[0]*a*3.1+M.sin(a*7+i)*a*.31,o[1]+a*2.7,o[2]+d[2]*a*3.1+M.cos(a*8+i)*a*.27);p.scale.setScalar(.38+a*2.2);p.material.opacity=.54*(1-a);}}
let shadowState='';
function drawWeb(cam){
 updateSmoke(performance.now());group.visible=mode!=='lidar';pointGroup.visible=mode==='lidar';boundGroup.visible=showBounds&&mode!=='walk'&&mode!=='gallery';
 scene.fog.density=mode==='walk'?.0042:0;
 skyDome.visible=mode==='walk';if(skyDome.visible)skyDome.position.copy(cam.position);
 const state=[showBuildings,mode==='gallery',mode==='lidar',photo&&mode!=='walk',photo?selected:''].join('|');
 if(state!==shadowState){renderer.shadowMap.needsUpdate=true;shadowState=state}
 for(let o of meshes){
  o.obj.visible=visible(o,renderer.shadowMap.needsUpdate);o.obj.material=photo&&o.d.cat==='ground'&&mode!=='walk'?photoMat:o.mat;
  if(o.mat.aoMap)o.mat.aoMapIntensity=showBuildings?1:.1;
  o.mat.color.set(o.d.group===selected?'#e9ad67':materialMaps[o.d.cat]?'#ffffff':o.d.color)
 }
 renderer.render(scene,cam)
}
// Software rendering uses the very same indexed meshes and camera; depth buffer prevents transparent walls.
const smCanvas=document.createElement('canvas'),sw=820,sh=560;smCanvas.width=sw;smCanvas.height=sh;const sm=smCanvas.getContext('2d');sm.fillStyle='#fff';
function smPoint(x,z){return [(x+wx)/(2*wx)*sw,(z+wz)/(2*wz)*sh]}
function polyMask(p){sm.beginPath();for(let i=0;i<p.length;i++){let q=smPoint(...p[i]);i?sm.lineTo(...q):sm.moveTo(...q)}sm.closePath();sm.fill()}
for(let b of m.buildings){let h=Math.max(b.height_m,...b.roof_patches.map(p=>p.height_abs_m-b.ground_abs_m)),sx=.60*h,sz=-.77*h;for(let p of b.geometry){let r=p[0];polyMask(r.map(q=>[q[0]+sx,q[1]+sz]));for(let i=0;i<r.length;i++){let a=r[i],b=r[(i+1)%r.length];polyMask([a,b,[b[0]+sx,b[1]+sz],[a[0]+sx,a[1]+sz]])}}}const shadowMask=sm.getImageData(0,0,sw,sh).data;
const tmp=new T.Matrix4();function drawCPU(cam){let img=ctx.createImageData(rw,rh),px=img.data,zb=new Float32Array(rw*rh);zb.fill(Infinity);tmp.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);let e=tmp.elements,pe=cam.projectionMatrix.elements,ve=cam.matrixWorldInverse.elements,isWalk=mode==='walk';
 function transform(x,y,z,u=0,v=0){return [e[0]*x+e[4]*y+e[8]*z+e[12],e[1]*x+e[5]*y+e[9]*z+e[13],e[2]*x+e[6]*y+e[10]*z+e[14],e[3]*x+e[7]*y+e[11]*z+e[15],x,z,u,v]}
 function projected(v){return [(v[0]/v[3]+1)*rw/2,(1-v[1]/v[3])*rh/2,v[2]/v[3],v[4],v[5],v[6]/v[3],v[7]/v[3],1/v[3]]}
 function raster(a,b,c,rgb,tex,shadow,li0=1){let x0=a[0],y0=a[1],x1=b[0],y1=b[1],x2=c[0],y2=c[1],dx=x1-x0,dy=y1-y0,ex=x2-x0,ey=y2-y0,det=dx*ey-dy*ex;if(M.abs(det)<.01)return;
  let xmin=M.max(0,M.floor(M.min(x0,x1,x2))),xmax=M.min(rw-1,M.ceil(M.max(x0,x1,x2))),ymin=M.max(0,M.floor(M.min(y0,y1,y2))),ymax=M.min(rh-1,M.ceil(M.max(y0,y1,y2)));if(xmin>xmax||ymin>ymax)return;
  let inv=1/det,ux=ey*inv,vx=-dy*inv,uy=-ex*inv,vy=dx*inv,z0=a[2],z1=b[2]-z0,z2=c[2]-z0;
  let ax=a[3],az=a[4],bx=b[3]-ax,bz=b[4]-az,cx=c[3]-ax,cz=c[4]-az;
  for(let yy=ymin;yy<=ymax;yy++){let u=(xmin+.5-x0)*ux+(yy+.5-y0)*uy,v=(xmin+.5-x0)*vx+(yy+.5-y0)*vy,k=yy*rw+xmin;for(let xx=xmin;xx<=xmax;xx++,k++,u+=ux,v+=vx){if(u<-.00001||v<-.00001||u+v>1.00001)continue;let zz=z0+u*z1+v*z2;if(zz>=zb[k]||zz>1||zz< -1)continue;zb[k]=zz;let q=k*4;if(tex){let x,y;if(tex.repeat){let w=a[7]+u*(b[7]-a[7])+v*(c[7]-a[7]),uu=(a[5]+u*(b[5]-a[5])+v*(c[5]-a[5]))/w,vv=(a[6]+u*(b[6]-a[6])+v*(c[6]-a[6]))/w;x=M.floor((uu-M.floor(uu))*tex.w);y=clamp(M.floor((1-(vv-M.floor(vv)))*tex.h),0,tex.h-1)}else{x=clamp(M.floor((ax+u*bx+v*cx+wx)/(2*wx)*tex.w),0,tex.w-1);y=clamp(M.floor((az+u*bz+v*cz+wz)/(2*wz)*tex.h),0,tex.h-1)}let i=(y*tex.w+x)*4,li=tex.repeat?li0:1;if(shadow&&showBuildings&&tex.repeat){let sx=M.floor((ax+u*bx+v*cx+wx)/(2*wx)*sw),sy=M.floor((az+u*bz+v*cz+wz)/(2*wz)*sh);if(sx>=0&&sy>=0&&sx<sw&&sy<sh)li*=1-.15*shadowMask[(sy*sw+sx)*4+3]/255}px[q]=tex.p[i]*li;px[q+1]=tex.p[i+1]*li;px[q+2]=tex.p[i+2]*li}else{let li=1;if(shadow&&showBuildings){let x=Math.floor((ax+u*bx+v*cx+wx)/(2*wx)*sw),y=Math.floor((az+u*bz+v*cz+wz)/(2*wz)*sh);if(x>=0&&y>=0&&x<sw&&y<sh)li=1-.18*shadowMask[(y*sw+x)*4+3]/255}px[q]=rgb[0]*li;px[q+1]=rgb[1]*li;px[q+2]=rgb[2]*li}px[q+3]=255}}
 }
 if(mode==='lidar'){let sz=clamp(M.round(rh/span*.5),1,3);for(let i=0;i<cloud.length;i+=3){let pp=transform(cloud[i],cloud[i+1],cloud[i+2]);if(pp[3]<.08)continue;let p=projected(pp),x=M.round(p[0]),y=M.round(p[1]);if(x<0||y<0||x>=rw||y>=rh)continue;let col=ramp(cloud[i+1]);for(let a=0;a<sz;a++)for(let b=0;b<sz;b++){if(x+a>=rw||y+b>=rh)continue;let k=(y+b)*rw+x+a;if(p[2]>=zb[k])continue;zb[k]=p[2];px.set([col[0]*255,col[1]*255,col[2]*255,255],k*4)}}}
 else for(let o of meshes){if(!visible(o))continue;let p=o.p,ind=o.i,n=p.length/3,tr=new Array(n),pr=new Array(n);for(let i=0;i<n;i++){let j=i*3;tr[i]=transform(p[j],p[j+1],p[j+2],o.uv[i*2],o.uv[i*2+1]);if(tr[i][3]>.08)pr[i]=projected(tr[i])}let tex=photo&&o.d.cat==='ground'&&!isWalk?photoPixels:o.d.group===selected?null:sampleMaps[o.d.cat],shadow=!isWalk&&!o.d.group&&['ground','road','parking','pave','squareBand','squarePaving','leafLitter','cycle'].includes(o.d.cat);
  for(let j=0;j<ind.length;j+=3){let ia=ind[j],ib=ind[j+1],ic=ind[j+2],aa=ia*3,bb=ib*3,cc=ic*3;if(!pr[ia]&&!pr[ib]&&!pr[ic])continue;let dx=p[bb]-p[aa],dy=p[bb+1]-p[aa+1],dz=p[bb+2]-p[aa+2],ex=p[cc]-p[aa],ey=p[cc+1]-p[aa+1],ez=p[cc+2]-p[aa+2],nx=dy*ez-dz*ey,ny=dz*ex-dx*ez,nz=dx*ey-dy*ex,len=M.hypot(nx,ny,nz)||1;
   let li=.76+.24*M.abs(ny/len)+.18*(ny===0?M.abs((nx*.6+nz*.4)/len):0);if(o.d.cat==='side')li=.83;let rgb=(o.d.group===selected?[238,178,107]:o.RGB).map(v=>M.min(255,v*li));
   if(pr[ia]&&pr[ib]&&pr[ic])raster(pr[ia],pr[ib],pr[ic],rgb,tex,shadow,li);
   else {let vs=[tr[ia],tr[ib],tr[ic]],out=[];for(let i=0;i<3;i++){let a=vs[i],b=vs[(i+1)%3],ain=a[3]>.081,bin=b[3]>.081;if(ain)out.push(a);if(ain!==bin){let f=(.081-a[3])/(b[3]-a[3]);out.push(a.map((x,k)=>x+f*(b[k]-x)))}}if(out.length>=3){let pp=out.map(projected);for(let i=1;i<pp.length-1;i++)raster(pp[0],pp[i],pp[i+1],rgb,tex,shadow)}}
  }
 }
 ctx.putImageData(img,0,0);if(showBounds&&mode!=='walk'&&mode!=='gallery')for(let l of lineRecords){ctx.beginPath();for(let i=0;i<l.pts.length;i++){let p=screenProject(l.pts[i],cam);let x=p[0]*rw/W,y=p[1]*rh/H;i?ctx.lineTo(x,y):ctx.moveTo(x,y)}ctx.lineWidth=2;ctx.strokeStyle=l.color;ctx.stroke()}
}
function draw(){let cam=setupCamera();if(cpu)drawCPU(cam);else drawWeb(cam);updateUI(cam);dirty=false}
function home(){galleryRide=null;center.set(0,13,0);angle=.92;pitch=.83;span=M.max(420,535*H/W);selected='';$('house').value='';$('detail').textContent='';dirty=true}
function resize(){W=innerWidth;H=innerHeight;if(cpu){let f=M.min(1,(mode==='walk'?960:1360)/M.max(W,H),M.sqrt((mode==='walk'?720000:1150000)/(W*H)));rw=M.max(1,M.round(W*f));rh=M.max(1,M.round(H*f));can.width=rw;can.height=rh;can.style.width=W+'px';can.style.height=H+'px'}else renderer.setSize(W,H);dirty=true}
// Two original lift platforms, with movement and disembarkation at both levels.
let monoTrip=null;const liftDeck=[1,2].map(k=>meshes.find(o=>o.d.cat==='mono_m_deck'+k&&o.d.group===mono?.id));
const journey=document.createElement('button');journey.id='journey';journey.hidden=true;journey.style.cssText='position:fixed;z-index:25;left:50%;bottom:82px;transform:translateX(-50%);border:0;border-radius:12px;padding:12px 17px;background:#1a3736;color:white;font:700 14px system-ui;box-shadow:0 3px 20px #0004;max-width:76vw;white-space:normal;cursor:pointer';document.body.append(journey);
function faceDir(u,v){let a=mw(0,0),b=mw(u,v);return M.atan2(b[0]-a[0],a[1]-b[1])}
function deckAt(k,y){let o=liftDeck[k-1];if(!o)return;for(let i=1;i<o.p.length;i+=3)o.p[i]=y;o.obj.geometry.attributes.position.needsUpdate=true;o.obj.geometry.computeBoundingBox();o.obj.frustumCulled=false;dirty=true}
function monoReset(){monoTrip=null;if(ma)for(let k of [1,2])deckAt(k,ma.base);journey.hidden=true}
function openGallery(){
 if(!ma)return;monoReset();mode='walk';selected='';showBuildings=true;photo=false;$('house').value='';$('detail').textContent='';
 let [x,z]=ma.entrance;player={x,z,y:ground(x,z),level:'ground'};yaw=faceDir(1,0);look=0;eye.fov=65;refreshMode();dirty=true
}
function roofReview(){if(!ma)return;monoReset();mode='walk';selected='';showBuildings=true;photo=false;let [x,z]=mw(.65,7.5);player={x,z,y:ma.c,level:'monoRoof'};yaw=faceDir(0,-1);look=0;refreshMode();dirty=true}
function liftChoice(){
 if(mode!=='walk'||!ma)return null;if(monoTrip)return null;
 let [u,v]=ml(player.x,player.z),onRoof=player.level==='monoRoof';
 if((player.level==='monoLobby'||onRoof&&M.abs(player.y-ma.a)<.30)&&u>-6.7&&u<-2.05&&v>-1.1&&v<4.62)return {type:'lift',k:v<1.56?1:2,up:!onRoof};
 if(onRoof&&M.abs(player.y-ma.c)<.35&&M.hypot(u,v)<2.5)return {type:'zip'};
 if(player.level==='ikiRoof')return {type:'exit'};
 return null
}
function liftAction(){
 let c=liftChoice();if(!c)return;
 if(c.type==='exit'){stand(ma.landing[0]-25,ma.landing[1]);mode='walk';refreshMode();return}
 if(c.type==='zip'){let from=[player.x,player.y,player.z],to=[ma.landing[0],ma.landingY,ma.landing[1]];monoTrip={type:'zip',start:performance.now(),duration:8200,from,to};yaw=M.atan2(to[0]-from[0],from[2]-to[2]);look=-.12;player.level='monoZip';dirty=true;return}
 let k=c.k,u=k===1?-2.91:-2.62,v=k===1?.1:3.26,from=c.up?ma.base:ma.a,to=c.up?ma.a:ma.base;
 monoTrip={type:'lift',k,u,v,from,to,up:c.up,start:performance.now(),duration:k===1?4500:5200};let [x,z]=mw(u,v);player={x,z,y:from,level:'monoLift'};yaw=faceDir(-1,0);look=0;deckAt(k,from);dirty=true
}
function monoTick(now){
 if(mode!=='walk'){if(monoTrip)monoReset();journey.hidden=true;return}
 if(monoTrip){let t=monoTrip,q=clamp((now-t.start)/t.duration,0,1);
  if(t.type==='lift'){let r=clamp((q-.06)/.80,0,1),p=r*r*(3-2*r),y=t.from+(t.to-t.from)*p;deckAt(t.k,y);
   let [x,z]=mw(t.u-3.25*clamp((q-.86)/.14,0,1),t.v);player={x,z,y,level:q===1?(t.up?'monoRoof':'monoLobby'):'monoLift'};journey.textContent=(t.up?'↑ ':'↓ ')+(t.k===1?'Mažasis':'Didysis')+' liftas · '+(y-ma.base).toFixed(1)+' m';
  } else{let p=t.from.map((v,i)=>v+(t.to[i]-v)*q);player={x:p[0],y:p[1],z:p[2],level:q===1?'ikiRoof':'monoZip'};journey.textContent='Lynas į IKI · '+M.round(q*100)+' %'}
  journey.hidden=false;journey.disabled=true;dirty=true;if(q===1)monoTrip=null;return
 }
 let c=liftChoice();journey.hidden=!c;journey.disabled=false;
 if(c)journey.textContent=c.type==='lift'?'E · '+(c.k===1?'Mažasis':'Didysis')+' liftas '+(c.up?'↑ ant stogo':'↓ į kiemą'):c.type==='zip'?'E · Lynas į IKI stogą':'E · Grįžti į žemės lygį';
}
journey.onclick=liftAction;
function focus(id,kind='shape'){galleryRide=null;let b=m.buildings.find(b=>b.id===id);if(!b)return;selected=id;$('house').value=id;showBuildings=true;photo=false;mode=kind==='roof'?'plan':'orbit';center.set(b.center[0],b.ground_abs_m-m.vertical_datum_base_m+b.height_m/2,b.center[1]);span=M.max(35, M.sqrt(b.area_m2)*1.8,b.height_m*1.55);if(kind==='street'){pitch=.21;angle=1.0}else pitch=.75;refreshMode();showDetail(b);dirty=true;}
function showDetail(b){let top=M.max(b.roof_abs_m,...b.roof_patches.map(p=>p.height_abs_m));$('detail').textContent=b.address+' · '+(top-b.ground_abs_m).toFixed(1)+' m · '+b.roof_patches.length+' stogo dalių'+(b.roof_quality==='low'?' · tikslintina':'');}
function refreshMode(){if(mode!=='gallery')galleryRide=null;$('liftPanel').hidden=true;if(mode!=='walk')monoReset();if(cpu)resize();if(renderer){renderer.setPixelRatio(mode==='walk'?M.min(devicePixelRatio,1.15,M.sqrt(1550000/(W*H))):M.min(devicePixelRatio,1.75));}document.body.className=mode==='lidar'?'cloud':mode==='walk'?'street':'';for(let k of ['orbit','plan','lidar','walk']){$(k).classList.toggle('on',k===mode);$(k).setAttribute('aria-pressed',mode===k)}$('tips').textContent=mode==='plan'?'Šiaurė viršuje · Geltona – žaidimo zona · Raudona – modelio riba':mode==='lidar'?'Atrinkti tikrieji LiDAR taškai · aukščiai':mode==='walk'?'WASD / rodyklės · pastatų kolizijos aktyvios':mode==='gallery'?'Monolito architektūros apžvalga · virtualus liftas':'Tempk – sukti · dešiniuoju – stumti · ratuku – artinti';dirty=true}
function stand(x,z,prefer='ground'){let found=null;for(let r=0;r<20&&!found;r+=.5){for(let i=0;i<16;i++){let a=i*M.PI/8,xx=x+M.cos(a)*r,zz=z+M.sin(a)*r;if(!playable(xx,zz)||blocked(xx,zz))continue;let y=ground(xx,zz),level='ground';if(prefer==='tunnel'&&tunnelAt(xx,zz)){y=t.floor;level='tunnel'}else if(prefer==='ramp'&&rampAt(xx,zz)){y=rampAt(xx,zz).y;level='ramp'}else if(prefer==='bridge'&&inShape(xx,zz,m.bridge.poly)){y=bh(xx,zz);level='bridge'}else if(stairAt(xx,zz))continue;found={x:xx,z:zz,y,level};break}}if(!found)return false;player=found;yaw=0;look=0;return true}
function setMode(k){let wasGallery=mode==='gallery';if(wasGallery&&k!=='gallery'){galleryRide=null;home();}if(k==='walk'){if(!stand(center.x,center.z)){stand(-10,0)}selected='';$('detail').textContent='';}else if(k==='plan'){angle=0;selected='';span=M.max(330,460*H/W);}else if(k==='orbit'&&mode==='walk'){home()}mode=k;refreshMode()}
const spots=[
 {name:'Centras',badge:'C',cls:'a',pos:new T.Vector3(-15,ground(-15,0),0),action(){home();setMode('orbit')}},
 {name:'Perėja',badge:'P',cls:'ct',pos:new T.Vector3((t.centerline[0][0]+t.centerline[1][0])/2,t.floor+3,(t.centerline[0][1]+t.centerline[1][1])/2),action(){let a=t.centerline[0],b=t.centerline[1];stand((a[0]+b[0])/2,(a[1]+b[1])/2,'tunnel');yaw=M.atan2(a[0]-b[0],-(a[1]-b[1]));mode='walk';refreshMode()}},
 {name:'Viadukas',badge:'V',cls:'steps',pos:new T.Vector3((m.bridge.a[0]+m.bridge.b[0])/2,m.bridge.hA,(m.bridge.a[1]+m.bridge.b[1])/2),action(){let a=m.bridge.a,b=m.bridge.b;center.set((a[0]+b[0])/2,m.bridge.hA,(a[1]+b[1])/2);span=115;selected='';mode='orbit';refreshMode()}},
 ...[['Fontanas','F','fountain'],['Rampa','M','ramp'],['Turgelis','T','market'],['3G','3','bus']].filter(v=>m.details?.[v[2]]).map(([name,badge,key])=>{let pos=m.details[key].center;return {name,badge,cls:'steps',pos:new T.Vector3(pos[0],ground(...pos)+1,pos[1]),action(){selected='';center.set(pos[0],ground(...pos)+2,pos[1]);span=key==='ramp'?78:52;pitch=.47;angle=key==='bus'?1.7:.9;mode='orbit';refreshMode()}}}),
 ...(mono?[{name:'Monolitas / liftas',badge:'L',cls:'steps',pos:ma?new T.Vector3(ma.entrance[0],ma.base+1,ma.entrance[1]):null,action:openGallery}]:[]),
 {name:'Ribos',badge:'R',cls:'t',pos:null,action(){showBounds=!showBounds;dirty=true;$('tags').classList.toggle('dim',!showBounds)}}];
const pins=[];for(let s of spots){let el=document.createElement('button');el.innerHTML='<b class="badge '+s.cls+'">'+s.badge+'</b><span>'+s.name+'</span>';el.title=s.name;el.setAttribute('aria-label',s.name);el.onclick=s.action;$('spotbar').append(el);if(s.pos){let pin=document.createElement('button');pin.className='pin badge '+s.cls;pin.textContent=s.badge;pin.title=s.name;pin.onclick=s.action;$('pins').append(pin);pins.push({el:pin,pos:s.pos})}}
for(let b of m.buildings){let o=document.createElement('option');o.value=b.id;o.textContent=b.address+' · '+b.id;$('house').append(o)}
$('house').onchange=()=>{$('house').value?focus($('house').value):home()};for(let b of document.querySelectorAll('[data-arch]'))b.onclick=()=>{if(selected)focus(selected,b.dataset.arch)};
$('buildings').onclick=()=>{showBuildings=!showBuildings;$('buildings').textContent=showBuildings?'Slėpti pastatus':'Rodyti pastatus';$('buildings').classList.toggle('off',!showBuildings);dirty=true};
$('clay').onclick=()=>{photo=!photo;$('clay').classList.toggle('sel',photo);dirty=true};$('tags').onclick=()=>{showBounds=!showBounds;$('tags').classList.toggle('dim',!showBounds);dirty=true};
for(let k of ['orbit','plan','lidar','walk'])$(k).onclick=()=>setMode(k);
function zoom(f){if(mode==='walk'){eye.fov=clamp(eye.fov*f,42,90)}else span=clamp(span*f,12,1200);dirty=true}
$('plus').onclick=()=>zoom(.75);$('minus').onclick=()=>zoom(1.33);$('fit').onclick=()=>{home();setMode('orbit')};$('compass').onclick=()=>{angle=0;dirty=true};
$('help').onclick=()=>{$('info').hidden=!$('info').hidden};$('close').onclick=()=>{$('info').hidden=true};
function pan(dx,dy){let a=mode==='plan'?0:angle,p=mode==='plan'?M.PI/2:pitch;center.x+=(-dx*M.cos(a)-dy*M.sin(a)/M.sin(p))*span/H;center.z+=(dx*M.sin(a)-dy*M.cos(a)/M.sin(p))*span/H;dirty=true}
let pointers=new Map();can.oncontextmenu=e=>e.preventDefault();can.onpointerdown=e=>{can.setPointerCapture(e.pointerId);pointers.set(e.pointerId,[e.clientX,e.clientY]);mouseDown=[e.clientX,e.clientY];$('info').hidden=true};
can.onpointerup=e=>{pointers.delete(e.pointerId);if(mode!=='walk'&&mode!=='gallery'&&mouseDown&&M.hypot(e.clientX-mouseDown[0],e.clientY-mouseDown[1])<4&&mode!=='lidar'){let ray=new T.Raycaster();ray.setFromCamera({x:e.clientX/W*2-1,y:1-e.clientY/H*2},setupCamera());let b=ray.intersectObjects(meshes.filter(o=>visible(o)&&buildingBounds.some(q=>q.b.id===o.d.group)).map(o=>o.obj),false)[0];if(b){let rec=m.buildings.find(x=>x.id===b.object.userData.group);selected=rec.id;$('house').value=selected;showDetail(rec);dirty=true}}};can.onpointercancel=e=>pointers.delete(e.pointerId);
can.onpointermove=e=>{let a=pointers.get(e.pointerId);if(!a)return;let dx=e.clientX-a[0],dy=e.clientY-a[1],b=[e.clientX,e.clientY],second=[...pointers.entries()].find(([id])=>id!==e.pointerId);if(mode==='walk'){yaw+=dx*.004;look=clamp(look-dy*.004,-1.15,1.15)}else if(second){let s=second[1],dist=v=>M.hypot(s[0]-v[0],s[1]-v[1]);zoom(M.max(dist(a),5)/M.max(dist(b),5));pan(dx/2,dy/2)}else if(mode==='plan'||e.buttons&6||e.shiftKey)pan(dx,dy);else{angle-=dx*.006;pitch=clamp(pitch+dy*.004,.15,M.PI/2-.001)}pointers.set(e.pointerId,b);dirty=true};
can.onwheel=e=>{e.preventDefault();zoom(M.exp(clamp(e.deltaY*.0012,-.4,.4)))};
can.ondblclick=e=>{if(mode==='walk'||mode==='lidar'||mode==='gallery')return;let ray=new T.Raycaster();ray.setFromCamera({x:e.clientX/W*2-1,y:1-e.clientY/H*2},setupCamera());let hit=ray.intersectObjects(meshes.filter(o=>o.d.cat==='ground'||o.d.group==='bridge'||o.d.group==='ramp').map(o=>o.obj),false)[0];if(hit&&stand(hit.point.x,hit.point.z,hit.object.userData.group==='bridge'?'bridge':hit.object.userData.group==='ramp'?'ramp':'ground')){mode='walk';refreshMode()}};
onkeydown=e=>{if(e.code==='Escape'){if(!$('info').hidden)$('info').hidden=true;else setMode('orbit')}if(e.code==='KeyE'&&!e.repeat&&mode==='walk')liftAction();keys[e.code]=true;if(mode==='walk'&&e.code.startsWith('Arrow'))e.preventDefault()};onkeyup=e=>keys[e.code]=false;onblur=()=>{keys={};pointers.clear()};
for(let b of document.querySelectorAll('#stick button')){b.onpointerdown=e=>{e.preventDefault();b.setPointerCapture(e.pointerId);keys[b.dataset.code]=true;b.classList.add('down')};b.onpointercancel=b.onpointerup=b.onlostpointercapture=()=>{keys[b.dataset.code]=false;b.classList.remove('down')}}
let prev=0;function tick(now){let dt=prev?M.min(.50,(now-prev)/1000):0;prev=now;monoTick(now);if(mode==='walk'&&!monoTrip){let fw=Number(!!keys.KeyW||!!keys.ArrowUp)-Number(!!keys.KeyS||!!keys.ArrowDown),rt=Number(!!keys.KeyD)-Number(!!keys.KeyA),turn=Number(!!keys.ArrowRight)-Number(!!keys.ArrowLeft);if(turn){yaw+=turn*dt*1.65;dirty=true}if(fw||rt){let k=dt*(keys.ShiftLeft?7.2:4.7)/M.hypot(fw,rt);move(player,k*(fw*M.sin(yaw)+rt*M.cos(yaw)),k*(-fw*M.cos(yaw)+rt*M.sin(yaw)));dirty=true}}
 if(!cpu&&mode==='walk'&&now-lastRender>100)dirty=true;if(dirty&&(now-lastRender>(cpu?45:mode==='walk'?26:0))){draw();lastRender=now}requestAnimationFrame(tick)}
window.centriukasMonolith={local:ml,world:mw,floor:monFloor,open:openGallery,roof:roofReview,action:liftAction};window.centriukasState=()=>({mode,trip:monoTrip?{...monoTrip}:null,gallery:gallery?{progress:gallery.progress,riding:!!galleryRide}:null,player:{...player},renderer:cpu?'CPU':'WebGL',selected});window.overviewStats={buildings:m.building_count,roofParts:m.roof_parts,points:m.points,triangles:meshes.reduce((n,o)=>n+o.i.length/3,0),renderer:cpu?'CPU':'WebGL'};
function linkedView(){
 const hash=location.hash.toLowerCase();
 if(hash==='#monolitas'){openGallery()}else if(hash==='#stogas'){roofReview()}else if(hash==='#tunelis'||hash==='#aikste'){
  selected='';$('house').value='';$('detail').textContent='';galleryRide=null;
  if(hash==='#tunelis'){
   eye.fov=65;spots.find(s=>s.badge==='P').action();
  }else if(stand(-12,8)){
   mode='walk';yaw=M.atan2(-18-player.x,player.z+11);look=.19;
   eye.fov=W<H?72:56;refreshMode();
  }
 }else if(hash===''||hash==='#3d'){home();setMode('orbit')}
}
addEventListener('hashchange',linkedView);
addEventListener('resize',resize);resize();home();refreshMode();if(location.hash)linkedView();draw();$('ready').hidden=true;window.modelReady=true;requestAnimationFrame(tick);
