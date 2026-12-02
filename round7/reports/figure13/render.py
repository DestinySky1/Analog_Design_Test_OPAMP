"""Plot measured transfer/settling curves and typeset the five-page Chinese report."""
import argparse
import csv
from pathlib import Path
import subprocess
import base64

import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["svg.hashsalt"]="round7-figure13"
import matplotlib.pyplot as plt
import numpy as np
from playwright.sync_api import sync_playwright

HERE=Path(__file__).resolve().parent
ROUND=HERE.parents[1]
DATA=ROUND/'results/figure13'


def rows(name):
    with (DATA/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


def chart(path):
    steering=rows('steering')
    dynamic=[r for r in rows('dynamic') if r['corner']=='tt' and r['temp_C']=='27']
    def values(group,key):
        return np.array([float(r[key]) for r in group])
    fig,(a,b)=plt.subplots(1,2,figsize=(9.3,2.65),layout='constrained')
    x=values(steering,'vic_V')
    a.plot(x,values(steering,'p_pair_uA'),label='PMOS pair')
    a.plot(x,values(steering,'n_pair_uA'),label='NMOS pair')
    a.set(xlabel='Input common mode (V)',ylabel='Tail current in signal pair (µA)',xlim=(0,1.8))
    x=values(dynamic,'vic_V')
    b.plot(x,values(dynamic,'rise_settle_relative_ns'),label='Rising')
    b.plot(x,values(dynamic,'fall_settle_relative_ns'),linestyle='--',label='Falling')
    b.axhline(10,c='black',ls=':',label='10 ns limit')
    b.set(xlabel='Input common mode (V)',ylabel='0.5% settling time (ns)',xlim=(0,1.8))
    for ax in (a,b):
        ax.legend(fontsize=8)
        ax.grid(alpha=.23)
        ax.spines[['right','top']].set_visible(False)
    fig.savefig(path,format='svg',metadata={'Date':None})
    plt.close(fig)
    path.write_text("\n".join(line.rstrip() for line in path.read_text().splitlines())+"\n")


def tt_chart(path):
    def curve(file, keys):
        with (ROUND / 'results/figure13_tt' / (file + '.csv')).open() as f:
            rows = [r for r in csv.DictReader(f) if r['temp_C'] == '27']
        return [np.array([float(r[k]) for r in rows]) for k in keys]

    fig, axes = plt.subplots(1, 2, figsize=(9.3, 2.65), layout='constrained')
    x, p, n = curve('input', ('vic_V', 'gm_p_mS', 'gm_n_mS'))
    axes[0].plot(x, p, label='PMOS')
    axes[0].plot(x, n, label='NMOS')
    axes[0].plot(x, p+n, linestyle=':', label='Sum')
    axes[0].set_ylabel('Device transconductance (mS)')
    x, rise, fall = curve('dynamic', ('vic_V', 'rise_settle_relative_ns', 'fall_settle_relative_ns'))
    axes[1].plot(x, rise, label='Rising')
    axes[1].plot(x, fall, linestyle='--', label='Falling')
    axes[1].axhline(10, color='black', linestyle=':', label='10 ns limit')
    axes[1].set_ylabel('0.5% settling time (ns)')
    for ax in axes:
        ax.set(xlabel='Input common mode (V)', xlim=(0, 1.8))
        ax.legend(fontsize=8)
        ax.grid(alpha=.23)
        ax.spines[['right','top']].set_visible(False)
    fig.savefig(path, format='svg', metadata={'Date': None})
    plt.close(fig)
    path.write_text("\n".join(line.rstrip() for line in path.read_text().splitlines())+"\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tt', action='store_true', help='Render the rail-sized TT design')
    args = parser.parse_args()
    design = 'figure13_tt' if args.tt else 'figure13'
    folder = ROUND / 'reports' / design
    figures = ROUND / 'figures' / design
    figures.mkdir(exist_ok=True)
    plot_path = figures / ('gm-settling.svg' if args.tt else 'steering-settling.svg')
    (tt_chart if args.tt else chart)(plot_path)
    css="""@page{size:A4;margin:14mm 16mm}body{font:10.5pt/1.48 'Noto Sans CJK SC',sans-serif;color:#172f42}
    h1{font-size:20pt;color:#12374b;break-before:page}h1:first-child{break-before:auto}h2{font-size:13pt}
    th,td{padding:3px 6px;border-bottom:1px solid #bdcbd0;text-align:left}th{background:#e3f0f1}
    table{border-collapse:collapse;width:100%;font-size:9pt}math{font-size:101%}img{max-width:100%}
    p{margin:8px 0}a{color:#125d75}figure{margin:8px 0}figcaption{font-size:8.5pt}"""
    article=subprocess.check_output(['pandoc','--mathml','--from','gfm+tex_math_dollars','--to','html5',str(folder/'design.md')],text=True)
    plot=plot_path.read_bytes()
    article=article.replace('../../figures/'+design+'/'+plot_path.name,
                            'data:image/svg+xml;base64,'+base64.b64encode(plot).decode())
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        tab=browser.new_page()
        tab.set_content('<meta charset="utf-8"><style>'+css+'</style>'+article)
        tab.evaluate('document.fonts.ready')
        assert tab.locator('img').evaluate_all('(images) => images.length === 1 && images.every(i => i.complete && i.naturalWidth > 0)')
        tab.pdf(path=str(folder/'ota.pdf'),prefer_css_page_size=True,print_background=True)
        browser.close()


if __name__=='__main__':
    main()
