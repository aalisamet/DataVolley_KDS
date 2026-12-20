const ready = setInterval(() => {
  if (byId('pilot').options.length < 5) return;
  clearInterval(ready);
  const check = setInterval(() => {
    if (!byId('status').textContent.includes('tamamlandı')) return;
    clearInterval(check);
    if (byId('overview').hidden || !byId('focusTitle').textContent.includes('#66 · HOME 02') ||
        !byId('metrics').textContent.includes('5/7') || !byId('metrics').textContent.includes('1/5'))
      throw Error('Example summary');
    if(byId('club').value!=='pilot-2019-03-01-0' || byId('profileRows').children.length!==1 ||
       !byId('profileHint').textContent.includes('iki ayrı') || efficiency({attempts:0})!==null)
      throw Error('Single match');
    if(archiveRows.length===189){
      showClub('US-98');
      if(careers.size!==16 || byId('profileRows').children.length!==22 ||
         byId('athletes').textContent.match(/NaN|undefined|null/)) throw Error('Athlete stats');
      byId('through').value='2019-12-14';showClub('US-98');
      if(byId('profileRows').children.length!==21) throw Error('Athlete date');
      byId('through').value='2019-09-01';showClub('US-98');
      if(careers.size || !byId('profileDetails').hidden || byId('profileRows').children.length)
        throw Error('Empty roster');
      showClub('pilot-2019-03-01-0');
      if(careers.size!==14 || byId('through').value) throw Error('Roster reset');
    }
    if (archiveRows.length === 189) {
      if (byId('pilot').options.length !== 194 || byId('historyRows').children.length !== 22 ||
          !byId('historyMetrics').textContent.includes('16 / 22')) throw Error('Archive summary');
      byId("archiveFilter").value="US-98"; filterArchive();
      if(byId("pilot").options.length!==22 || [...byId("pilot").options].some(o=>!o.text.includes("Nebraska"))) throw Error("Team filter");
      byId("archiveFilter").value="all"; filterArchive();
      const nebraska=teamRecords.get('US-98').matches;
      for (const [date,n] of [['2019-12-14',21],['2019-11-02',11],['2019-09-14',3]]) {
        const m=nebraska.find(x=>x.row.date===date);
        if (priorFor(m.row,m.side).length!==n) throw Error('History cutoff');
      }
      byId("historyBefore").value="2019-12-14";byId("historyRoster").click();
      if(byId("club").value!=="US-98" || byId("profileRows").children.length!==21) throw Error("History profile");
      byId("historyBefore").value="";
      const b5=byId('regionGrid').querySelector('[data-zone="5"]');
      if (!b5.textContent.includes('17/179') || !byId('regionGrid').querySelector('[data-zone="3"]').textContent.includes('Az veri')) throw Error('Region coverage');
      b5.click();
      if (byId('regionRefs').querySelectorAll('button').length!==17) throw Error('Zone links');
      byId('historyRotation').value='5';
      renderHistory();
      if (!byId('historyMetrics').textContent.includes('22 / 234')) throw Error('P5');
      byId('historyRotation').value='';
      renderHistory();
    }
    if (!byId("advice").textContent.includes("+51,43") || !byId("advice").textContent.includes("Yeni alarm")) throw Error("Evidence");
    const sampleHit=dataFor("HOME").hits.find(h=>h.item.rally.sequence===66);
    const at=n=>alarmAt([sampleHit],state.rows.slice(0,n));
    if(at(65) || !at(66).active || at(state.rows.length).active) throw Error("Alarm lifecycle");
    const home = document.querySelector('[data-side=HOME]');
    if([...document.querySelectorAll("#studyRows progress")].map(b=>b.value).join()!=="38,83,79,57,93") throw Error("Study");
    for(const option of byId("drop").options) {byId("drop").value=option.value;drawStudy()}
    const hhi=ids=>attackConcentration([{rally:{touches:ids.map(playerId=>({
      playerId,team:'HOME',skill:'ATTACK',evaluationCode:'#'}))}}],'HOME');
    if(hhi([1,1]).hhi!==1 || Math.abs(hhi([1,2,3,4,5]).hhi-.2)>1e-9 || hhi([]) ||
       hhi([1,null]) || document.querySelectorAll('#concentration progress').length!==2)
       throw Error('HHI');
    const savedFocus=state.focus;
    state.focus=state.rows.find(r=>r.rally.setNumber===2).rally.sequence;
    renderConcentration();
    if(document.querySelector('#concentration progress')) throw Error('HHI set boundary');
    state.focus=savedFocus;
    renderConcentration();
    for(const side of ['HOME','AWAY']){
      const groups=phaseGroups(state.rows,side);
      const recv=groups.flatMap(g=>g[0]), serve=groups.flatMap(g=>g[1]);
      if(recv.length!==dataFor(side).rotations.length || !serve.length ||
        recv.some(r=>r.servingTeam===side) || serve.some(r=>r.servingTeam!==side) ||
        new Set([...recv,...serve]).size!==recv.length+serve.length) throw Error('Phase totals');
    }
    const invalid=[{servingTeam:null},{rotationExclusion:true},{setterPositionBefore:{}},{winnerTeam:null}];
    if(phaseGroups(invalid.map(x=>({rally:{...state.rows[0].rally,...x}})),'HOME').flat(2).length) throw Error('Missing phase');
    if(document.querySelectorAll('#phases td').length!==12) throw Error('Phase matrix');
    document.querySelector('#phases button').click();
    if(!document.querySelector('#phases .links button')) throw Error('Phase evidence');
    const away = document.querySelector('[data-side=AWAY]');
    const first = document.querySelector('#alerts [data-team=HOME]');
    const second = document.querySelector('#alerts [data-team=AWAY]');
    if (first.className !== 'risk' || second.className !== 'chance' ||
        byId('court').children.length !== 9 || !byId('plot').querySelector('svg') ||
        byId('rotationChart').querySelectorAll('.rot').length !== 6 ||
        !byId('advice').textContent.includes('alternatif pas') ||
        !byId('evidence').querySelector('.bars button')) throw Error('Dashboard');
    away.click();
    if (first.className !== 'chance' || second.className !== 'risk' ||
        !byId('roster').textContent.includes(teamName('AWAY')) ||
        !byId('advice').querySelector('.chance').textContent.includes('#66')) throw Error('Perspective');
    home.click();
    const totalZones = () => [...byId('court').querySelectorAll('strong')].reduce((a,b)=>a+Number(b.textContent),0);
    byId('mapSide').value='HOME';
    court();
    const ownServes = totalZones();
    byId('mapSide').value='AWAY';
    court();
    if (!ownServes || !totalZones() || totalZones()+ownServes!==193) throw Error('Zones');
    byId('mapSide').value='';
    court();
    byId('plotSet').value='1';
    drawPlot();
    byId('cursor').value='6';
    byId('reveal').click();
    if (!byId('focusTitle').textContent.includes('#6 ')) throw Error('Chart selection');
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
    if (!byId('cones').querySelector('progress')) throw Error('Cone breakdown');
    byId('settings').click();
    if (!byId('config').open) throw Error('Setup');
    byId('source').value = 'SIMULATOR';
    byId('simHome').value='YESIL';byId('simAway').value='MAVI';
    sourceChanged();
    byId('scenario').value = 'ROTATION_SIDEOUT_SLUMP';
    byId('setup').requestSubmit();
    const simulated = setInterval(() => {
      if (!byId('status').textContent.includes('tamamlandı')) return;
      clearInterval(simulated);
      const hit = state.rows[5].analysis.alerts.find(a => a.evidence.rotation === 4);
      if(byId("homeName").textContent!=="Yeşil Takım" || byId("awayName").textContent!=="Mavi Takım") throw Error("Synthetic clubs");
      if (byId('metrics').textContent.includes('5/7') || !byId('focusNote').textContent.includes('Simülasyon'))
        throw Error('Stale overview');
      if (!hit || hit.evidence.cusum !== 3 || state.model.id !== 'demo' ||
          byId('playerFilter').value || byId('teamFilter').value || state.rows.length !== 181 || byId('court').hidden) throw Error('P4');
      document.title = 'PASS';
    }, 150);
  }, 150);
}, 100);
