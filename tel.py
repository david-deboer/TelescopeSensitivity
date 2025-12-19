from astropy.units.physical import name
import sens
import matplotlib.pyplot as plt
import color_brewer as cb


to_plot = 'Tx'
options = {'sefd': 'SEFD (Jy)',
           'Ae_Tsys': 'Antenna Efficiency / System Temperature (m²/K)',
           'Smin': 'Minimum Detectable Flux Density (Jy)',
           'Tx': 'Minimum Detectable Tx @ 100 ly (TW)',
           'Tsys': 'System Temperature (K)',
           'Ae': 'Effective Area (m²)'}
scale = 1E12 if to_plot == 'Tx' else 1
signal_type = 'bandlimited'
#signal_type = 'wideband'


tel = {
    'ATA': {'N_antennas': 42, 'filename': 'ata.json', 'ops': 3.0, 'color': 0,
            'perf': {'delta_nu': 1.0, 't_int': 300.0, 'SNR': 5, 'signal_type': signal_type},
            'd': 100.0},
    'VLA': {'N_antennas': 27, 'filename': 'vla.json', 'ops': 5.0, 'color': 1,
            'perf': {'delta_nu': 1.0, 't_int': 300.0, 'SNR': 5, 'signal_type': signal_type},
            'd': 100.0},
    'Parkes': {'N_antennas': 1, 'filename': 'parkes.json', 'ops': 2.0, 'color': 2,
               'perf': {'delta_nu': 1.0, 't_int': 300.0, 'SNR': 5, 'signal_type': signal_type},
               'd': 100.0},
    'SKA': {'N_antennas': 1, 'filename': 'ska.json', 'ops': 5.0, 'color': 3,
            'perf': {'delta_nu': 1.0, 't_int': 300.0, 'SNR': 5, 'signal_type': signal_type},
            'd': 100.0},
    'SKA@1kHz': {'N_antennas': 1, 'filename': 'ska.json', 'ops': 5.0, 'color': 3, 'ls': '--',
            'perf': {'delta_nu': 1000.0, 't_int': 300.0, 'SNR': 5, 'signal_type': signal_type},
            'd': 100.0},
    'SRT': {'N_antennas': 1, 'filename': 'srt.json', 'ops': 5.0, 'color': 4,
            'perf': {'delta_nu': 1.0, 't_int': 300.0, 'SNR': 5, 'signal_type': signal_type},
            'd': 100.0},
    'GBT': {'N_antennas': 1, 'filename': 'gbt.json', 'ops': 2.0, 'color': 5,
            'perf': {'delta_nu': 1.0, 't_int': 300.0, 'SNR': 5, 'signal_type': signal_type},
            'd': 100.0},
    'MeerKAT': {'N_antennas': 64, 'filename': 'meerkat.json', 'ops': 2.0, 'color': 6,
                'perf': {'delta_nu': 1.0, 't_int': 300.0, 'SNR': 5, 'signal_type': signal_type},
                'd': 100.0},
    'ASKAP': {'N_antennas': 36, 'filename': 'askap.json', 'ops': 2.0, 'color': 7,
              'perf': {'delta_nu': 1.0, 't_int': 300.0, 'SNR': 5, 'signal_type': signal_type},
              'd': 100.0},
    'GMRT': {'N_antennas': 26, 'filename': 'gmrt.json', 'ops': 2.0, 'color': 8,
             'perf': {'delta_nu': 1.0, 't_int': 300.0, 'SNR': 5, 'signal_type': signal_type},
             'd': 100.0},
    'MWA': {'N_antennas': 128, 'filename': 'mwa.json', 'ops': 5.0, 'color': 9,
            'perf': {'delta_nu': 1.0, 't_int': 300.0, 'SNR': 5, 'signal_type': signal_type},
            'd': 100.0},
    'NenuFAR': {'N_antennas': 1, 'filename': 'nenufar.json', 'ops': 5.0, 'color': 10,
            'perf': {'delta_nu': 1.0, 't_int': 300.0, 'SNR': 5, 'signal_type': signal_type},
            'd': 100.0},
    'FAST': {'N_antennas': 1, 'filename': 'fast.json', 'ops': 5.0, 'color': 11,
            'perf': {'delta_nu': 1.0, 't_int': 300.0, 'SNR': 5, 'signal_type': signal_type},
            'd': 100.0}
}

colors = cb.colors('Paired', len(tel)-1)
plt.figure(figsize=(10, 6))

telescope = {}
for tel_name, info in tel.items():
    print("Loading telescope:", tel_name)
    telescope[tel_name] = sens.Telescope(info['filename'])
    telescope[tel_name].get_systems()
    lbl = info['label'] if 'label' in info else tel_name
    for sys_name, sys in telescope[tel_name].systems.items():
        telescope[tel_name].load(sys_name, sys)
        if 'ops' in info:
            telescope[tel_name].set_range('sefd', info['ops'])
        telescope[tel_name].calc_Smin(**info['perf'])
        telescope[tel_name].calc_Tx(d_ly=info['d'])
        ls = info['ls'] if 'ls' in info else '-'
        lw = info['lw'] if 'lw' in info else 3
        try:
            v = getattr(telescope[tel_name], to_plot)[sys_name] / scale
            plt.plot(telescope[tel_name].f[sys_name].to('GHz'), v, colors[info['color']], lw=lw, ls=ls, label=lbl)
            lbl = None
        except AttributeError:
            pass

plt.xscale('log')
plt.yscale('log')
plt.xlabel('Frequency (GHz)')
plt.ylabel(options[to_plot])
plt.grid(True, which="both", ls="--")
plt.legend()
plt.show()

def list_references():
    for tel_name, tel in telescope.items():
        for ref in tel.references:
            print(f"{tel_name}: {ref}")