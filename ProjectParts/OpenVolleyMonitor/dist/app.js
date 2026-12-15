const byId = (id) => document.getElementById(id);
const state = {run: 0, rows: [], counts: {}, alarms: 0};
const zones = {V5: 4, X1: 3, V6: 2};

async function request(url, options) {
  const response = await fetch(url, options);
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || response.status);
  return data;
}

function court() {
  let counts = state.counts;
  const real = state.real;
  byId('zoneSelector').hidden = !real;
  byId('zoneTitle').textContent = real ? 'Kodlanmış varış bölgeleri' : 'Hücum çıkış bölgeleri';
  if (real) {
    const touches = state.rows.flatMap(x => x.rally.touches).filter(t => t.skill === byId('skill').value);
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
    byId('zoneNote').textContent = 'Bölge ' + valid + '/' + touches.length +
      ' · Eksik ' + (touches.length-valid-directions) + ' · Yön konisi ' + directions +
      (directions ? ' (' + Object.entries(cones).map(([k,v]) => 'K'+k+' × '+v).join(', ') + ')' : '') +
      '. Kodlar fiziksel iniş ölçümü değildir.';
  }
  const max = Math.max(1, ...Object.values(counts));
  byId('court').replaceChildren(...(real ? [4,3,2,7,8,9,5,6,1] : [4,3,2,5,6,1]).map(zone => {
    const tile = document.createElement('div');
    tile.className = 'zone';
    const count = counts[zone] || 0;
    tile.style.setProperty('--fill', (0.75 * count / max).toFixed(2));
    tile.textContent = `Bölge ${zone} · ${count}`;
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
      element(cell,'b',r.efficiency == null ? '—' : number(r.efficiency));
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
    }
  }
  if (subject.triggerRange) element(box,'small','Temas aralığı · #'+subject.triggerRange.join('–'));
  const reception = subject.receptions;
  element(box,'h3','Manşet sonrası ilk hücum · ' + reception.chains.length + ' zincir');
  if (!reception.chains.length) element(box,'p','Bu aralıkta eşleşen ilk hücum yok.');
  for (const c of reception.chains) {
    element(box,'p','#'+c.sequence+' · Manşet '+(c.receiver ?? '?')+' ('+(c.reception ?? '?')+
      ') · Pas '+(c.setter ?? 'bilinmiyor')+' · Hücum '+(c.attacker ?? '?')+' ('+(c.outcome ?? '?')+')');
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
    const text = hits.map(({evidence:e}) => e.rotation ? 'P'+e.rotation : e.playerId).join(', ');
    jump(strip,item.rally.sequence,'#'+item.rally.sequence+' · '+text);
  }
  if (!count) element(strip,'small','Seçime uygun alarm yok.');
  const q = state.rows.at(-1)?.context?.quality;
  byId('quality').textContent = q ? 'Rotasyon '+q.rotations+'/'+q.rallies+' · Pasla eşleşen hücum '+
    q.paired+'/'+(q.skills.ATTACK || 0)+' · '+count+' seçili alarm' : 'Kontrollü simülasyon · '+count+' seçili alarm';
}

function overview(rally, analysis, context) {
  const box = byId('metrics');
  box.replaceChildren();
  byId('overview').hidden = false;
  const hit = analysis.alerts.find(a => a.evidence.playerId) || analysis.alerts[0] ||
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
  const status = !hit ? 'Veri yetersiz' : analysis.alerts.includes(hit) ? 'Yeni alarm' :
    hit.conditionMet ? 'İhlal sürüyor' : 'Alarm yok';
  byId('focusNote').textContent = [status,subject?.guidance.review[0],
    !context && 'Simülasyon · Pas, manşet ve blok ilişkileri için DataVolley kaydını açın.'].filter(Boolean).join(' · ');
}
byId('openEvidence').onclick = () => byId('evidence').scrollIntoView({block:'start'});

function inspectRow({rally, analysis, context}, scroll = true) {
  overview(rally, analysis, context);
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
  for (const {conditionMet, evidence: e} of analysis.assessments) {
    const who = teamName(e.team) + (e.rotation ? ' · P' + e.rotation : ' · Forma ' + e.playerId);
    line('h3', who + (conditionMet ? ' · Eşik aşıldı' : ' · Alarm yok'), conditionMet ? 'anomaly' : '');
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
    if (analysis.anomalous) tr.className = 'anomaly';
    const button = document.createElement('button');
    button.type = 'button';
    button.textContent = '#' + rally.sequence;
    button.onclick = () => inspectRow(state.rows[rally.sequence-1]);
    tr.insertCell().append(button);
    for (const val of [rally.setNumber, `${rally.scoreAfter.HOME}–${rally.scoreAfter.AWAY}`,
      rally.servingTeam ?? 'Bilinmiyor', rally.winnerTeam,
      attackStatus(analysis),
      analysis.alerts.length ? 'Yeni alarm' : analysis.anomalous ? 'İhlal sürüyor' : rally.rotationExclusion ? 'Rotasyon atlandı' : 'Alarm yok']) {
      tr.insertCell().textContent = val;
    }
    return tr;
  }));
}

function update(items) {
  if (!items.length) return;
  for (const item of items) {
    const {rally, analysis} = item;
    state.rows.push(item);
    for (const {attackCode} of rally.touches) {
      const zone = zones[attackCode];
      if (zone) state.counts[zone] = (state.counts[zone] || 0) + 1;
    }
    for (const alert of analysis.alerts) {
      if (!state.alarms) byId('alerts').replaceChildren();
      const {team, rotation, playerId, cusum, efficiency} = alert.evidence;
      const li = document.createElement('li');
      const link = document.createElement('button');
      link.type = 'button';
      link.onclick = () => inspectRow(item);
      li.append(link);
      link.textContent = rotation ? `#${rally.sequence} · ${team} P${rotation} · CUSUM ${cusum.toFixed(2)}`
        : `#${rally.sequence} · ${team} ${playerId} · Hücum verimi ${efficiency.toFixed(2)}`;
      byId('alerts').prepend(li);
      if (!state.alarms) inspectRow(item, false);
      state.alarms++;
    }
  }
  const {rally} = items.at(-1);
  byId('homeScore').textContent = rally.scoreAfter.HOME;
  byId('awayScore').textContent = rally.scoreAfter.AWAY;
  byId('set').textContent = 'Set ' + rally.setNumber;
  byId('rally').textContent = rally.sequence;
  byId('alarmCount').textContent = state.alarms;
  court();
  timeline();
  renderRows();
}

const syntheticNote = byId('zoneNote').textContent;
function sourceChanged() {
  const real = byId('source').value === 'DATAVOLLEY';
  byId('pilotLabel').hidden = byId('modelLabel').hidden = !real;
  const eligible = ['2019-03-01','2020-08-11'].includes(byId('pilot').value);
  for (const option of [...byId('model').options].slice(2)) option.disabled = !eligible;
  if (byId('model').selectedOptions[0].disabled) byId('model').value = 'demo';
  byId('scenarioLabel').hidden = byId('seedLabel').hidden = real;
  byId('seed').disabled = real;
  const issue = byId('pilot').selectedOptions[0]?.dataset.error;
  byId('notice').hidden = !real;
  byId('notice').textContent = issue || (eligible ? 'Sabit ve öğrenilmiş yöntemleri aynı 10 ralliyle karşılaştırabilirsiniz.' : 'Öğrenilmiş seçenekler yalnız 2019 ve 2020 test maçlarında açılır.');
  byId('start').disabled = real && (!byId('pilot').value || Boolean(issue));
}
byId('source').onchange = byId('pilot').onchange = sourceChanged;
request('/dvw-matches').then(({items}) => {
  for (const {id,teams,error} of items) {
    const option = new Option(id + ' · ' + teams.join(' – ') + (error ? ' · Kullanılamıyor' : ''), id);
    option.dataset.error = error || '';
    byId('pilot').add(option);
  }
  const available = items.some(x => x.id === '2019-03-01' && !x.error);
  byId('example').disabled = !available;
  byId('exampleNote').textContent = available
    ? '2019 · HOME 02 · Hücum yükünü, pasları ve blokları karşılaştırın. Simülasyon yalnız kontrollü test içindir.'
    : '2019 örneği eksik. İzleyici klasöründe python3 prepare_matches.py çalıştırın.';
  byId('pilot').value = items.find(x => !x.error)?.id || items[0]?.id || '';
  sourceChanged();
}).catch(() => {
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
  byId('overview').hidden = true;
  byId('start').disabled = true;
  byId('status').textContent = 'Maç hazırlanıyor…';
  try {
    const real = byId('source').value === 'DATAVOLLEY';
    const intervalMs = Number(byId('interval').value);
    const config = real ? {source:'DATAVOLLEY',pilotId:byId('pilot').value,model:byId('model').value,intervalMs}
      : {scenario:byId('scenario').value,seed:Number(byId('seed').value),intervalMs};
    const match = await request('/matches', {method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify(config)});
    if (run !== state.run) return;
    const source = real ? 'DataVolley · ' + match.pilotId : 'Sentetik veri';
    const m = match.model;
    const label = [...byId('model').options].find(o => o.value === m.id).text;
    state.model = m;
    byId('activeModel').textContent = source + ' · ' + label + ' v' + m.version +
      ' · ' + m.window + ' ralli · En az ' + m.minAttempts + ' hücum' +
      (m.calibration ? ' · Kalibrasyon ' + m.calibration : ' · Verim ≤ −0,40');
    byId('court').hidden = real;
    byId('zoneNote').textContent = real ? 'Bu görünümde DVW bölge verisi gösterilmiyor.' : syntheticNote;
    byId('trend').hidden = false;
    byId('teamFilter').value = '';
    byId('playerFilter').replaceChildren();
    byId('timeline').replaceChildren();
    byId('quality').textContent = '';
    byId('skill').value = 'SERVE';
    Object.assign(state, {real,rows:[],counts:{},alarms:0});
    for (const id of ['homeScore','awayScore','rally','alarmCount']) byId(id).textContent = 0;
    byId('set').textContent = 'Set 1';
    byId('alerts').innerHTML = '<li>Henüz alarm yok.</li>';
    byId('evidence').textContent = 'Kanıtı görmek için alarm veya ralli seçin.';
    byId('detail').textContent = 'Temasları ve hesapları görmek için bir ralli seçin.';
    byId('homeName').textContent = match.teams.HOME.name;
    byId('awayName').textContent = match.teams.AWAY.name;
    renderRows(); court();
    let after = 0;
    sourceChanged();
    while (run === state.run) {
      const page = await request(`/matches/${encodeURIComponent(match.matchId)}?after=${after}`);
      if (run !== state.run) break;
      update(page.items);
      after = page.nextAfter;
      byId('status').textContent = (page.status === 'FINISHED' ? 'Maç tamamlandı · ' : 'Maç sürüyor · ') + source;
      if (page.status === 'FINISHED') {
        if (example && state.rows[65]?.rally.sequence === 66) {
          inspectRow(state.rows[65], false);
          byId('overview').scrollIntoView({block:'center'});
        }
        break;
      }
      await new Promise(resolve => setTimeout(resolve, 220));
    }
  } catch (error) {
    if (run === state.run) byId('status').textContent = error.message;
  } finally {
    if (run === state.run) sourceChanged();
  }
};
court();
