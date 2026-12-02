"""Enforce electrical limits on the matched TT grid and compare replayed evidence."""
import json
from itertools import product
from pathlib import Path
import sys

from figure13_tt import TEMPERATURES, VOLTAGES
from figure13_verify import records
from verify_steering import compare_row


def verify(reference, replay):
    for path in sorted(reference.glob('*.csv')):
        for i, (expected, actual) in enumerate(zip(records(path), records(replay / path.name), strict=True), 2):
            compare_row(expected, actual, f'{path.name}:{i}')
    swing = json.loads((replay / 'swing.json').read_text())
    compare_row(json.loads((reference / 'swing.json').read_text()), swing, 'swing')
    assert swing['low_V'] <= -.5 and swing['high_V'] >= .5, swing

    dc = records(replay / 'pvt_dc.csv')
    assert len(dc) == 4 and {int(r['temp_C']) for r in dc} == set(TEMPERATURES)
    for r in dc:
        assert r['corner'] == 'tt' and float(r['vdd_V']) == 1.8
        assert r['rail_to_rail'] == 'True' and r['valid_intervals_V'] == '0.000..1.800', r
    dynamic = records(replay / 'dynamic.csv')
    tested = [(int(r['temp_C']), float(r['vic_V'])) for r in dynamic]
    assert sorted(tested) == list(product(TEMPERATURES, VOLTAGES))
    for r in dynamic:
        assert r['corner'] == 'tt' and float(r['supply_V']) == 1.8
        for mode in ('dm', 'cm'):
            assert float(r[mode + '_min_PM_deg']) >= 60, (mode, r)
        for edge in ('rise', 'fall'):
            assert float(r[edge + '_settle_relative_ns']) <= 10, r
            for error in ('static_pct', 'dynamic10_pct', 'ideal10_pct'):
                assert abs(float(r[edge + '_' + error])) <= .5, r
        assert float(r['noise_uVrms']) <= 600, r
    rejection = [r for r in records(replay / 'rejection.csv') if float(r['f_Hz']) == 1000]
    assert sorted((int(r['temp_C']), float(r['vic_V'])) for r in rejection) == list(product(TEMPERATURES, (0, .9, 1.8)))
    for r in rejection:
        assert all(float(r[mode + '_vop_dB']) >= 60 for mode in ('cm', 'plus', 'minus')), r
    print(f'Passed matched TT DC at {len(dc)} temperatures, {len(tested)} dynamic points, '
          f'{len(rejection)} rejection cases and nominal swing.')


if __name__ == '__main__':
    verify(*map(Path, sys.argv[1:]))
