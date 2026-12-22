/* V01 optional soundtrack. The recording and private source URI are never
   bundled or stored by the public viewer. Media is loaded only by user action. */
(() => {
  const button = document.createElement('button');
  button.id = 'musicToggle';
  button.className = 'box';
  button.type = 'button';
  button.title = 'Muzika (kartojama)';
  button.setAttribute('aria-label', 'Muzika');
  button.setAttribute('aria-expanded', 'false');
  button.textContent = '♪';
  const panel = document.createElement('aside');
  panel.id = 'musicPanel';
  panel.className = 'box';
  panel.hidden = true;
  panel.setAttribute('aria-label', 'Muzikos grotuvas');
  panel.innerHTML = '<header><strong>Muzika</strong><button type="button" id="musicClose" aria-label="Uždaryti">×</button></header>' +
    '<p id="musicTrack">Pasirink MP3 arba įklijuok garso nuorodą.</p>' +
    '<form id="musicForm"><label for="musicUrl">Garso nuoroda (HTTPS)</label>' +
    '<input type="url" id="musicUrl" placeholder="https://…" autocomplete="off" spellcheck="false">' +
    '<div class="musicRow"><button type="submit" class="musicPrimary" id="musicPlay">Paleisti</button>' +
    '<button type="button" id="musicFileButton">MP3 failas</button></div></form>' +
    '<input type="file" id="musicFile" accept="audio/mpeg,audio/mp3,audio/wav,audio/*,.mp3,.wav" hidden>' +
    '<label id="musicVolLabel" for="musicVol">Garsumas <span id="musicVolValue">30%</span></label>' +
    '<input id="musicVol" type="range" min="0" max="100" value="30">' +
    '<div class="musicFoot"><span>↻ Kartojama automatiškai</span><button type="button" id="musicClear">Išvalyti</button></div>' +
    '<p role="status" id="musicStatus" aria-live="polite"></p>';
  document.body.append(button,panel);
  const el=id=>document.getElementById(id);
  const input=el('musicUrl'),audio=new Audio();
  audio.preload='none';audio.loop=true;audio.volume=.30;
  let source='',objectURL='',busy=false;
  function show(open){panel.hidden=!open;button.setAttribute('aria-expanded',String(open))}
  function status(s){el('musicStatus').textContent=s}
  function update(){
    el('musicPlay').textContent=audio.paused?'Paleisti':'Pauzė';
    button.classList.toggle('playing',!audio.paused);
    button.title=audio.paused?'Muzika (sustabdyta)':'Muzika groja · kartojama';
  }
  function load(src,title,local=false){
    audio.pause();
    if(objectURL && objectURL!==src){URL.revokeObjectURL(objectURL);objectURL=''}
    if(local)objectURL=src;
    source=src;audio.src=src;audio.loop=true;
    el('musicTrack').textContent=title;
  }
  async function play(){
    if (busy) return;
    if(!audio.paused){audio.pause();return}
    let typed=input.value.trim();
    if(typed && typed!==source){
      let uri;
      try{uri=new URL(typed);if(uri.protocol!=='https:')throw Error('protocol')}
      catch(e){status('Įvesk galiojančią HTTPS garso nuorodą.');return}
      let title=uri.searchParams.get('filename')||decodeURIComponent(uri.pathname.split('/').pop()||'Garso įrašas');
      load(uri.href,title);
    }
    if(!source){status('Pasirink MP3 arba įklijuok nuorodą.');return}
    busy=true;status('Jungiama…');
    try{await audio.play();status('');}
    catch(e){status('Nepavyko paleisti. Patikrink nuorodą arba pasirink atsisiųstą MP3.');}
    finally{busy=false;update()}
  }
  button.addEventListener('click',()=>show(panel.hidden));
  el('musicClose').onclick=()=>show(false);
  el('musicForm').onsubmit=e=>{e.preventDefault();play()};
  el('musicFileButton').onclick=()=>el('musicFile').click();
  el('musicFile').onchange=()=>{
    const f=el('musicFile').files[0];if(!f)return;
    input.value='';load(URL.createObjectURL(f),f.name,true);play();
  };
  el('musicVol').oninput=e=>{let v=Number(e.target.value);audio.volume=v/100;el('musicVolValue').textContent=v+'%'};
  el('musicClear').onclick=()=>{
    audio.pause();audio.removeAttribute('src');audio.load();
    if(objectURL)URL.revokeObjectURL(objectURL);objectURL='';source='';input.value='';el('musicFile').value='';
    el('musicTrack').textContent='Pasirink MP3 arba įklijuok garso nuorodą.';status('');update();
  };
  audio.addEventListener('playing',()=>{status('');update()});
  audio.addEventListener('pause',update);
  audio.addEventListener('error',()=>{if(source)status('Garso šaltinis nepasiekiamas. Pabandyk vietinį MP3 failą.');update()});
  // Form input must not drive the map's movement keys.
  for(const name of ['keydown','keyup','keypress'])panel.addEventListener(name,e=>{e.stopPropagation();if(e.key==='Escape')show(false)});
  // Optional private deep link. Fragments are not sent to the Pages server.
  // Remove it immediately and require a deliberate play click.
  const hash=new URLSearchParams(location.hash.slice(1)),initial=hash.get('music');
  if(initial){
    try{let uri=new URL(initial);if(uri.protocol==='https:'){input.value=uri.href;el('musicTrack').textContent=uri.searchParams.get('filename')||'Paruošta muzikos nuoroda';show(true)}}
    catch(e){}
    history.replaceState(null,'',location.pathname+location.search);
  }
  update();
})();
