"""Describe existing detector results using only the observed DVW prefix."""
from context_stats import block_evidence, serve_distribution
from context_stats import reception_chains, distribution, coverage, player_rotations, windows, workload


def rotation_run(history, event, evidence):
    sequences = [event['sequence']]
    if evidence['previousCusum']:
        for item in reversed(history):
            row = item['rally']
            if row['setNumber'] != event['setNumber']:
                break
            for assessment in item['analysis']['assessments']:
                e = assessment['evidence']
                if e.get('rotation') == evidence['rotation'] and e['team'] == evidence['team']:
                    sequences.append(row['sequence'])
                    if not e['previousCusum']:
                        return sequences[::-1]
    return sequences[::-1]


def describe(history, event, result):
    if history and history[-1]['rally']['matchId'] != event['matchId']:
        raise ValueError('Different match in coaching history')
    if event['sequence'] != len(history) + 1:
        raise ValueError('Non-contiguous coaching history')
    rows = [h['rally'] for h in history] + [event]
    now, _, past = windows(rows)
    entries = []
    for assessment in result['assessments']:
        e = assessment['evidence']
        team = e['team']
        player = e.get('playerId')
        kind = assessment['type']
        entry = dict(team=team, type=kind, playerId=player, rotation=e.get('rotation'),
                     active=assessment['conditionMet'])
        if assessment in result['alerts']:
            entry['alarmId'] = '/'.join(map(str, [event['matchId'], event['setNumber'], team,
                                                   kind, player or e['rotation'], event['sequence']]))
        if player:
            entry.update(distribution=distribution(rows, team, player), share=workload(rows, team, player),
                         rotations=player_rotations(now, team, player),
                         priorRotations=player_rotations(past, team, player))
            entry['rallies'] = sorted({n for n in entry['share']['current']['rallies'] if n >= e['firstSequence']})
            entry['triggerRange'] = [e['firstSequence'], event['sequence']]
        else:
            entry['rallies'] = rotation_run(history, event, e)
        scope = rows[e["firstSequence"]-1:] if player else [rows[n-1] for n in entry["rallies"]]
        entry["receptions"] = reception_chains(scope, team, player)
        entry["serves"] = serve_distribution(scope, team)
        entry["blocks"] = block_evidence(scope, team, player)
        entry["guidance"] = guidance(entry, e)
        entries.append(entry)
    previous = [s for item in history[-9:] if item['rally']['setNumber'] == event['setNumber']
                for s in item['context']['subjects'] if 'alarmId' in s]
    for entry in entries:
        entry['related'] = [dict(alarmId=other['alarmId'], type=other['type'], playerId=other['playerId'],
                                 rotation=other['rotation'], rallies=overlap)
                            for other in previous + entries if entry['active'] and 'alarmId' in other
                            and entry['team'] == other['team'] and entry['type'] != other['type']
                            and (overlap := sorted(set(entry['rallies']).intersection(other['rallies'])))]
    return dict(quality=coverage(rows), subjects=entries)


def guidance(entry, e):
    """No recommendation for an untriggered assessment. No causal diagnosis."""
    advice = dict(version='v2.07', findings=[], limits=[], review=[])
    if not entry['active']:
        return advice
    findings, limits, review = advice['findings'], advice['limits'], advice['review']
    if entry['rotation']:
        findings.append(f"P{entry['rotation']} için birikimde {len(entry['rallies'])} karşılama fırsatı var.")
        review.append('İşaretli rotasyonda servis karşılamasını ve ilk hücuma geçişi inceleyin.')
        return advice
    load = entry['share']
    delta = load['previous']['changePoints']
    if delta is None:
        limits.append('İki tam pencere, oyuncu kimliği veya takım hücumu eksik. Yük değişimi hesaplanamadı.')
    elif delta > 0:
        findings.append(f'Hücum payı önceki pencereye göre {delta:.2f} yüzde puan yükseldi.'.replace('.', ',', 1))
        review.append('Hücumların bu oyuncuda yoğunlaştığı rallilerde alternatif pas seçeneklerini inceleyin.')
    else:
        findings.append('Önceki pencereye göre hücum payı artmadı.')
    if entry['blocks']['conflicting'] or entry['blocks']['unpaired']:
        limits.append('Blok eşleşmesi eksik veya çelişkili. Doğrudan kayıp yorumu sınırlı.')
    elif e['blocked'] == 0:
        findings.append('Alarm penceresinde blokla doğrudan kayıp kaydedilmedi.')
    for rotation, values in entry['rotations'].items():
        if rotation != 'unknown' and values['errors'] >= 2:
            findings.append(f"Son 10 ralli içinde P{rotation} konumunda {values['attempts']} hücumda {values['errors']} hata.")
            review.append(f'P{rotation} rallilerindeki pas ve hücum koşullarını karşılaştırın.')
    if not review:
        review.append('İşaretli hücumların öncesindeki kayıtlı temasları karşılaştırın.')
    limits.append(f"{e['attempts']} denemelik gözlem. Tek başına performans düşüşünün nedenini göstermez.")
    return advice
