/** OrbitWatch desktop UI — all propagations stay on the user's machine. */
import './style.css';
import { Globe } from './globe.js';
import { sample, meanPeriod, observerAngles } from './propagation.js';
import { predictPasses } from './passes.js';

const $ = id => document.getElementById(id);
const state = { records:[], groups:[], selected:null, observer:null, offset:0,
                settings:{}, dark:true, listed:[] };
let bridge = null;
let globe = null;
let passSerial = 0;
const fmt = (x,n=1)=>Number.isFinite(Number(x)) ? Number(x).toFixed(n) : '—';
const now = ()=>new Date(Date.now()+state.offset*3600000);
const timeUTC = date => new Date(date).toISOString().slice(0,19).replace('T',' ')+' UTC';
const short = (x,len=36)=>x.length>len ? x.slice(0,len)+'…' : x;

function show(message){
  $('toast').textContent=message;
  $('toast').classList.add('show');
  clearTimeout(show.timer);
  show.timer=setTimeout(()=>$('toast').classList.remove('show'),5400);
}
function epochOf(record){
  if(record.format==='omm') return record.epoch.endsWith('Z') ? record.epoch : `${record.epoch}Z`;
  const l=record.line1||'';
  const yy=Number(l.slice(18,20)), day=Number(l.slice(20,32));
  if (!Number.isFinite(day) || day<1 || day>367) return null;
  const year = yy>=57 ? 1900+yy : 2000+yy;
  return new Date(Date.UTC(year,0,1)+(day-1)*86400000).toISOString();
}
function fromBridge(method,...args){
  return new Promise((resolve,reject)=>{
    if(!bridge){reject(new Error('Ponte desktop indisponível'));return;}
    try {bridge[method](...args,reply=>{
      try{resolve(JSON.parse(reply));}catch(e){reject(e);}
    });}catch(ex){reject(ex);}
  });
}
async function saveSettings(partial){
  state.settings={...state.settings,...partial};
  try{const res=await fromBridge('saveSettings',JSON.stringify(partial)); if(!res.ok)show(res.error);}
  catch(error){show(error.message);}
}
function groupsUI(){
  const selection=$('group-filter').value;
  const load=$('group-load').value;
  const all=state.groups.map(g=>new Option(`${g.label}${g.count ? ` (${g.count})` : ''}`,g.slug));
  $('group-load').replaceChildren(...all);
  $('group-load').value=load||state.settings.last_group||'stations';
  $('group-filter').replaceChildren(new Option('Todos',''),
    new Option('Demonstração','demo'),new Option('Importados','manual'),...state.groups.map(g=>new Option(g.label,g.slug)));
  $('group-filter').value=selection;
  const live=state.groups.filter(x=>x.count>0);
  $('cache-status').textContent=`${live.length} grupos salvos localmente`;
  $('stream-status').textContent=live.length ? 'CACHE LOCAL + CELESTRAK' : 'DEMO HISTÓRICA / OFFLINE';
}
function catalogUI(){
  $('catalog-count').textContent=state.records.length.toLocaleString('pt-BR');
  const selection=$('operator-filter').value;
  $('operator-filter').replaceChildren(new Option('Todos',''),
    ...[...new Set(state.records.map(x=>x.operator).filter(Boolean))].sort().map(x=>new Option(x,x)));
  $('operator-filter').value=selection;
  $('demo-target').replaceChildren(new Option('Selecione…',''),...state.records.filter(x=>x.groups.includes('demo')).map(x=>new Option(`${x.name} · ${x.id}`,x.id)));
  if(state.selected) state.selected=state.records.find(s=>s.id===state.selected.id)||null;
  listUI(); renderScene();
}
function filtered(){
  const search=$('search').value.toLowerCase().trim(),
        group=$('group-filter').value, op=$('operator-filter').value;
  return state.records.filter(item=>(!search || item.name.toLowerCase().includes(search)||String(item.id).includes(search))
    && (!group || item.groups.includes(group)) && (!op || item.operator===op));
}
function listUI(){
  const available=filtered();state.listed=available;
  $('list-count').textContent=`${available.length.toLocaleString('pt-BR')} objetos`;
  const nodes=[];
  for(const item of available.slice(0,180)){
    const button=document.createElement('button');
    button.type='button';button.className='sat-entry'+(state.selected?.id===item.id?' selected':'');
    button.setAttribute('aria-selected',state.selected?.id===item.id?'true':'false');
    const left=document.createElement('span');
    const name=document.createElement('span');name.className='sat-name';name.textContent=short(item.name,34);
    const sub=document.createElement('span');sub.className='sat-sub';sub.textContent=`NORAD ${item.id} · ${item.groups[0]}`;
    const tag=document.createElement('span');tag.className='sat-indicator';tag.textContent=item.format==='omm'?'OMM':'TLE';
    left.append(name,sub);button.append(left,tag);button.onclick=()=>select(item.id);nodes.push(button);
  }
  if(available.length>180){
    const hint=document.createElement('p');hint.className='empty-note';
    hint.textContent='Exibindo os primeiros 180 resultados. Use a busca para localizar outros objetos.';nodes.push(hint);
  }
  if(!available.length){const hint=document.createElement('p');hint.className='empty-note';hint.textContent='Nenhum satélite corresponde aos filtros.';nodes.push(hint);}
  $('sat-list').replaceChildren(...nodes);
}
function select(id){
  const record=state.records.find(x=>x.id===Number(id));
  if(!record)return;
  state.selected=record;
  $('object-placeholder').hidden=true;$('object-detail').hidden=false;
  $('selected-name').textContent=record.name;
  $('selected-id').textContent=`NORAD ${record.id} · ${record.groups.join(', ')}`;
  $('metric-operator').textContent=record.operator||'Unknown';
  listUI();renderScene();refreshPasses();
}
function detail(){
  if(!state.selected)return;
  const record=state.selected, position=sample(record,now());
  if(!position){$('element-warning').textContent='⚠ Sem posição propagável';return;}
  $('metric-alt').textContent=fmt(position.altitude,1);
  $('metric-speed').textContent=fmt(position.velocity,2);
  $('metric-lat').textContent=fmt(position.latitude,4)+'°';
  $('metric-lon').textContent=fmt(position.longitude,4)+'°';
  $('metric-inc').textContent=fmt(record.format==='omm'? record.elements.INCLINATION : Number(record.line2.slice(8,16)),2)+'°';
  $('metric-period').textContent=fmt(meanPeriod(record),1);
  const epoch=epochOf(record);
  $('metric-epoch').textContent=epoch?timeUTC(epoch):'—';
  const ageDays=epoch?Math.abs(now()-new Date(epoch))/86400000:NaN;
  $('element-warning').textContent=Number.isFinite(ageDays)&&ageDays>14?`⚠ DADOS ANTIGOS (${Math.floor(ageDays)}d)`:' ';
  if(state.observer){
    const obs=observerAngles(record,now(),state.observer.lat,state.observer.lon);
    $('observer-live').textContent=obs?`Azimute ${fmt(obs.azimuth,1)}° · Elevação ${fmt(obs.elevation,1)}° · Distância ${fmt(obs.range,0)} km`:'Sem solução orbital.';
  }
}
function renderScene(){
  if(!globe)return;
  const items=filtered().slice(0,1200);
  if(state.selected&&!items.some(x=>x.id===state.selected.id))items.push(state.selected);
  $('render-count').textContent=globe.update(items,now(),state.selected?.id).toLocaleString('pt-BR');
  detail();
}
function observer(lat,lon){
  if(!Number.isFinite(lat)||!Number.isFinite(lon)||Math.abs(lat)>90||Math.abs(lon)>180){show('Latitude −90 a 90; longitude −180 a 180.');return;}
  state.observer={lat,lon};
  $('observer-lat').value=lat;
  $('observer-lon').value=lon;
  $('observer-status').textContent=`Observador: ${fmt(lat,4)}°, ${fmt(lon,4)}°`;
  globe?.setObserver(lat,lon);
  saveSettings({observer_lat:lat,observer_lon:lon});
  refreshPasses();detail();
}
async function refreshPasses(){
  const serial=++passSerial;
  if(!state.selected||!state.observer){$('pass-section').hidden=true;return;}
  $('pass-section').hidden=false;
  $('passes').textContent='Calculando passagens localmente…';
  try{
    const {lat,lon}=state.observer;
    const passes=await predictPasses(state.selected,lat,lon,now(),48,10,()=>passSerial!==serial);
    if(passSerial!==serial)return;
    if(!passes.length){$('passes').textContent='Nenhuma passagem completa acima de 10° nas próximas 48h.';return;}
    const nodes=[];
    for(const pass of passes.slice(0,6)){
      const item=document.createElement('div');item.className='pass-item';
      const rise=document.createElement('span');rise.textContent='Início '+timeUTC(pass.rise);
      const peak=document.createElement('b');peak.textContent='Pico '+fmt(pass.max_elevation_deg,1)+'°';
      const set=document.createElement('span');set.textContent='Fim '+timeUTC(pass.set);
      item.append(rise,peak,set);nodes.push(item);
    }
    $('passes').replaceChildren(...nodes);
  }catch(error){if(passSerial===serial)$('passes').textContent=`Erro no cálculo: ${error.message}`;}
}
function clock(){
  const instant=now();
  $('utc-clock').textContent=instant.toISOString().slice(11,19)+' UTC';
  $('sim-time').textContent=timeUTC(instant);
  $('time-offset').textContent=state.offset===0?'AGORA':`T${state.offset>0?'+':''}${state.offset}h`;
  $('time-mode-label').textContent=state.offset===0?'Modo tempo real':'Simulação orbital SGP4';
}
function offset(value){
  state.offset=Math.min(24,Math.max(-24,value));$('time-range').value=state.offset;
  clock();renderScene();refreshPasses();
}
function newData(records,groups){
  state.records=records;state.groups=groups;
  groupsUI();catalogUI();
}
function nativeEvent(json){
  try{
    const evt=JSON.parse(json);
    if(evt.type==='catalog'){newData(evt.records,evt.groups);show('TLEs importados e armazenados localmente.');}
    if(evt.type==='refresh'){
      newData(evt.records,evt.groups);
      const r=evt.result;
      show(r.status==='updated'?`CelesTrak ${r.group}: ${r.count} elementos atualizados.`:`CelesTrak ${r.group}: ${r.error||r.status}. Cache preservado.`);
    }
  }catch(error){show(`Erro na atualização: ${error.message}`);}
}
async function importReply(result){
  if(result.cancelled)return;
  if(result.ok){show(`${result.count} TLE(s) importado(s).`);$('import-dialog').close();}
  else show(result.error||'Importação falhou');
}
function bindControls(){
  $('search').oninput=()=>{listUI();renderScene();};
  $('group-filter').onchange=()=>{listUI();renderScene();};
  $('operator-filter').onchange=()=>{listUI();renderScene();};
  $('demo-target').onchange=e=>select(e.target.value);
  $('realtime').onclick=()=>offset(0);
  $('plus-hour').onclick=()=>offset(state.offset+1);
  $('minus-hour').onclick=()=>offset(state.offset-1);
  $('time-range').oninput=e=>{state.offset=Number(e.target.value);clock();renderScene();};
  $('time-range').onchange=()=>refreshPasses();
  $('theme-toggle').onclick=()=>{
    state.dark=!state.dark;
    document.documentElement.classList.toggle('light',!state.dark);
    saveSettings({theme:state.dark?'dark':'light'});
  };
  $('apply-location').onclick=()=>observer(Number($('observer-lat').value),Number($('observer-lon').value));
  $('open-import').onclick=()=>$('import-dialog').showModal();
  $('close-import').onclick=()=>$('import-dialog').close();
  $('choose-file').onclick=async()=>{try{await importReply(await fromBridge('importFile'));}catch(e){show(e.message);}};
  $('import-submit').onclick=async()=>{try{await importReply(await fromBridge('importTle',$('tle-input').value));}catch(e){show(e.message);}};
  $('load-group').onclick=async()=>{
    const group=$('group-load').value;
    saveSettings({last_group:group});
    try{
      const r=await fromBridge('updateGroup',group);
      if(!r.ok)show(r.error);
      else if(r.status==='started')show(`Baixando ${group} em segundo plano…`);
      else show(`Grupo ${group}: ${r.status}. Intervalo mínimo de atualização respeitado.`);
      $('group-filter').value=group;listUI();renderScene();
    }catch(error){show(error.message);}
  };
  $('refresh-data').onclick=async()=>{
    for(const group of ['stations','gps-ops']){
      const r=await fromBridge('updateGroup',group);
      if(!r.ok)show(r.error);
    }
    show('Verificação iniciada (ou cache ainda dentro do intervalo mínimo).');
  };
}
async function start(){
  bindControls();
  clock();setInterval(clock,1000);
  try{globe=new Globe($('globe-view'),select);}catch(error){show(`WebGL indisponível: ${error.message}`);}
  if(!window.QWebChannel||!window.qt){show('QWebChannel indisponível. Execute pelo aplicativo nativo.');return;}
  new window.QWebChannel(window.qt.webChannelTransport,async channel=>{
    bridge=channel.objects.nativeBridge;
    bridge.nativeEvent.connect(nativeEvent);
    try{
      const initial=await fromBridge('bootstrap');
      state.settings=initial.settings;
      state.dark=initial.settings.theme!=='light';
      document.documentElement.classList.toggle('light',!state.dark);
      newData(initial.records,initial.groups);
      observer(initial.settings.observer_lat,initial.settings.observer_lon);
      if(initial.records.length)select(initial.records[0].id);
      setInterval(()=>{renderScene();},2000);
    }catch(error){show(`Não foi possível abrir catálogo: ${error.message}`);}
  });
}
start();
