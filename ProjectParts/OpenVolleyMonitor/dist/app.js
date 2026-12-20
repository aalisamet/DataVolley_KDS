const byId = (id) => document.getElementById(id);
const state = {run: 0, rows: [], alarms: 0};
const zones = {V5: 4, X1: 3, V6: 2};

async function request(url, options) {
  const response = await fetch(url, options);
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || response.status);
  return data;
}

function court() {
  const filter=byId('mapSide').value;
  let counts = {};
  byId('cones').replaceChildren();
  for (const {rally} of state.rows) for (const t of rally.touches) {
    if (zones[t.attackCode] && (!filter || t.team===filter)) {
      const z=zones[t.attackCode];
      counts[z]=(counts[z]||0)+1;
    }
  }
  const real = state.real;
  byId('zoneSelector').hidden = !real;
  byId('zoneTitle').textContent = real ? 'Bölge ısı haritası' : 'Hücum çıkışları';
  if (real) {
    const touches = state.rows.flatMap(x => x.rally.touches).filter(t => t.skill === byId('skill').value && (!filter || filter===t.team));
    counts = {};
    const cones = {};
    let valid = 0, directions = 0;
    for (const t of touches) {
      if (t.endZone) {
        counts[t.endZone] = (counts[t.endZone] || 0) + 1;
        valid++;
      } else if (t.endCone) {
        cones[t.endCone] = (cones[t.endCone] || 0) + 1;
        directions++;
      }
    }
    byId('court').hidden = valid === 0;
    if (!valid) {
      element(byId('cones'),'small',directions ? 'Yön konileri · Bölge bilgisi yok' : 'Bu seçimde bölge bilgisi yok.');
      for (const [key,n] of Object.entries(cones)) {
        const line=element(byId('cones'),'div','');
        element(line,'b','K'+key);
        const bar=element(line,'progress','');
        bar.max=directions;bar.value=n;bar.setAttribute('aria-label','Koni '+key);
        element(line,'span',n);
      }
    }
    byId('zoneNote').textContent = 'Bölge ' + valid + '/' + touches.length +
      ' · Eksik ' + (touches.length-valid-directions) + ' · Yön konisi ' + directions +
      (directions ? ' (' + Object.entries(cones).map(([k,v]) => 'K'+k+' × '+v).join(', ') + ')' : '') +
      '. Kodlar fiziksel iniş ölçümü değildir.';
  }
  if (!real) {
    byId('court').hidden = !Object.keys(counts).length;
    byId('zoneNote').textContent='Sentetik kombinasyonlardan türetilen çıkışlar. İniş konumu ölçülmüyor.';
  }
  const max = Math.max(1, ...Object.values(counts));
  byId('court').replaceChildren(...(real ? [4,3,2,7,8,9,5,6,1] : [4,3,2,5,6,1]).map(zone => {
    const tile = document.createElement('div');
    tile.className = 'zone';
    const count = counts[zone] || 0;
    tile.style.setProperty('--fill', (0.75 * count / max).toFixed(2));
    element(tile,'small','B'+zone);
    element(tile,'strong',count);
    if(count/max>.6) tile.classList.add('dense');
    return tile;
  }));
}

function attackStatus(analysis) {
  const attacks = analysis.assessments.filter(a => a.type === 'EFFICIENCY_COLLAPSE');
  if (!attacks.length) return 'Veri yetersiz';
  return attacks.some(a => a.conditionMet) ? 'Eşik aşıldı' : 'Alarm yok';
}

const number = n => n.toLocaleString('tr-TR', {minimumFractionDigits: 3, maximumFractionDigits: 4});
const teamName = side => byId(side === 'HOME' ? 'homeName' : 'awayName').textContent;

function rotationEvidence(rows, rally, evidence) {
  const losses = [];
  for (let i = rally.sequence - 1; i >= 0; i--) {
    const row = rows[i];
    if (row.rally.setNumber !== rally.setNumber) break;
    const item = row.analysis.assessments.find(({evidence: e}) =>
      e.rotation === evidence.rotation && e.team === evidence.team);
    if (!item) continue;
    if (!item.evidence.sideoutWon) losses.unshift(row.rally.sequence);
    if (item.evidence.previousCusum === 0) break;
  }
  return losses;
}

function element(parent, tag, text, cls = '') {
  const node = document.createElement(tag);
  node.className = cls;
  node.textContent = text;
  parent.append(node);
  return node;
}

function jump(parent, sequence, text) {
  const button = element(parent, 'button', text || '#' + sequence);
  button.type = 'button';
  button.onclick = () => inspectRow(state.rows[sequence - 1]);
  return button;
}

function evidencePanel(subject, rally) {
  const box = element(byId('evidence'), 'div', '', 'case');
  const {share, rotations, guidance, rallies, related} = subject;
  if (share) {
    element(box, 'h3', 'Hücum payı · 10 rallilik karşılaştırma');
    for (const [name, value] of [['Güncel',share.current], ['Önceki',share.previous], ['Geçmiş',share.history]]) {
      const row = element(box, 'div', '', 'measure');
      element(row, 'span', name + (value.start ? '  #' + value.start + '–' + value.end : ''));
      const bar = element(row, 'progress', '');
      bar.max = 1;
      bar.value = value.rate ?? 0;
      bar.setAttribute('aria-label', name);
      element(row, 'span', value.player + '/' + value.team +
        (value.rate == null ? ' · yetersiz' : ' · %' + (100*value.rate).toFixed(1).replace('.',',')));
    }
    element(box, 'h3', 'Rotasyonlara göre verim');
    element(box, 'small', 'Son 10 ralli ve pencere öncesi maç geçmişi. Çizgi, deneme olmadığını gösterir.');
    const grid = element(box, 'div', '', 'rotations');
    for (let i=1;i<=6;i++) {
      const r = rotations[i];
      const prior = subject.priorRotations[i];
      const cell = element(grid,'div','');
      element(cell,'small','P' + i + ' · ' + r.attempts + ' deneme');
      element(cell,'b',r.efficiency == null ? '—' : number(r.efficiency),r.efficiency<0 ? tone(subject.team) : '');
      element(cell,'small',r.errors+' hata · '+r.blocked+' blok');
      element(cell,'small',r.firstAfterReception+' ilk · '+r.other+' diğer');
      element(cell,'small','Önce ' + (prior.efficiency == null ? '—' : number(prior.efficiency)) + ' · ' + prior.attempts + ' deneme');
    }
    if (rotations.unknown.attempts) element(box,'p','Konumu bilinmeyen hücum ' + rotations.unknown.attempts);
  }
  if (subject.distribution) {
    const d = subject.distribution;
    element(box,'h3','Pas dağılımı · Takım eşleşmesi ' + d.paired + '/' + d.attempts);
    element(box,'small','Eşleşme koşulu · '+Object.entries(d.sensitivity)
      .map(([t,ok]) => '%'+t+' '+(ok ? 'geçti' : 'yetersiz')).join(' · '));
    if (d.reason) element(box,'p',d.reason);
    for (const s of d.setters) {
      element(box,'p','Forma ' + s.setter + ' tarafından bu oyuncuya verilen eşleşmiş paslar · Önceki ' +
        s.previous.n+'/'+s.previous.d+' · Güncel '+s.current.n+'/'+s.current.d);
      for (const [name,v] of [['Önceki',s.previous],['Güncel',s.current]]) {
        const line=element(box,'div','','measure');
        element(line,'span',name);
        const bar=element(line,'progress','');
        bar.setAttribute('aria-label',name+' pas payı');
        bar.max=v.d;
        bar.value=v.n;
        element(line,'span',pct(v.n,v.d));
      }
    }
  }
  if (subject.triggerRange) element(box,'small','Temas aralığı · #'+subject.triggerRange.join('–'));
  const reception = subject.receptions;
  element(box,'h3','Manşet sonrası ilk hücum · ' + reception.chains.length + ' zincir');
  if (!reception.chains.length) element(box,'p','Bu aralıkta eşleşen ilk hücum yok.');
  for (const c of reception.chains) {
    const chain=element(box,'div','','chain');
    jump(chain,c.sequence);
    element(chain,'span','Manşet '+(c.receiver ?? '?')+' ('+(c.reception ?? '?')+')');
    element(chain,'span','→ Pas '+(c.setter ?? 'bilinmiyor'));
    const outcomes={'=':'Hata','/':'Blok','#':'Sayı'};
    element(chain,'b','→ Hücum '+(c.attacker ?? '?')+' · '+(outcomes[c.outcome] ?? c.outcome ?? '?'),
      ['=','/'].includes(c.outcome) ? tone(subject.team) : '');
  }
  const service = subject.serves;
  element(box,'h3','Rakip servis dağılımı');
  const breakdown = counts => {
    const total = Object.values(counts).reduce((a,b) => a+b,0);
    return Object.entries(counts).map(([id,n]) => id+' ('+n+'/'+total+')').join(', ') || 'bilinmiyor';
  };
  if (!Object.keys(service.servers).length) element(box,'p','Eşleşen servis yok.');
  for (const [server,s] of Object.entries(service.servers)) {
    element(box,'p','Servisçi '+server+' · #'+s.rallies.join(', #')+' · Karşılayan '+
      breakdown(s.receivers)+' · Bölge '+breakdown(s.zones)+' · Hata '+s.errors+' · Ace '+s.aces+
      ' · Eksik karşılayan '+s.unknown+' · Eksik bölge '+s.noZone);
  }
  if (service.missing) element(box,'small','Belirsiz servis kaydı '+service.missing);
  const blocks = subject.blocks;
  element(box,'h3','Rakip blokları');
  if (blocks.attempts) {
    element(box,'p','Doğrulanan doğrudan kayıp '+blocks.confirmed.length+'/'+blocks.attempts+
      ' · Oyun devam etti '+blocks.continued.length+
      (blocks.continued.length ? ' (#'+blocks.continued.join(', #')+')' : '')+
      ' · Eşleşmeyen '+blocks.unpaired.length+' · Çelişkili '+blocks.conflicting.length);
  } else element(box,'p','Geçerli hücum yok.');
  for (const text of guidance.findings) element(box,'p',text);
  for (const text of guidance.review) element(box,'p',text,'review');
  for (const text of guidance.limits) element(box,'p',text,'limit');
  const refs = element(box,'div','','links');
  element(refs,'small','Kaynak ralliler');
  for (const n of rallies) jump(refs,n);
  for (const other of related) element(box,'p','İlişkili alarm · ' + (other.playerId || 'P'+other.rotation) +
    ' · Ortak ralliler ' + other.rallies.join(', '));
}

function timeline() {
  const side = byId('teamFilter').value;
  const player = byId('playerFilter');
  const pool = new Set(state.rows.flatMap(row => row.rally.touches)
    .filter(t => t.skill === 'ATTACK' && t.playerId && (!side || t.team === side))
    .map(t => t.team + ' ' + t.playerId));
  const last = player.value;
  player.replaceChildren(new Option('Tüm oyuncular',''));
  for (const key of [...pool].sort()) player.add(new Option(key,key));
  if (pool.has(last)) player.value = last;
  const strip = byId('timeline');
  strip.replaceChildren();
  const match = e => (!side || side === e.team) && (!player.value || e.team+' '+e.playerId === player.value);
  let count = 0;
  for (const item of state.rows) {
    const hits = item.analysis.alerts.filter(a => match(a.evidence));
    if (!hits.length) continue;
    count += hits.length;
    for (const hit of hits) {
      const e=hit.evidence;
      const b=jump(strip,item.rally.sequence,'#'+item.rally.sequence+' · '+e.team+' '+(e.rotation?'P'+e.rotation:e.playerId));
      b.className=tone(e.team);
      b.onclick=()=>inspectRow(item,true,hit);
    }
  }
  if (!count) element(strip,'small','Seçime uygun alarm yok.');
  const q = state.rows.at(-1)?.context?.quality;
  byId('quality').textContent = q ? 'Rotasyon '+q.rotations+'/'+q.rallies+' · Pasla eşleşen hücum '+
    q.paired+'/'+(q.skills.ATTACK || 0)+' · '+count+' seçili alarm' : 'Kontrollü simülasyon · '+count+' seçili alarm';
}

function overview(rally, analysis, context, target) {
  const box = byId('metrics');
  box.replaceChildren();
  byId('overview').hidden = false;
  const hit = target || analysis.alerts.find(a => a.evidence.playerId) || analysis.alerts[0] ||
    analysis.assessments.find(a => a.conditionMet) || analysis.assessments.find(a => a.evidence.playerId)
    || analysis.assessments[0];
  const e = hit?.evidence;
  const subject = context?.subjects.find(s => s.team === e?.team &&
    (e.rotation ? s.rotation === e.rotation : s.playerId === e.playerId));
  const who = e ? ' · '+e.team+' '+(e.rotation ? 'P'+e.rotation : e.playerId) : '';
  byId('focusTitle').textContent = 'Seçili ralli #'+rally.sequence+who;
  function metric(name,value) {
    const cell = element(box,'div','');
    element(cell,'small',name);
    element(cell,'strong',value);
  }
  const fraction = v => v.rate == null ? 'Yetersiz' : v.player+'/'+v.team;
  if (e?.playerId) {
    metric('Hücum verimi',number(e.efficiency));
    if (subject) {
      metric('Önceki hücum payı',fraction(subject.share.previous));
      metric('Güncel hücum payı',fraction(subject.share.current));
      metric('Blokla kayıp',subject.blocks.confirmed.length+'/'+subject.blocks.attempts);
    } else {
      metric('Hücum',e.attempts);
      metric('Hata',e.errors);
      metric('Blokla kayıp',e.blocked);
    }
  } else if (e) {
    metric('Beklenen side-out','%'+number(100*e.expectedSideoutProbability));
    metric('Önceki CUSUM',number(e.previousCusum));
    metric('Güncel CUSUM',number(e.cusum));
    metric('Alarm sınırı','> '+number(e.threshold));
  }
  const status = !hit ? 'Veri yetersiz' : analysis.alerts.some(a=>a.type===hit.type &&
    a.evidence.team===e.team && a.evidence.playerId===e.playerId && a.evidence.rotation===e.rotation) ? 'Yeni alarm' :
    hit.conditionMet ? 'İhlal sürüyor' : 'Alarm yok';
  byId('focusNote').textContent = [status,subject?.guidance.review[0],
    !context && 'Simülasyon · Pas, manşet ve blok ilişkileri için DataVolley kaydını açın.'].filter(Boolean).join(' · ');
}
byId('openEvidence').onclick = () => byId('evidence').scrollIntoView({block:'start'});

function detectorChart(panel,rally,e) {
  const series = [];
  for (const item of state.rows) {
    if (item.rally.sequence > rally.sequence) break;
    if (item.rally.setNumber !== rally.setNumber) continue;
    const point = item.analysis.assessments.find(({evidence:v})=>v.team===e.team &&
      (e.rotation ? v.rotation===e.rotation : v.playerId===e.playerId));
    if (!point) continue;
    const v=point.evidence;
    series.push({item,point,value:e.rotation ? v.cusum : (v.residual ?? v.efficiency)});
  }
  const values=series.slice(-16);
  const box=element(panel,'div','','series');
  const metric=e.rotation ? 'CUSUM' : (e.residual == null ? 'Verim' : 'Beklenenden sapma');
  element(box,'small',metric+' · Aynı setteki son '+values.length+' uygun gözlem · Kesikli çizgi eşik');
  const graph=element(box,'div','','bars');
  const low=Math.min(0,e.threshold,...values.map(x=>x.value));
  const high=Math.max(0,e.threshold,...values.map(x=>x.value));
  const scale=n=>100*(n-low)/(high-low||1);
  graph.style.setProperty('--limit',scale(e.threshold)+'%');
  for(const {item,point,value} of values) {
    const button=element(graph,'button','',point.conditionMet ? tone(e.team) : '');
    button.title='#'+item.rally.sequence+' · '+metric+' '+number(value);
    button.setAttribute('aria-label',button.title);
    button.onclick=()=>inspectRow(item,true,point);
    const bar=element(button,'i','');
    bar.style.bottom=Math.min(scale(0),scale(value))+'%';
    bar.style.height=Math.abs(scale(value)-scale(0))+'%';
    element(button,'span','#'+item.rally.sequence);
  }
}

function inspectRow({rally, analysis, context}, scroll = true, target = null) {
  if (scroll) state.pinned=true;
  state.focus=rally.sequence;
  byId('moment').textContent='Seçili #'+rally.sequence+' · Set '+rally.setNumber+' · '+rally.scoreAfter.HOME+'–'+rally.scoreAfter.AWAY;
  byId('latest').hidden=rally.sequence===state.rows.length && !state.pinned;
  state.target=target;
  priorPanel();
  renderConcentration();
  overview(rally, analysis, context, target);
  if (state.rows.length) {
    byId('plotSet').value=rally.setNumber;
    drawPlot();
    byId('cursor').value=rally.sequence;
    drawPlot();
    byId('advice').replaceChildren();
    for (const side of [state.side,opposite(state.side)]) advice(dataFor(side));
  }
  const panel = byId('evidence');
  panel.replaceChildren();
  function line(tag, text, css = '') {
    const el = document.createElement(tag);
    el.textContent = text;
    el.className = css;
    panel.append(el);
  }
  line('h2', 'Ralli #' + rally.sequence + ' · Set ' + rally.setNumber + ' · ' +
    rally.scoreAfter.HOME + '–' + rally.scoreAfter.AWAY);
  line('small', byId('activeModel').textContent);
  if (!analysis.assessments.some(a => a.evidence.rotation)) {
    line('p', 'Rotasyon için veri yetersiz. Servis veya alıcı rotasyonu belirsiz.');
  }
  if (attackStatus(analysis) === 'Veri yetersiz') {
    line('p', 'Hücum için veri yetersiz. Aynı sette ' + state.model.window +
      ' ralli ve oyuncu başına en az 5 geçerli hücum gerekiyor.');
  }
  const ordered = [...analysis.assessments].sort((a,b) =>
    Number(b===target)-Number(a===target) || Number(b.conditionMet)-Number(a.conditionMet));
  for (const {conditionMet, evidence: e} of ordered) {
    const who = teamName(e.team) + (e.rotation ? ' · P' + e.rotation : ' · Forma ' + e.playerId);
    line('h3', who + (conditionMet ? ' · Eşik aşıldı' : ' · Alarm yok'), conditionMet ? tone(e.team) : '');
    if (e.rotation) {
      const losses = rotationEvidence(state.rows, rally, e);
      line('p', 'Beklenen side-out %' + number(100 * e.expectedSideoutProbability) +
        ' · CUSUM ' + number(e.previousCusum) + ' → ' + number(e.cusum) +
        ' · Alarm sınırı > ' + number(e.threshold));
      line('p', 'Birikimdeki kayıp rallileri ' + (losses.length ? '#' + losses.join(', #') : 'yok'));
      if (conditionMet && !context) line('strong', 'Bu rotasyondaki servis karşılama düzenini ve ilk hücuma geçişi inceleyin.');
    } else {
      line('p', '#' + e.firstSequence + '–' + rally.sequence + ' · ' + e.attempts +
        ' hücum · ' + e.kills + ' sayı · ' + e.errors + ' hata · ' + e.blocked +
        ' blok · Verim ' + number(e.efficiency));
      line('p', e.expectedEfficiency == null ? 'Verim sınırı ≤ ' + number(e.threshold) :
        'Beklenen ' + number(e.expectedEfficiency) + ' · Sapma ' + number(e.residual) +
        ' · Sapma sınırı ≤ ' + number(e.threshold) + ' · Önceki hücum ' + e.referenceAttacks +
        ' · Sabit kural ' + (e.fixedThresholdMet ? 'işaretledi' : 'işaretlemedi'));
      if (conditionMet && !context) line('strong', 'Bu aralıktaki manşet, pas ve hücum zincirini birlikte inceleyin.');
    }
    detectorChart(panel,rally,e);
    const subject = context?.subjects.find(s => s.team === e.team &&
      (e.rotation ? e.rotation === s.rotation : e.playerId === s.playerId));
    if (subject) evidencePanel(subject, rally);
  }
  line('p', 'Temaslar · ' + (rally.touches.map(t =>
    t.team + ' ' + (t.playerId ?? '?') + ' ' + t.skill + ' ' + (t.evaluationCode ?? '?')).join(' → ') || 'Kayıt yok'));
  byId('detail').textContent = JSON.stringify({model:state.model, rally, analysis, context}, null, 2);
  if (scroll) panel.scrollIntoView({block:'start'});
}

function renderRows() {
  const selected = byId('only').checked ? state.rows.filter(row => row.analysis.anomalous) : state.rows;
  byId('rows').replaceChildren(...selected.slice().reverse().map(({rally, analysis}) => {
    const tr = document.createElement('tr');

    const button = document.createElement('button');
    button.type = 'button';
    button.textContent = '#' + rally.sequence;
    button.onclick = () => inspectRow(state.rows[rally.sequence-1]);
    tr.insertCell().append(button);
    for (const val of [rally.setNumber, `${rally.scoreAfter.HOME}–${rally.scoreAfter.AWAY}`,
      rally.servingTeam ?? 'Bilinmiyor', rally.winnerTeam,
      attackStatus(analysis),
      ]) {
      tr.insertCell().textContent = val;
    }
    const status=tr.insertCell();
    for (const a of analysis.assessments.filter(a=>a.conditionMet)) {
      const e=a.evidence;
      element(status,'span',e.team+' '+(e.rotation ? 'P'+e.rotation : e.playerId)+
        (analysis.alerts.some(v=>v.type===a.type && v.evidence.team===e.team &&
          v.evidence.playerId===e.playerId && v.evidence.rotation===e.rotation) ? ' · Yeni alarm' : ' · İhlal sürüyor'),tone(e.team));
    }
    if (!status.children.length) status.textContent=rally.rotationExclusion ? 'Rotasyon atlandı' : 'Alarm yok';
    return tr;
  }));
}

function update(items) {
  if (!items.length) return;
  for (const item of items) {
    const {rally, analysis} = item;
    state.rows.push(item);
    for (const alert of analysis.alerts) {
      if (!state.alarms) byId('alerts').replaceChildren();
      const {team, rotation, playerId, cusum, efficiency} = alert.evidence;
      const li = document.createElement('li');
      const link = document.createElement('button');
      link.type = 'button';
      link.dataset.team=team;
      link.onclick = () => inspectRow(item,true,alert);
      li.append(link);
      link.textContent = rotation ? `#${rally.sequence} · ${team} P${rotation} · CUSUM ${cusum.toFixed(2)}`
        : `#${rally.sequence} · ${team} ${playerId} · Hücum verimi ${efficiency.toFixed(2)}`;
      byId('alerts').prepend(li);

      state.alarms++;
    }
  }
  if (!state.pinned) inspectRow(items.at(-1),false);
  const {rally} = items.at(-1);
  byId('homeScore').textContent = rally.scoreAfter.HOME;
  byId('awayScore').textContent = rally.scoreAfter.AWAY;
  byId('set').textContent = 'Set ' + rally.setNumber;
  dashboard();
  byId('alarmCount').textContent = state.alarms;
  court();
  timeline();
  renderRows();
}

// All match totals are derived from received rows. Selected rally details stay local to that row.
state.side = 'HOME';
const opposite = side => side === 'HOME' ? 'AWAY' : 'HOME';
const tone = side => side === state.side ? 'risk' : 'chance';
const pct = (a,b) => b ? '%' + (100*a/b).toLocaleString('tr-TR',{maximumFractionDigits:1}) : '—';
function dataFor(side) {
  const result = {side, hits:[], rotations:[], attacks:[], serves:[], players:new Map()};
  for (const item of state.rows) {
    for (const a of item.analysis.alerts) if (a.evidence.team === side) result.hits.push({item,a});
    for (const {evidence:e} of item.analysis.assessments) {
      if (e.team === side && e.rotation) result.rotations.push(e);
    }
    for (const t of item.rally.touches) {
      if (t.team !== side) continue;
      if (t.skill === 'SERVE') result.serves.push(t);
      if (t.skill !== 'ATTACK' || !['#','=','/','+','-','!'].includes(t.evaluationCode)) continue;
      result.attacks.push(t);
      const key = t.playerId || '?';
      if (!result.players.has(key)) result.players.set(key,[]);
      result.players.get(key).push(t);
    }
  }
  return result;
}
const codeCount = (list,code) => list.filter(t => t.evaluationCode === code).length;
const wins = list => list.filter(e => e.sideoutWon).length;
const net = list => list.length ? number((codeCount(list,'#')-codeCount(list,'=')-codeCount(list,'/'))/list.length) : '—';

function alarmAt(hits,rows,target) {
  const key=a=>JSON.stringify([a.type,a.evidence.team,a.evidence.playerId,a.evidence.rotation]);
  const latest=new Map(), starts=new Map();
  for(const row of rows) for(const a of row.analysis.assessments) latest.set(key(a),{row,a});
  const end=rows.at(-1)?.rally;
  for(const hit of hits) if(hit.item.rally.sequence<=end?.sequence) starts.set(key(hit.a),hit);
  const candidates=[];
  for(const [id,hit] of starts) {
    const point=latest.get(id);
    const status=hit.item.rally.setNumber!==end.setNumber ? 'Set kapandı' :
      hit.item.rally.sequence===end.sequence ? 'Yeni alarm' :
      !point || (hit.a.evidence.playerId && point.row.rally.sequence!==end.sequence) ? 'Güncel veri yetersiz' :
      point.a.conditionMet ? 'İhlal sürüyor' : 'Alarm kapandı';
    const active=['Yeni alarm','İhlal sürüyor'].includes(status);
    candidates.push({...hit,status,active,point,selected:target && id===key(target)});
  }
  return candidates.sort((x,y)=>Number(y.active)-Number(x.active) ||
    Number(!!y.selected)-Number(!!x.selected) || y.item.rally.sequence-x.item.rally.sequence)[0];
}

function advice(data) {
  const own = data.side === state.side;
  const card = element(byId('advice'),'article','',tone(data.side));
  const until=state.focus||state.rows.length;
  const hit=alarmAt(data.hits,state.rows.slice(0,until),state.target);
  element(card,'small',(own ? 'TAKIMIM · RİSK' : 'RAKİP · FIRSAT')+' / '+teamName(data.side)+' · #'+until);
  if (!hit) {
    element(card,'h3','Henüz alarm yok');
    element(card,'p','Yeterli gözlem ve eşik aşımı bekleniyor.');
    return;
  }
  const {a,item,status,active,point} = hit, e = a.evidence;
  const observed=active && point ? point.row : item;
  const subject = observed.context?.subjects.find(s => s.team === data.side &&
    (e.rotation ? e.rotation === s.rotation : e.playerId === s.playerId));
  element(card,'h3',status+' · '+(e.rotation ? 'P'+e.rotation+' karşılama' : 'Forma '+e.playerId+' hücum verimi'));
  if (!active) {
    element(card,'p','Geçmiş kayıt. Güncel öneri üretilmedi.');
    element(card,'button','Kaydı aç #'+item.rally.sequence).onclick=()=>inspectRow(item,true,a);
    return;
  }
  if(subject?.share) {
    const {current:c,previous:p}=subject.share;
    if(c.rate!=null && p.rate!=null) {
      const d=(c.rate-p.rate)*100;
      element(card,'p','Hücum payı · 10’ar ralli · '+p.player+'/'+p.team+' → '+c.player+'/'+c.team+
        ' ('+(d>0?'+':'')+d.toFixed(2).replace('.',',')+' yüzde puan)');
    }
    const blocks=subject.blocks;
    if(blocks.attempts) element(card,'small','Doğrulanmış blok kaybı '+blocks.confirmed.length+'/'+blocks.attempts+' · Neden kesinleşmedi.');
    const refs=element(card,'div','','bar');
    for(const n of subject.rallies.filter(n=>n<=until)) jump(refs,n);
  }
  if(own && state.archived) element(card,'p','Önceki maçlarda takımın '+(e.rotation?'manşet':'hücum')+
    ' hata oranı · '+priorRate(priorFor(state.archived,data.side),e.rotation?'reception':'attack'));
  const review = subject?.guidance.review || [];
  const adviceText = review.join(' ') || (e.rotation ? 'Bu rotasyondaki servis karşılama düzenini inceleyin.' : 'Hücum öncesindeki manşet ve pas dizisini karşılaştırın.');
  element(card,'p',own ? adviceText : (e.rotation
    ? 'Rakibin bu rotasyondaki karşılama kayıplarını ve ilk hücuma geçişini inceleyin.'
    : 'Rakibin bu oyuncuya verdiği pasları ve hücum sonuçlarını kendi blok düzeninizle karşılaştırın.'));
  if (!own) element(card,'small','Rakip değerlendirmesi · Alarm verisine dayalı inceleme');
  const footer = element(card,'div','','bar');
  element(footer,'span','Başlangıç · '+(e.rotation ? 'CUSUM '+number(e.cusum)+' > '+number(e.threshold) :
    e.attempts+' hücum · Verim '+number(e.efficiency)));
  const action = element(footer,'button','Başlangıç'+' #'+item.rally.sequence+' ↗');
  action.onclick = () => inspectRow(item,true,a);
}

function dashboard() {
  renderPhases();
  priorPanel();
  renderConcentration();
  const own = dataFor(state.side), rival = dataFor(opposite(state.side));
  for (const id of ['advice','kpis','comparison','rotationChart','players','sets']) byId(id).replaceChildren();
  for (const data of [own,rival]) advice(data);
  const sets = new Map();
  for (const {rally:r} of state.rows) sets.set(r.setNumber,r.scoreAfter);
  const last = state.rows.at(-1)?.rally;
  const completed = [...sets.entries()].filter(([n,score])=>n<last.setNumber ||
    (Math.max(score.HOME,score.AWAY)>=(n===5?15:25) && Math.abs(score.HOME-score.AWAY)>=2));
  const homeWins = completed.filter(([,score])=>score.HOME>score.AWAY).length;
  byId('matchScore').textContent = 'Son durum · Setler '+homeWins+'–'+(completed.length-homeWins);
  for (const [set,score] of sets) element(byId('sets'),'span','S'+set+'   '+score.HOME+'–'+score.AWAY);
  const metrics = [
    ['Toplam ralli',state.rows.length,sets.size+' set · İki takım'],
    ['Karşılarken kazanılan',pct(wins(own.rotations),own.rotations.length),wins(own.rotations)+' / '+own.rotations.length+' karşılama'],
    ['Hücum verimi',net(own.attacks),own.attacks.length+' deneme'],
    ['Takım uyarıları',own.hits.length,own.hits.filter(h=>h.a.evidence.rotation).length+' rotasyon alarmı','risk'],
    ['Rakip uyarıları',rival.hits.length,rival.hits.filter(h=>h.a.evidence.playerId).length+' hücum alarmı','chance']
  ];
  for (const [title,value,note,cls] of metrics) {
    const box = element(byId('kpis'),'article','',cls);
    element(box,'small',title);
    const v = element(box,'strong',value);
    if (title === 'Toplam ralli') v.id='rally';
    element(box,'span',note);
  }
  for (const [label,get,error] of [
    ['Hücum sayısı',d=>codeCount(d.attacks,'#')],
    ['Hücum hatası',d=>codeCount(d.attacks,'='),true],
    ['Blokta kalan',d=>codeCount(d.attacks,'/'),true],
    ['Servis sayısı (ace)',d=>d.serves.length ? codeCount(d.serves,'#') : null],
    ['Servis hatası',d=>d.serves.length ? codeCount(d.serves,'=') : null,true]
  ]) {
    const pair = [get(own),get(rival)];
    const row = element(byId('comparison'),'div','','duel');
    for (const i of [0,1]) {
      if (i) element(row,'span',label);
      const cell = element(row,'b',pair[i] ?? '—',error ? (i ? 'chance':'risk') : '');
      const bar = element(cell,'i','');
      bar.style.width = 100*pair[i]/Math.max(1,...pair)+'%';
    }
  }
  const chart = byId('rotationChart');
  element(chart,'small','Takımım  /  Rakip');
  for (let i=1;i<=6;i++) {
    const row = element(chart,'div','','rot');
    element(row,'b','P'+i);
    for (const data of [own,rival]) {
      const values = data.rotations.filter(e=>Number(e.rotation)===i);
      const line = element(row,'div','');
      const bar = element(line,'progress','');
      bar.max = values.length || 1;
      bar.value = wins(values);
      bar.setAttribute('aria-label',teamName(data.side)+' P'+i);
      element(line,'span',values.length ? wins(values)+'/'+values.length : '—');
    }
  }
  byId('roster').textContent = teamName(state.side)+' · Maç geneli';
  for (const [id,list] of [...own.players].sort((a,b)=>b[1].length-a[1].length)) {
    const tr = byId('players').insertRow();
    tr.insertCell().textContent = id;
    const cell = tr.insertCell();
    const bar = element(cell,'progress','');
    bar.max = own.attacks.length;
    bar.value = list.length;
    bar.setAttribute('aria-label','Forma '+id+' hücum payı');
    element(cell,'span',pct(list.length,own.attacks.length));
    for (const v of [list.length,codeCount(list,'#'),codeCount(list,'='),codeCount(list,'/'),net(list)]) {
      const td = tr.insertCell();
      td.textContent = v;
      if ([4,5].includes(td.cellIndex) && v) td.className='risk';
    }
    const hits = own.hits.filter(h=>h.a.evidence.playerId === id);
    const last = tr.insertCell();
    if (hits.length) element(last,'button',hits.length+' · Son #'+hits.at(-1).item.rally.sequence,'risk').onclick =
      () => inspectRow(hits.at(-1).item,true,hits.at(-1).a);
    else last.textContent='—';
  }
  const select = byId('plotSet'), prior = Number(select.value);
  select.replaceChildren(...[...sets.keys()].map(n=>new Option('Set '+n,n)));
  select.value = sets.has(prior) ? prior : sets.size;
  drawPlot();
  for (const b of byId('side').children) b.setAttribute('aria-pressed',b.dataset.side===state.side);
  for (const link of document.querySelectorAll('[data-team]')) link.className=tone(link.dataset.team);
}

function drawPlot() {
  const rows = state.rows.filter(x=>x.rally.setNumber===Number(byId('plotSet').value));
  const plot = byId('plot'), cursor = byId('cursor');
  plot.replaceChildren();
  byId('legend').replaceChildren();
  byId('seek').hidden = !rows.length;
  if (!rows.length) return;
  const max = Math.max(5,Math.ceil(Math.max(...rows.map(x=>Math.max(x.rally.scoreAfter.HOME,x.rally.scoreAfter.AWAY)))/5)*5);
  cursor.min=rows[0].rally.sequence;
  cursor.max=rows.at(-1).rally.sequence;
  const n=Number(cursor.value);
  const r=state.rows[n-1].rally;
  byId('reveal').textContent='#'+n+' · '+r.scoreAfter.HOME+'–'+r.scoreAfter.AWAY+' ↗';
  const svg = document.createElementNS('http://www.w3.org/2000/svg','svg');
  svg.setAttribute('viewBox','0 0 620 214');
  svg.setAttribute('aria-label','Ev ve konuk takımlarının set boyunca skorları');
  plot.append(svg);
  function shape(tag,attrs,text='') {
    const node=document.createElementNS(svg.namespaceURI,tag);
    for (const [key,val] of Object.entries(attrs)) node.setAttribute(key,val);
    node.textContent=text;
    svg.append(node);
  }
  const x=i=>30+572*i/rows.length, y=v=>186-171*v/max;
  for(let i=0;i<=max;i+=5) {
    shape('path',{d:'M30 '+y(i)+' H602',stroke:'#dce3ef','stroke-dasharray':'4 4'});
    shape('text',{x:3,y:y(i)+4},i);
  }
  rows.forEach(({rally},i)=>{
    if(i%Math.ceil(rows.length/7)===0) shape('text',{x:x(i+1)-10,y:209},'#'+rally.sequence);
  });
  shape('path',{d:'M'+x(n-Number(cursor.min)+1)+' 10 V186',stroke:'#8392a8'});
  for (const [side,color] of [[state.side,'#4f55e5'],[opposite(state.side),'#e99520']]) {
    element(byId('legend'),'span',teamName(side)).style.setProperty('--series',color);
    const d='M30 186 '+rows.map(({rally},i)=>'L'+x(i+1)+' '+y(rally.scoreAfter[side])).join(' ');
    shape('path',{d,stroke:color,'stroke-width':3.4,fill:'none','stroke-linejoin':'round'});
    shape('circle',{cx:x(n-Number(cursor.min)+1),cy:y(r.scoreAfter[side]),r:5,fill:color,stroke:'white','stroke-width':2});
  }
}

byId('plotSet').onchange=()=>{byId('cursor').value=byId('cursor').max;drawPlot();};
byId('cursor').oninput=drawPlot;
byId('reveal').onclick=()=>inspectRow(state.rows[Number(byId('cursor').value)-1]);
byId('mapSide').onchange=court;
byId('latest').onclick=()=>{
  state.pinned=false;
  if(state.rows.length) inspectRow(state.rows.at(-1),false);
};
byId('settings').onclick=()=>{
  if(!byId('archiveFilter').value || byId('archiveFilter').value==='all'){
    byId('archiveFilter').value='';
    filterArchive();
  }
  byId('config').showModal();
};
byId('close').onclick=()=>byId('config').close();
for (const b of byId('side').children) b.onclick=()=>{
  state.side=b.dataset.side;
  if(state.real && state.activeClubs) showClub(state.activeClubs[state.side==='HOME'?0:1]);
  byId('scoreBar').classList.toggle('visiting',state.side==='AWAY');
  dashboard();
  timeline();
  renderRows();
  if (state.focus) {
    const set=byId('plotSet').value, n=byId('cursor').value;
    inspectRow(state.rows[state.focus-1],false,state.target);
    byId('plotSet').value=set;
    drawPlot();
    byId('cursor').value=n;
    drawPlot();
  }
};

dashboard();

function sourceChanged() {
  const real = byId('source').value === 'DATAVOLLEY';
  byId('archiveLabel').hidden=!real;
  byId('browsePlayers').hidden=!real || !profileClubs.has(byId('archiveFilter').value);
  byId('homeLabel').hidden=byId('awayLabel').hidden=real;
  const home=byId('simHome').value, away=byId('simAway');
  for(const opt of away.options) opt.disabled=opt.value===home;
  if(away.value===home) away.value=[...away.options].find(o=>!o.disabled).value;
  byId('pilot').disabled=!real || !byId('pilot').value;
  byId('pilotLabel').hidden = byId('modelLabel').hidden = !real;
  const eligible = ['2019-03-01','2020-08-11'].includes(byId('pilot').value);
  for (const option of [...byId('model').options].slice(2)) option.disabled = !eligible;
  if (byId('model').selectedOptions[0].disabled) byId('model').value = 'demo';
  byId('scenarioLabel').hidden = byId('seedLabel').hidden = real;
  byId('seed').disabled = real;
  const issue = byId('pilot').selectedOptions[0]?.dataset.error;
  byId('notice').hidden = !real;
  byId('notice').textContent = !byId('pilot').value ? 'Önce takımınızı seçin.' : issue || (eligible ? 'Sabit ve öğrenilmiş yöntemleri aynı 10 ralliyle karşılaştırabilirsiniz.' : 'Öğrenilmiş seçenekler yalnız 2019 ve 2020 test maçlarında açılır.');
  const archived=archiveById.get(byId('pilot').value);
  if (archived) byId('notice').textContent='Arşiv · Sabit veya demo modeli. '+
    (archived.warnings?'Rotasyon geçişi şüpheli, rotasyon analizi kapalı. ':'')+
    (archived.group==='US'?'Sezon ve maç yılı çelişkili. Hücum varış bölgesi doğrulanamadı.':'');
  byId('start').disabled = real && (!byId('pilot').value || Boolean(issue));
}
// Archive aggregates are retrospective. They never feed a detector.
const encodedArchive = byId('archiveData').textContent.trim();
const archiveRows = encodedArchive.startsWith('[') ? JSON.parse(encodedArchive) : [];
const archiveById = new Map(archiveRows.map(row=>[row.id,row]));
const teamRecords = new Map();
const historyLabels = {reception:'Manşet hatası',serve:'Servis hatası',attack:'Hücum hatası',blocked:'Blokta kalan'};
for (const row of archiveRows) {
  row.teams.forEach((team,i)=>{
    if (!teamRecords.has(team.code)) teamRecords.set(team.code,{name:team.name, matches:[]});
    teamRecords.get(team.code).matches.push({row, team, opponent:row.teams[1-i], side:i?'AWAY':'HOME'});
  });
}
const rankedTeams = [...teamRecords].sort((a,b)=>b[1].matches.length-a[1].matches.length || a[1].name.localeCompare(b[1].name));
const profileClubs=new Map(teamRecords);
const pilotText=byId('pilotData').textContent.trim();
if(!pilotText.startsWith('[')){
  element(byId('top'),'p','Yeni takım seçimleri için izleyici sunucusunu güncel sürümle yeniden başlatın.','limit');
  byId('top').prepend(byId('top').lastElementChild);
  byId('simHome').disabled=byId('simAway').disabled=true;
}
for(const row of pilotText.startsWith('[')?JSON.parse(pilotText):[]){
  row.teams.forEach((team,i)=>profileClubs.set(team.code,{name:team.name,
    matches:[{row,team,opponent:row.teams[1-i],side:i?'AWAY':'HOME'}]}));
}
let archiveJump = null;
function openArchive(entry,n) {
  byId('source').value='DATAVOLLEY';
  byId('archiveFilter').value=entry.team.code;
  filterArchive();
  byId('pilot').value=entry.row.id;
  if (byId('pilot').value !== entry.row.id) {
    byId('historyNote').textContent='Bu maç artık yerelde kullanılamıyor. Sayfayı yenileyin.';
    return;
  }
  byId('model').value='fixed';
  byId('interval').value=1;

  sourceChanged();
  archiveJump={n};
  try { byId('setup').requestSubmit(); } finally { archiveJump=null; }
  byId('top').scrollIntoView();
}

function priorFor(match,side) {
  const team=match?.teams[side==='HOME'?0:1];
  return (teamRecords.get(team?.code)?.matches||[]).filter(m=>m.row.date<match.date);
}

function priorRate(matches,metric) {
  const [errors,n]=matches.reduce(([a,b],m)=>{
    const [x,y]=m.team.stats[metric];
    return [a+x,b+y];
  },[0,0]);
  return n ? pct(errors,n)+' ('+errors+'/'+n+')' : 'Yetersiz veri';
}

function priorPanel() {
  const panel=byId('prior');
  panel.hidden=!state.archived;
  panel.replaceChildren();
  if(!state.archived) return;
  const side=state.side, date=state.archived.date;
  const matches=priorFor(state.archived,side);
  const until=state.focus||state.rows.length;
  const prefix=state.rows.slice(0,until).flatMap(x=>x.rally.touches)
    .filter(t=>t.team===side && ['#','=','/','+','-','!'].includes(t.evaluationCode));
  element(panel,'h2',teamName(side)+' · '+date+' öncesi '+matches.length+' maç');
  element(panel,'p','Maç günü hariç · Seçili ralliye kadar gözlenen oranlar. Az sayıda temas güçlü bir sonuç vermez.');
  const wrap=element(panel,'div','','table');
  const table=element(wrap,'table','');
  const header=table.createTHead().insertRow();
  for (const label of ['Hata oranı','Bu maç · #'+until,'Son '+Math.min(5,matches.length)+' maç','Tüm geçmiş'])
    element(header,'th',label);
  const body=table.createTBody();
  for (const [metric,skill] of [['reception','RECEPTION'],['serve','SERVE'],['attack','ATTACK'],['blocked','ATTACK']]) {
    const observations=prefix.filter(t=>t.skill===skill);
    const n=observations.length, errors=codeCount(observations,metric==='blocked'?'/':'=');
    const row=body.insertRow();
    for (const text of [historyLabels[metric],n?pct(errors,n)+' ('+errors+'/'+n+')':'—',
                        priorRate(matches.slice(-5),metric),priorRate(matches,metric)]) row.insertCell().textContent=text;
  }
  element(panel,'button','Bu tarihten önceki maçları incele').onclick=()=>{
    byId('historyTeam').value=state.archived.teams[side==='HOME'?0:1].code;
    byId('historyBefore').value=date;
    byId('historySkill').value='reception';
    byId('historyRotation').value='';
    renderHistory();
    byId('history').scrollIntoView();
  };
}

function regionMap(rows) {
  const mode=byId('regionMode').value, grid=byId('regionGrid'), refs=byId('regionRefs');
  grid.replaceChildren();
  refs.replaceChildren();
  const totals = {};
  const list = [4,3,2,7,8,9,5,6,1].map(z=>{
    const cells=rows.map(m=>m.team.zones?.cells[z]).filter(Boolean);
    const count=field=>cells.reduce((sum,c)=>sum+c[field].length,0);
    const n=count('receptions'), errors=count('errors');
    return {z,n,errors,value:mode==='errors' ? (n>=20 ? errors/n : null) : count(mode)};
  });
  for (const m of rows) for (const [key,n] of Object.entries(m.team.zones?.excluded||{}))
    totals[key]=(totals[key]||0)+n;
  const max=Math.max(...list.map(c=>c.value||0)) || 1;
  for (const {z,n,errors,value} of list) {
    const button=element(grid,'button','');
    button.dataset.zone=z;
    button.disabled=!rows.length;
    element(button,'b','B'+z);
    element(button,'strong',value==null ? 'Az veri' : mode==='errors'?pct(errors,n):value);
    element(button,'span',mode==='errors'?errors+'/'+n:mode==='serves'?'servis':'manşet');
    if (value!=null) button.style.background='rgba(66,84,215,'+(.035+.32*value/max)+')';
    button.onclick=()=>{
      refs.replaceChildren();
      for(const other of grid.children) other.setAttribute('aria-pressed',other===button);
      element(refs,'b','B'+z+' · '+byId('regionMode').selectedOptions[0].text);
      let total=0;
      for(const m of rows.slice().reverse()){
        const ns=m.team.zones?.cells[z][mode]||[];
        if(!ns.length)continue;
        total+=ns.length;
        const row=element(refs,'div','','links');
        element(row,'small',m.row.date+' · '+m.opponent.name);
        for(const n of ns) element(row,'button','#'+n).onclick=()=>openArchive(m,n);
      }
      if(!total)element(refs,'p','Bu seçimde kayıt yok.');
    };
  }
  const limits=[10,20,30].map(t=>t+'+ temas · '+list.filter(c=>c.n>=t).length+' bölge');
  byId('regionInfo').textContent='Oran için en az 20 manşet aranır. '+limits.join(' / ')+
    '. Bölgesiz '+(totals.noZone||0)+' · Servis hatası '+(totals.serveError||0)+
    ' · Manşetsiz ace '+(totals.untouchedAce||0)+' · Eşleşmeyen '+(totals.missing||0)+
    ' · Bilinmeyen kod '+(totals.unknown||0)+'.';
}
byId('regionMode').onchange=renderHistory;

function renderHistory() {
  const record=teamRecords.get(byId('historyTeam').value);
  if (!record) return;
  const metric=byId('historySkill').value;
  const cutoff=byId('historyBefore').value;
  byId('historyScope').textContent=cutoff ? cutoff+' öncesi · Aynı gün hariç' : 'Tam arşiv · Gelecek maçları içerebilir';
  const rows=record.matches.filter(m=>!cutoff || m.row.date<cutoff);
  regionMap(rows);
  const box=byId('historyMetrics'), table=byId('historyRows');
  box.replaceChildren();
  table.replaceChildren();
  byId('historyRotationLabel').hidden=metric!=='reception';
  const rotation=metric==='reception' ? byId('historyRotation').value : '';
  const reference=rotation ? 'Aynı takımın diğer rotasyonları' : 'Aynı maçlardaki rakipler';
  byId('referenceHeading').textContent=rotation?'Diğer rotasyonlar':'Rakip oranı';
  function numbers(m,field) {
    if (!rotation) return m[field].stats[metric];
    const groups=m.team.rotations;
    if (!groups[rotation]) return [0,0,[]];
    if (field==='team') return groups[rotation];
    return Object.entries(groups).filter(([id])=>id!==rotation)
      .reduce(([a,b],[,[c,d]])=>[a+c,b+d], [0,0]);
  }
  const valid = rows.filter(m=>numbers(m,'team')[1] && numbers(m,'opponent')[1]);
  const higher = m=>{
    const [a,b]=numbers(m,'team'), [c,d]=numbers(m,'opponent');
    return b && d && a*d>c*b;
  };
  for (const field of ['team','opponent']) {
    const a=valid.reduce((n,m)=>n+numbers(m,field)[0],0);
    const b=valid.reduce((n,m)=>n+numbers(m,field)[1],0);
    const card=element(box,'div','');
    element(card,'small',field==='team' ? record.name+(rotation?' · P'+rotation:'') : reference);
    element(card,'strong',pct(a,b));
    element(card,'span',a+' / '+b+' temas');
  }
  const repeats=element(box,'div','');
  element(repeats,'small',rotation?'P'+rotation+' oranı daha yüksek':'Takım oranı daha yüksek');
  element(repeats,'strong',valid.length ? valid.filter(higher).length+' / '+valid.length+' maç' : '—');
  element(repeats,'span','Eşitlikler artış sayılmaz');
  byId('historyNote').textContent=rows.length ?
    historyLabels[metric]+(rotation?' · P'+rotation+' ve aynı takımın diğer rotasyonları · Şüpheli rotasyonlar hariç':'')+' · '+rows.length+' maç · '+valid.length+' karşılaştırılabilir. '+
    'Oranlar geçerli temaslarla ağırlıklıdır. Farkın tekrarı inceleme işaretidir. Rakip gücü ve kadro değişimi hesaba katılmadı.' :
    'Bu tarihten önce kayıt yok. Tarihi temizleyerek tüm maçları açabilirsiniz.';
  for (const m of rows.slice().reverse()) {
    const tr=table.insertRow();
    tr.insertCell().textContent=m.row.date;
    tr.insertCell().textContent=m.opponent.name;
    const own=numbers(m,'team'), rival=numbers(m,'opponent');
    for (const [a,b] of [own,rival]) tr.insertCell().textContent=pct(a,b)+' · '+a+'/'+b;
    const diff=tr.insertCell();
    if (own[1] && rival[1]) {
      const delta=100*(own[0]/own[1]-rival[0]/rival[1]);
      diff.textContent=(delta>0?'+':'')+delta.toLocaleString('tr-TR',{maximumFractionDigits:2})+' puan';
      diff.className=higher(m)?'risk':delta<0?'chance':'';
    } else diff.textContent='—';
    const actions=tr.insertCell();
    element(actions,'button','Maçı aç').onclick=()=>openArchive(m,null);
    for (const n of new Set(own[2])) element(actions,'button','#'+n).onclick=()=>openArchive(m,n);
  }
}
const matchOptions=[];
const clubMatches=new Map();
function filterArchive() {
  const code=byId('archiveFilter').value;
  const allowed=clubMatches.get(code);
  const select=byId('pilot');
  const options=matchOptions.filter(o=>code==='all' || allowed?.has(o.value));
  select.replaceChildren(...options);
  select.value=options.find(o=>!o.dataset.error)?.value || options[0]?.value || '';
  sourceChanged();
}
for (const [id,record] of rankedTeams) {
  clubMatches.set(id,new Map(record.matches.map(m=>[m.row.id,m.side])));
  const label=record.name+' · '+record.matches.length+' maç';
  for (const select of ['historyTeam','archiveFilter']) byId(select).add(new Option(label,id));
}
for (const id of ['historyTeam','historySkill','historyBefore','historyRotation']) byId(id).onchange=renderHistory;
byId('archiveFilter').onchange=filterArchive;
byId('history').hidden=!archiveRows.length;
byId('historyNav').hidden=!archiveRows.length;
byId('archiveCount').textContent=archiveRows.length+' araştırma maçı';
renderHistory();

byId('simHome').onchange=byId('source').onchange = byId('pilot').onchange = sourceChanged;
request('/dvw-matches').then(({items}) => {
  for (const {id,teams,error} of items) {
    const record=archiveById.get(id);
    const label=record ? record.date+' · '+record.group+(record.warnings?' · Rotasyon kapalı':'') : id;
    const option = new Option(label + ' · ' + teams.join(' – ') + (error ? ' · Kullanılamıyor' : ''), id);
    option.dataset.error = error || '';
    matchOptions.push(option);
    if(!record) teams.forEach((name,i)=>{
      const code='pilot-'+id+'-'+i;
      clubMatches.set(code,new Map([[id,i?'AWAY':'HOME']]));
      byId('archiveFilter').add(new Option(name+' · Pilot '+id,code));
    });
  }
  byId('club').replaceChildren(new Option('Takım seçin',''));
  for(const opt of byId('archiveFilter').options) if(profileClubs.has(opt.value))
    byId('club').add(new Option(opt.text,opt.value));
  showClub('');
  byId('archiveFilter').add(new Option('Tüm maçlar · Gelişmiş','all'));
  filterArchive();
  const available = items.some(x => x.id === '2019-03-01' && !x.error);
  byId('example').disabled = !available;
  byId('exampleNote').textContent = available
    ? '2019 · HOME 02 · Hücum yükünü, pasları ve blokları karşılaştırın. Simülasyon yalnız kontrollü test içindir.'
    : '2019 örneği eksik. İzleyici klasöründe python3 prepare_matches.py çalıştırın.';

  sourceChanged();
  if (available && !state.run && !byId('config').open) byId('example').click();
  else if (!state.run) byId('status').textContent='Maç seç menüsünden kayıt veya simülasyon başlatın.';
}).catch(() => {
  byId('status').textContent='Maç listesi alınamadı. Maç seç menüsünü kontrol edin.';
  byId('exampleNote').textContent = 'Maç listesi alınamadı. İzleyici bağlantısını kontrol edin.';
  byId('pilot').add(new Option('Maç listesi alınamadı', ''));
  sourceChanged();
});
sourceChanged();

byId('teamFilter').onchange = byId('playerFilter').onchange = timeline;
byId('skill').onchange = court;
byId('only').onchange = renderRows;
let openingExample = false;
byId('example').onclick = event => {
  event.preventDefault();
  byId('source').value = 'DATAVOLLEY';
  byId('archiveFilter').value='all';
  filterArchive();
  byId('pilot').value = '2019-03-01';
  sourceChanged();
  byId('model').value = 'learned';
  byId('interval').value = 1;
  openingExample = true;
  try { byId('setup').requestSubmit(); } finally { openingExample = false; }
};
byId('setup').onsubmit = async (event) => {
  event.preventDefault();
  const run = ++state.run;
  const example = openingExample;
  const jumpTo=archiveJump;
  byId('config').close();
  byId('start').disabled = true;
  byId('status').textContent = 'Maç hazırlanıyor…';
  try {
    const real = byId('source').value === 'DATAVOLLEY';
    const chosenClub=byId('archiveFilter').value;
    const intervalMs = Number(byId('interval').value);
    const config = real ? {source:'DATAVOLLEY',pilotId:byId('pilot').value,model:byId('model').value,intervalMs}
      : {homeTeamId:byId('simHome').value,awayTeamId:byId('simAway').value,scenario:byId('scenario').value,seed:Number(byId('seed').value),intervalMs};
    const match = await request('/matches', {method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify(config)});
    if (run !== state.run) return;
    const archived=archiveById.get(match.pilotId);
    state.side=real && !example ? clubMatches.get(chosenClub)?.get(match.pilotId)||'HOME' : 'HOME';
    if(archived && teamRecords.has(chosenClub) && byId('historyTeam').value!==chosenClub){
      byId('historyTeam').value=chosenClub;
      byId('historyBefore').value='';
      renderHistory();
    }
    const source = archived ? 'Arşiv · '+archived.group+' · '+archived.date+
      (archived.warnings?' · Rotasyon kapalı':'') : real ? 'DataVolley · ' + match.pilotId : 'Sentetik veri';
    const m = match.model;
    const label = [...byId('model').options].find(o => o.value === m.id).text;
    state.model = m;
    if(real) showClub(profileClubs.has(chosenClub)?chosenClub:
      archived?.teams[0]?.code || 'pilot-'+match.pilotId+'-0');
    byId('activeModel').textContent = source + ' · ' + label + ' v' + m.version +
      ' · ' + m.window + ' ralli · En az ' + m.minAttempts + ' hücum' +
      (m.calibration ? ' · Kalibrasyon ' + m.calibration : ' · Verim ≤ −0,40');
    byId('court').hidden = real;

    byId('trend').hidden = false;
    byId('teamFilter').value = '';
    byId('playerFilter').replaceChildren();
    byId('timeline').replaceChildren();
    byId('quality').textContent = '';
    byId('skill').value = 'SERVE';
    if(!real) showClub('');
    state.activeClubs=real ? archived?.teams.map(t=>t.code) || [0,1].map(i=>'pilot-'+match.pilotId+'-'+i) : null;
    Object.assign(state, {real,archived,rows:[],alarms:0,focus:null,target:null,pinned:false});
    byId('overview').hidden=true;
    byId('moment').textContent='Ralli bekleniyor';
    byId('mapSide').value='';
    byId('only').checked=false;
    byId('plotSet').replaceChildren();
    byId('scoreBar').classList.toggle('visiting',state.side==='AWAY');
    byId('analysis').querySelector('details').open=false;
    for (const id of ['homeScore','awayScore','alarmCount']) byId(id).textContent = 0;
    byId('set').textContent = 'Set 1';
    byId('alerts').innerHTML = '<li>Henüz alarm yok.</li>';
    byId('evidence').textContent = 'Kanıtı görmek için alarm veya ralli seçin.';
    byId('detail').textContent = 'Temasları ve hesapları görmek için bir ralli seçin.';
    byId('homeName').textContent = match.teams.HOME.name;
    byId('awayName').textContent = match.teams.AWAY.name;
    dashboard(); renderRows(); court();
    let after = 0;
    sourceChanged();
    while (run === state.run) {
      const page = await request(`/matches/${encodeURIComponent(match.matchId)}?after=${after}`);
      if (run !== state.run) break;
      update(page.items);
      after = page.nextAfter;
      byId('status').textContent = (page.status === 'FINISHED' ? 'Maç tamamlandı · ' : 'Maç sürüyor · ') + source;
      if (page.status === 'FINISHED') {
        if (jumpTo?.n && state.rows[jumpTo.n-1]) inspectRow(state.rows[jumpTo.n-1]);
        if (example && !state.pinned && state.rows[65]?.rally.sequence === 66) {
          state.pinned=true;
          inspectRow(state.rows[65], false);
        }
        break;
      }
      await new Promise(resolve => setTimeout(resolve, 220));
    }
  } catch (error) {
    if (run === state.run) byId('status').textContent = error.message + (state.rows.length ? ' · Son alınan veriler gösteriliyor.' : '');
  } finally {
    if (run === state.run) sourceChanged();
  }
};
court();

function phaseGroups(rows,side) {
  const cells=Array.from({length:6},()=>[[],[]]);
  for(const {rally:r} of rows) {
    const pos=r.setterPositionBefore?.[side];
    if(r.rotationExclusion || !Number.isInteger(pos) || pos<1 || pos>6 ||
       !['HOME','AWAY'].includes(r.servingTeam) || !['HOME','AWAY'].includes(r.winnerTeam)) continue;
    cells[pos-1][Number(r.servingTeam===side)].push(r);
  }
  return cells;
}

function renderPhases() {
  const panel=byId('phases'), side=state.side;
  panel.replaceChildren();
  element(panel,'h2',teamName(side)+' · Rotasyon ve sayı kazanma');
  const groups=phaseGroups(state.rows,side);
  const n=groups.flat(2).length;
  element(panel,'p',n?'Maç geneli · '+n+'/'+state.rows.length+' ralli · Kazanılan / oynanan. Kaynak için bir oran seçin.':
    'Geçerli servis ve pasör konumu yok. İki faz da kapalı.');
  if(!n) return;
  const wrap=element(panel,'div','','table');
  const table=element(wrap,'table','');
  const head=table.createTHead().insertRow();
  for(const label of ['Pasör','Karşılarken','Servis atarken']) element(head,'th',label);
  const body=table.createTBody(), refs=element(panel,'div','','links');
  groups.forEach((phases,i)=>{
    const row=body.insertRow();
    element(row,'th','P'+(i+1));
    phases.forEach((rallies,j)=>{
      const cell=row.insertCell();
      if(!rallies.length) {cell.textContent='—';return}
      const won=rallies.filter(r=>r.winnerTeam===side).length;
      const button=element(cell,'button',pct(won,rallies.length)+' · '+won+'/'+rallies.length);
      button.onclick=()=>{
        refs.replaceChildren();
        element(refs,'b','P'+(i+1)+(j?' servis':' karşılama'));
        for(const r of rallies) jump(refs,r.sequence,'#'+r.sequence+(r.winnerTeam===side?' ✓':' ×'));
      };
    });
  });
}

function attackConcentration(rows,side) {
  const counts=new Map();
  let total=0;
  for(const {rally:r} of rows) for(const t of r.touches) {
    if(t.team!==side || t.skill!=='ATTACK') continue;
    if(!t.playerId || t.playerId==='?' || !['#','=','/','+','-','!'].includes(t.evaluationCode)) return null;
    counts.set(t.playerId,(counts.get(t.playerId)||0)+1);
    total++;
  }
  if(!total) return null;
  const hhi=[...counts.values()].reduce((s,n)=>s+(n/total)**2,0);
  return {hhi,total,players:[...counts.keys()].sort()};
}

function renderConcentration() {
  const panel=byId('concentration');
  panel.replaceChildren();
  const rows=state.rows.slice(0,state.focus||state.rows.length).slice(-20);
  element(panel,'h2','Hücumlar kimlerde yoğunlaştı? · '+teamName(state.side));
  if(rows.length<20 || rows[0].rally.setNumber!==rows.at(-1).rally.setNumber) {
    element(panel,'p','Karşılaştırma için aynı sette 20 ralli gerekli.');
    return;
  }
  const pair=element(panel,'div','','pair'), players=[];
  for(const part of [rows.slice(0,10),rows.slice(10)]) {
    const stat=attackConcentration(part,state.side);
    const card=element(pair,'div','');
    element(card,'h3','#'+part[0].rally.sequence+'–'+part.at(-1).rally.sequence);
    if(!stat) {element(card,'p','— Hücum yok veya eksik kayıt var.');continue}
    const meter=element(card,'progress','');
    meter.max=1;
    meter.value=stat.hhi;
    meter.setAttribute('aria-label','Hücum yoğunlaşması');
    element(card,'p','HHI '+stat.hhi.toFixed(2).replace('.',',')+' · '+stat.total+' hücum · Forma '+stat.players.join(', '));
    players.push(JSON.stringify(stat.players));
  }
  if(players.length===2 && players[0]!==players[1]) element(panel,'b','Hücum eden oyuncular farklı. Değerleri doğrudan karşılaştırmayın.');
  element(panel,'p','Oyuncu paylarının kareleri toplamı. Beş eşit pay 0,20, tek hücumcu 1,00. Az deneme ve taktik tercihler değeri değiştirebilir. Alarm üretmez.');
}

function drawStudy() {
  const study=JSON.parse(byId('study').textContent);
  const body=byId('studyRows');
  body.replaceChildren();
  for(const [key,label] of Object.entries({rotationFixed:'Sabit rotasyon',difference:'Fark CUSUM',
     likelihood:'Olabilirlik CUSUM',attackFixed:'Sabit hücum',attackLearned:'Öğrenilmiş hücum'})) {
    const m=study[byId('drop').value][key];
    const row=body.insertRow();
    element(row,'th',label);
    const cell=row.insertCell();
    const bar=element(cell,'progress','');
    bar.max=100;
    bar.value=m.tp;
    bar.setAttribute('aria-label',label);
    cell.append(' '+m.tp+'/100');
    row.insertCell().textContent=m.delay.median??'—';
    row.insertCell().textContent=study.control[key].extraPer100.toFixed(2).replace('.',',');
  }
}
byId('drop').onchange=drawStudy;
drawStudy();

// Retrospective profile selection stays independent of detector windows.
let careers=new Map();
function showClub(code, before) {
  if(byId('club').value!==code) {
    byId('through').value='';
    byId('club').value=code;
  }
  if(before!==undefined) byId('through').value=before;
  const club=profileClubs.get(code), cutoff=byId('through').value;
  const select=byId('athlete'), previous=select.value;
  careers=new Map();
  for(const match of club?.matches||[]) {
    if(cutoff && match.row.date>=cutoff) continue;
    for(const p of match.team.squad?.players||[]) {
      if(!careers.has(p.key)) careers.set(p.key,{games:[],attempts:0});
      const career=careers.get(p.key);
      career.games.push({match,p});
      career.attempts+=p.attempts;
    }
  }
  select.replaceChildren();
  for(const [id,c] of [...careers].sort((a,b)=>b[1].attempts-a[1].attempts)) {
    const {p,match}=c.games.at(-1);
    select.add(new Option('#'+p.shirt+' · '+(p.name||'İsimsiz')+' · '+c.games.length+' kadro'+
      (p.linked?'':' · '+match.row.date+' tek kayıt'),id));
  }
  if(careers.has(previous)) select.value=previous;
  select.disabled=!careers.size;
  if(!careers.size) select.add(new Option(club?'Kayıt yok':'Önce takım seçin',''));
  drawProfile();
}
const efficiency=p=>p.attempts?(p.kills-p.errors-p.blocks)/p.attempts:null;
const ratioText=(a,b)=>b?pct(a,b)+' · '+a+'/'+b:'—';
const printNet=v=>v==null?'—':v.toFixed(3).replace('.',',');
function drawProfile(){
  const selected=careers.get(byId('athlete').value);
  const hint=byId('profileHint'), stats=byId('profileStats'), chart=byId('profileChart'), rows=byId('profileRows');
  for(const box of [stats,chart,rows]) box.replaceChildren();
  byId('profileDetails').hidden=!selected;
  if(!selected) {
    hint.textContent=byId('club').value?'Bu tarih aralığında kadro verisi yok.':'Oyuncuları görmek için takım seçin.';
    return;
  }
  const {games}=selected;
  const totals={attempts:0,kills:0,errors:0,blocks:0,serves:0,serveErrors:0,receptions:0,receptionErrors:0};
  let volume=0;
  const daily=new Map();
  for(const {match,p} of games) {
    for(const k in totals) totals[k]+=p[k];
    volume+=match.team.squad.total;
    const date=match.row.date;
    if(p.attempts) {
      if(!daily.has(date)) daily.set(date,{attempts:0,kills:0,errors:0,blocks:0});
      for(const k in daily.get(date)) daily.get(date)[k]+=p[k];
    }
    const net=efficiency(p);
    const button=element(chart,'button','');
    button.onclick=()=>openArchive(match,null);
    button.title=date+' · '+match.opponent.name+' · '+p.attempts+' hücum';
    element(button,'span',date.slice(5)+' · '+match.opponent.name);
    const track=element(button,'span','','track');
    if(net!=null){
      const bar=element(track,'i','');
      bar.style.width=Math.abs(net)*50+'%';
      bar.style[net<0?'right':'left']='50%';
      bar.style.background=net<0?'var(--risk)':'#247f82';
    }
    element(button,'b',printNet(net));
    const tr=rows.insertRow(0);
    element(tr.insertCell(),'button',date+' · '+match.opponent.name).onclick=button.onclick;
    for(const value of [p.shirt,printNet(net),ratioText(p.attempts,match.team.squad.total),
      p.kills+' / '+p.errors+' / '+p.blocks,ratioText(p.receptionErrors,p.receptions),
      ratioText(p.serveErrors,p.serves)]) tr.insertCell().textContent=value;
    const refs=tr.insertCell();
    for(const n of new Set(p.refs)) element(refs,'button','#'+n).onclick=()=>openArchive(match,n);
    if(!p.refs.length) refs.textContent='—';
  }
  const dates=[...daily.keys()];
  const diff=dates.length>1?efficiency(daily.get(dates.at(-1)))-efficiency(daily.get(dates.at(-2))):null;
  hint.textContent=games.length+' kadro kaydı · '+games.filter(x=>x.p.attempts).length+' hücum yapılan maç · '+
    (diff==null?'Değişim için iki ayrı tarihte hücum gerekli.':
      dates.at(-2)+' → '+dates.at(-1)+' · Günlük verim farkı '+(diff>0?'+':'')+printNet(diff))+
    ' · Az sayıda deneme kalıcı eğilim göstermez.';
  for(const [label,value] of [['Hücum verimi',printNet(efficiency(totals))],['Hücum payı',ratioText(totals.attempts,volume)],
    ['Manşet hatası',ratioText(totals.receptionErrors,totals.receptions)],['Servis hatası',ratioText(totals.serveErrors,totals.serves)]]){
    const card=element(stats,'div','');
    element(card,'small',label);
    element(card,'strong',value);
  }
}
byId('club').onchange=()=>{byId('through').value='';showClub(byId('club').value)};
byId('through').onchange=()=>showClub(byId('club').value);
byId('athlete').onchange=drawProfile;
byId('historyRoster').onclick=()=>{
  showClub(byId('historyTeam').value,byId('historyBefore').value);
  byId('athletes').scrollIntoView();
  if(!byId('athlete').disabled) byId('athlete').focus({preventScroll:true});
};
byId('browsePlayers').onclick=()=>{
  showClub(byId('archiveFilter').value,'');
  byId('config').close();
  byId('athletes').scrollIntoView();
  byId('athlete').focus({preventScroll:true});
};
