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
  const max = Math.max(1, ...Object.values(state.counts));
  byId('court').replaceChildren(...[4, 3, 2, 5, 6, 1].map(zone => {
    const tile = document.createElement('div');
    tile.className = 'zone';
    const count = state.counts[zone] || 0;
    tile.style.setProperty('--fill', (0.75 * count / max).toFixed(2));
    tile.textContent = `Bölge ${zone} · ${count}`;
    return tile;
  }));
}

function renderRows() {
  const selected = byId('only').checked ? state.rows.filter(row => row.analysis.anomalous) : state.rows;
  byId('rows').replaceChildren(...selected.slice().reverse().map(({rally, analysis}) => {
    const tr = document.createElement('tr');
    if (analysis.anomalous) tr.className = 'anomaly';
    const button = document.createElement('button');
    button.type = 'button';
    button.textContent = '#' + rally.sequence;
    button.onclick = () => {byId('detail').textContent = JSON.stringify({rally, analysis}, null, 2);};
    tr.insertCell().append(button);
    for (const val of [rally.setNumber, `${rally.scoreAfter.HOME}–${rally.scoreAfter.AWAY}`,
      rally.servingTeam, rally.winnerTeam,
      analysis.alerts.length ? 'Yeni alarm' : analysis.anomalous ? 'Eşik üstü' : 'Alarm yok']) {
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
      li.textContent = rotation ? `#${rally.sequence} · ${team} P${rotation} · CUSUM ${cusum.toFixed(2)}`
        : `#${rally.sequence} · ${playerId} · Hücum verimi ${efficiency.toFixed(2)}`;
      byId('alerts').prepend(li);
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
  renderRows();
}

byId('only').onchange = renderRows;
byId('setup').onsubmit = async (event) => {
  event.preventDefault();
  const run = ++state.run;
  byId('start').disabled = true;
  byId('status').textContent = 'Maç hazırlanıyor…';
  try {
    const match = await request('/matches', {method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({scenario:byId('scenario').value,seed:Number(byId('seed').value),
        intervalMs:Number(byId('interval').value)})});
    Object.assign(state, {rows:[],counts:{},alarms:0});
    for (const id of ['homeScore','awayScore','rally','alarmCount']) byId(id).textContent = 0;
    byId('set').textContent = 'Set 1';
    byId('alerts').innerHTML = '<li>Henüz alarm yok.</li>';
    byId('detail').textContent = 'Temasları ve hesapları görmek için bir ralli seçin.';
    byId('homeName').textContent = match.teams.HOME.name;
    byId('awayName').textContent = match.teams.AWAY.name;
    renderRows(); court();
    let after = 0;
    byId('start').disabled = false;
    while (run === state.run) {
      const page = await request(`/matches/${encodeURIComponent(match.matchId)}?after=${after}`);
      if (run !== state.run) break;
      update(page.items);
      after = page.nextAfter;
      byId('status').textContent = page.status === 'FINISHED' ? 'Maç tamamlandı · Sentetik veri' : 'Maç sürüyor · Sentetik veri';
      if (page.status === 'FINISHED') break;
      await new Promise(resolve => setTimeout(resolve, 220));
    }
  } catch (error) {
    if (run === state.run) byId('status').textContent = error.message;
  } finally {
    if (run === state.run) byId('start').disabled = false;
  }
};
court();
