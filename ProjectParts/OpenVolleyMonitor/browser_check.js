const ready = setInterval(() => {
  if (byId('pilot').options.length !== 5) return;
  clearInterval(ready);
  byId('example').click();
  const check = setInterval(() => {
    if (!byId('status').textContent.includes('tamamlandı')) return;
    clearInterval(check);
    if (byId('overview').hidden || !byId('focusTitle').textContent.includes('#66 · HOME 02') ||
        !byId('metrics').textContent.includes('5/7') || !byId('metrics').textContent.includes('1/5'))
      throw Error('Example summary');
    const links = [...byId('alerts').querySelectorAll('button')];
    const attack = links.find(b => b.textContent.includes('Hücum'));
    const rotation = links.find(b => b.textContent.includes('CUSUM'));
    if (links.length !== 12 || !attack || !rotation || state.rows.length !== 193 ||
        !byId('activeModel').textContent.includes('2018-04-21')) throw Error('Model');
    byId('teamFilter').value = 'HOME';
    timeline();
    byId('playerFilter').value = 'HOME 02';
    timeline();
    const sample = [...byId('timeline').querySelectorAll('button')].find(b => b.textContent.startsWith('#66 '));
    sample.click();
    for (const text of ['Önceki 1/3 · Güncel 4/6', '4 zincir', 'Servisçi 05', 'kayıp 0/5', 'Oyun devam etti 1 (#61)']) {
      if (!byId('evidence').textContent.includes(text)) throw Error(text);
    }
    if (!byId('evidence').textContent.includes('51,43') || !byId('evidence').textContent.includes('5/7')
        || byId('evidence').querySelectorAll('.rotations > div').length < 6) throw Error('V2');
    attack.click();
    if (!byId('evidence').textContent.includes('Sapma sınırı') ||
        JSON.parse(byId('detail').textContent).model.id !== 'learned') throw Error('Hücum');
    rotation.click();
    if (!byId('evidence').textContent.includes('kayıp rallileri')) throw Error('Rotasyon');
    byId('rows').querySelector('tr:last-child button').click();
    if (!byId('evidence').textContent.includes('Hücum için veri yetersiz')) throw Error('Pencere');
    if (!byId('zoneNote').textContent.includes('193/193')) throw Error('Servis');
    byId('skill').value = 'ATTACK';
    court();
    if (!byId('court').hidden || !byId('zoneNote').textContent.includes('konisi 242')) throw Error('Koni');
    byId('source').value = 'SIMULATOR';
    sourceChanged();
    byId('scenario').value = 'ROTATION_SIDEOUT_SLUMP';
    byId('setup').requestSubmit();
    const simulated = setInterval(() => {
      if (!byId('status').textContent.includes('tamamlandı')) return;
      clearInterval(simulated);
      const hit = state.rows[5].analysis.alerts.find(a => a.evidence.rotation === 4);
      if (byId('metrics').textContent.includes('5/7') || !byId('focusNote').textContent.includes('Simülasyon'))
        throw Error('Stale overview');
      if (!hit || hit.evidence.cusum !== 3 || state.model.id !== 'demo' ||
          byId('playerFilter').value || byId('teamFilter').value || state.rows.length !== 181 || byId('court').hidden) throw Error('P4');
      document.title = 'PASS';
    }, 150);
  }, 150);
}, 100);
