"""Fit each held-out match only from earlier verified attack-only DVW records."""
from detectors import MatchAnalyzer
from dvw_attacks import read_dvw
from protocol import TEST_DATES, WINDOW, verify_pilot
from replay import FILES, verified_file
from rotation_model import fit
import train_attack
import train_rotation


def pilot_models(folder, date, likelihood=False):
    entries = list(FILES.values())
    verify_pilot(entries)
    if date not in TEST_DATES:
        raise ValueError('Öğrenilmiş modeller yalnız 2019 ve 2020 test maçlarında kullanılabilir.')
    dates = [item['date'] for item in entries if item['date'] < date]
    prior = [read_dvw(verified_file(folder, key)) for key in dates]
    training, calibration = prior[:-1], prior[-1]
    attack = train_attack.calibrate(training, calibration)[0]
    rotation = fit(training)
    rotation['threshold'] = train_rotation.calibrate(rotation, calibration, likelihood=likelihood)[0]
    return attack, rotation, dates[-1]


def engine_for(folder, date, mode):
    if mode == 'demo':
        return MatchAnalyzer()
    if mode == 'fixed':
        return MatchAnalyzer(window_rallies=WINDOW)
    if mode not in ('learned', 'likelihood'):
        raise ValueError('Geçersiz analiz yöntemi.')
    llr = mode == 'likelihood'
    attack, rotation, calibration = pilot_models(folder, date, llr)
    engine = MatchAnalyzer(attack, rotation_model=rotation, likelihood=llr)
    engine.calibration_date = calibration
    return engine
