"""Inverse-size the input pairs at the rails and qualify the matched TT design."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import json
from pathlib import Path

from figure13 import (ROUND, VDD, VCM, check_core, device_rows, input_qualification,
                      measure, output_sweep, rejection, settling, simulate, three_port, write_csv)
from bench import OPTIONS, PINS, setup
from measure import run_spice, table
from figure13_iterations import replace_values
from figure13_sizing import Sizing

BASE = ROUND / 'netlists/figure13/ota.cir'
DUT = ROUND / 'netlists/figure13_tt/ota.cir'
TEMPERATURES = (-25, -20, 27, 85)
VOLTAGES = tuple(i / 40 for i in range(73))


def size(work):
    base = BASE.read_text()
    parts = check_core(base)
    lut = Sizing(work / 'lookup')
    values = {}
    # Peak tail current is approximately 4 * 66 uA, shared equally by the active pair.
    for kind, gm_mS, pair, switch in [('p', 1.50, (1, 2), 8), ('n', 1.10, (3, 4), 5)]:
        width, _ = lut.device(kind + ' input at active rail', kind, .24, 132, .62, .90,
                              eta=1000 * gm_mS / 132)
        for side in 'AB':
            for index in (*pair, switch):
                values[f'M{side}{index}'] = f'W={width * (2 if index == switch else 1):g}u'
    # Preserve nominal current density at the original mirror and cascode node voltages.
    for side in 'AB':
        for index in (11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 27, 28):
            name = f'M{side}{index}'
            width = float(parts[name][5][2:-1])
            factor = (100 + 36) / (15.6 + 36) if index in (11, 12, 17, 18) else 100 / 15.6
            values[name] = f'W={width * factor:.7g}u'
        for kind in 'pn':
            values['CM' + kind + side] = '0.252p'
    # Offset of the global detector is common to both channels; correct its single shared mirror.
    mirror_width = float(parts['M62'][5][2:-1])
    values.update(R0='2k', R1='2k', M63=f'W={.90 * mirror_width:.7g}u')
    result = replace_values(base, values)
    check_core(result)
    return result, lut.rows


def loading(dut, work):
    """Measure intrinsic odd-mode resistance and gain before and after sizing."""
    base = BASE.read_text()
    final_parts = check_core(dut)
    widths = {f'M{side}{i}': final_parts[f'M{side}{i}'][5]
              for side in 'AB' for i in (11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 27, 28)}
    floated = replace_values(base, widths)
    stages = [('baseline', base, 150000), ('float_100uA', floated, 150000),
              ('sense_2k', replace_values(floated, {'R0': '2k', 'R1': '2k'}), 2000),
              ('sized_inputs', replace_values(dut, {'M63': check_core(base)['M63'][5]}), 2000),
              ('final', dut, 2000)]
    for stage, source, sense in stages:
        for vic in (0, VCM, VDD):
            folder = work / 'loading' / stage / str(vic)
            setup(folder, source, 'tt', None)
            body = (f'{OPTIONS}\n.temp 27\nVdd vdd 0 {VDD}\nX1 {PINS} OTA\n'
                    f'Vc cm 0 {vic}\nEp ip cm id 0 .5\nEm im cm id 0 -.5\n'
                    'Clp op 0 450f\nCln om 0 450f\n')
            readings = []
            for name, vi, io in [('gain', 1, 0), ('impedance', 0, 1)]:
                test = body + f'Vid id 0 dc 0 ac {vi}\nItest om op dc 0 ac {io}'
                run_spice(folder, name, test, f'ac lin 1 1 1\nwrdata {name}.txt real(v(op,om))')
                readings.append(table(folder, name)[1, 0])
            gain, differential_r = readings
            half_r = differential_r / 2
            yield dict(stage=stage, vic_V=vic, gain_V_V=gain, sense_ohm=sense,
                       loaded_half_ohm=half_r, intrinsic_half_ohm=1 / (1 / half_r - 1 / sense))


def controls(dut, work, results, jobs):
    write_csv(results / 'loading.csv', loading(dut, work))
    unit_mirror = replace_values(dut, {'M63': check_core(dut)['M62'][5]})

    def untrimmed(temp):
        _, summary = input_qualification(unit_mirror, work / f'unit_mirror_{temp}', 'tt', temp)
        return summary

    caps = ('CMpA', 'CMnA', 'CMpB', 'CMnB')

    def cap_check(case):
        cap, vic = case
        candidate = replace_values(dut, {name: f'{cap:g}p' for name in caps})
        path = work / 'miller' / f'{cap:g}_{vic:g}'
        return dict(cap_pF=cap, **measure(candidate, path, ('tt', VDD, 27, vic)))

    def mismatch(seed):
        folder = work / 'mismatch' / str(seed)
        m = simulate(dut, folder, vdd=VDD, vic=VCM, seed=seed)
        return dict(m, **settling(folder))

    with ThreadPoolExecutor(jobs) as pool:
        write_csv(results / 'unit_cm_mirror.csv', pool.map(untrimmed, TEMPERATURES))
        write_csv(results / 'miller.csv', pool.map(cap_check, product((.24, .252, .264), (0, VCM, 1.05, VDD))))
        write_csv(results / 'mismatch.csv', pool.map(mismatch, range(1, 21)))


def qualify(work, results, jobs):
    dut, lookup = size(work)
    assert dut == DUT.read_text(), 'Regenerated sizes differ from the archived DUT'
    results.mkdir(parents=True, exist_ok=True)
    write_csv(results / 'lookup.csv', lookup)

    def dc(temp):
        rows, summary = input_qualification(dut, work / f'dc_{temp}', 'tt', temp)
        return [dict(temp_C=temp, **row) for row in rows], summary

    def dynamic(case):
        temp, vic = case
        path = work / f't{temp}' / f'v{vic:g}'
        return measure(dut, path, ('tt', VDD, temp, vic), full=(temp, vic) == (27, VCM))

    with ThreadPoolExecutor(jobs) as pool:
        sweeps = list(pool.map(dc, TEMPERATURES))
        write_csv(results / 'input.csv', [r for rows, _ in sweeps for r in rows])
        write_csv(results / 'pvt_dc.csv', [summary for _, summary in sweeps])
        readings = list(pool.map(dynamic, product(TEMPERATURES, VOLTAGES)))
    write_csv(results / 'dynamic.csv', readings)

    device_data, reductions, ratios = [], [], []
    for vic in (0, .75, VCM, 1.05, VDD):
        folder = work / 't27' / f'v{vic:g}'
        op = json.loads((folder / 'op.json').read_text())
        for row in device_rows(dut, op):
            device_data.append(dict(vic_V=vic, **row, W_over_L=row['W_um'] / row['L_um']))
        reductions.append(dict(vic_V=vic, **three_port(dut, folder / 'ports', op, vic=vic,
                                                      direct_path=folder / 'curves.npz')))
    write_csv(results / 'transistors.csv', device_data)
    write_csv(results / 'three_port.csv', reductions)
    for temp, vic in product(TEMPERATURES, (0, VCM, VDD)):
        case = dict(case=f'rejection_{temp}_{vic:g}', corner='tt', temp_C=temp,
                    supply_V=VDD, seed=None, trim_mV=0)
        ratios.extend(dict(temp_C=temp, vic_V=vic, **row) for row in rejection(dut, work, case, vic=vic))
    write_csv(results / 'rejection.csv', ratios)
    _, swing = output_sweep(dut, work / 'swing', vcm=VCM, vdd=VDD, span=1.9)
    (results / 'swing.json').write_text(json.dumps(swing, indent=2) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work', type=Path)
    parser.add_argument('--results', type=Path, required=True)
    parser.add_argument('--jobs', type=int, default=4)
    args = parser.parse_args()
    qualify(args.work, args.results, args.jobs)
    controls(DUT.read_text(), args.work, args.results, args.jobs)
