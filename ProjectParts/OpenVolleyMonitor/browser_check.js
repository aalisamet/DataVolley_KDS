const ready = setInterval(() => {
  if (byId('pilot').options.length !== 5) return;
  clearInterval(ready);
  byId('source').value = 'DATAVOLLEY';
  byId('pilot').value = '2019-03-01';
  sourceChanged();
  byId('model').value = 'learned';
  byId('interval').value = 1;
  byId('setup').requestSubmit();
  const check = setInterval(() => {
    if (!byId('status').textContent.includes('tamamlandı')) return;
    clearInterval(check);
    const links = [...byId('alerts').querySelectorAll('button')];
    const attack = links.find(b => b.textContent.includes('Hücum'));
    const rotation = links.find(b => b.textContent.includes('CUSUM'));
    if (links.length !== 12 || !attack || !rotation || state.rows.length !== 193 ||
        !byId('activeModel').textContent.includes('2018-04-21')) throw Error('Model');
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
      if (!hit || hit.evidence.cusum !== 3 || state.model.id !== 'demo' ||
          state.rows.length !== 181 || byId('court').hidden) throw Error('P4');
      document.title = 'PASS';
    }, 150);
  }, 150);
}, 100);
