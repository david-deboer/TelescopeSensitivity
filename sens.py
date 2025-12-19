import json
import numpy as np
from astropy import units as u
from astropy.constants import k_B


def Smin(SEFD, delta_nu=1.0, t_int=300.0, SNR=5, signal_type='bandlimited'):
    """
    Calculate the minimum detectable flux density (Smin) for a band-limited signal.

    Parameters:
    SEFD : float
        System Equivalent Flux Density in Jy
    delta_nu : float
        Bandwidth in Hz.
    t_int : float
        Integration time in seconds.
    N : int, optional
        Number of antennas (default is 1).
    SNR : float, optional
        Desired signal-to-noise ratio (default is 5).

    Returns:
    Smin : float
        Minimum detectable flux density in Jy.
    """
    if signal_type == 'bandlimited':
        # Calculate Smin using the band-limited radiometer equation
        Smin = SNR * SEFD * np.sqrt(delta_nu / t_int)
    else:
        # Calculate Smin using the narrowband radiometer equation
        Smin = SNR * SEFD / np.sqrt(delta_nu * t_int)

    return Smin


class Telescope:
    def __init__(self, filename):
        self.filename = filename
        self.info = json.load(open(filename, 'r'))
        self.sys = {}
        self.f = {}
        self.Ae = {}
        self.Tsys = {}
        self.sefd = {}
        self.Smin = {}
        self.Tx = {}
        self.references = []

    def __str__(self):
        if len(self.f) == 1:
            f_str = f"{self.f[0]:>5.2f} GHz"
            sefd_str = f"{self.sefd[0]:>6.1f} Jy"
            smin_str = f"{self.Smin[0]:>6.1f} Jy" if hasattr(self, 'Smin') else ""
            tx_str = f"{self.Tx[0]:>.2e} W" if hasattr(self, 'Tx') else ""
        else:
            f_str = f"{self.f[0]:>5.2f}-{self.f[-1]:>5.2f} GHz" if hasattr(self, 'f') else ""
            sefd_str = f"{self.sefd[0]:>6.1f}-{self.sefd[-1]:>6.1f} Jy" if hasattr(self, 'sefd') else ""
            smin_str = f"{self.Smin[0]:>6.1f}-{self.Smin[-1]:>6.1f} Jy" if hasattr(self, 'Smin') else ""
            tx_str = f"{self.Tx[0]:>.2e}-{self.Tx[-1]:>.2e} W" if hasattr(self, 'Tx') else ""
        return f"{self.name:<3s} {f_str:>5s} {sefd_str:>6s} {smin_str:>6s}   {tx_str:>10s} @ {self.d_ly} ly"

    def get_systems(self):
        """
        Automatically generate telescope systems based on the info dictionary.

        Attributes
        ----------
        all_systems : dict of tuples
            A dictionary containing the system parameters:
            {band name: (element name, band name, number of elements), ...}

        """
        self.systems = {}
        for ele in self.info:
            for band in self.info[ele]:
                n = self.info[ele][band].get('N', 1)
                self.systems[band] = [(ele, band, n)]

    def load(self, name, system):
        """
        Load a telescope system from the info dictionary.

        Parameters
        ----------
        system : list of tuples
            A list of tuples containing the system parameters:
            [(element name, band name, number of elements), ...]

        Attributes
        ----------
        sys : dict of tuples keyed on name
            input system
        f : np.ndarray
            Frequency array in provided unit
        sefd : np.ndarray or None
            SEFD array in Jy
        Ae : np.ndarray or None
            Effective area array in provided unit
        Tsys : np.ndarray or None
            System temperature array in provided unit
        
        """
        self.N = 0
        self.sys[name] = {}
        self._name = name
        for this in system:
            ele, band, n = this
            print(f"--- Loading {n}x{ele} {band}")
            self.sys[name][ele] = {}
            self.sys[name][ele][band] = {'N': n, 'f': None, 'sefd': None, 'Ae': None, 'Tsys': None,
                                         'reference': self.info[ele][band].get('reference', None)}
            self.references.append(f"{name}:{ele}:{band} -- {self.sys[name][ele][band]['reference']}")
            self.N += n
            for x in ['f', 'Ae', 'Tsys', 'sefd']:
                if x in self.info[ele][band]:
                    if x == 'Ae':
                        mult = n
                    elif x == 'sefd':
                        mult = 1.0 / n
                    else:
                        mult = 1.0
                    data = self.info[ele][band][x]
                    unit = self.info[ele][band]["units"][x]
                    self.sys[name][ele][band][x] = np.array(data) * u.Unit(unit) * mult
            if self.sys[name][ele][band]['Ae'] is not None and self.sys[name][ele][band]['Tsys'] is not None:
                if self.sys[name][ele][band]['sefd'] is not None:
                    print(f"Warning: Overwriting provided SEFD for {ele} {band}.")
                Ae = self.sys[name][ele][band]['Ae'].to(u.m**2).value
                Tsys = self.sys[name][ele][band]['Tsys'].to(u.K).value
                sefd = 2 * k_B.value * 1E26 * Tsys / Ae
                self.sys[name][ele][band]['sefd'] = sefd * u.Jy
        ele, band, n = system[0]
        self.f[name] = self.sys[name][ele][band]['f']
        self.sefd[name] = self.sys[name][ele][band]['sefd']
        self.Ae[name] = self.sys[name][ele][band]['Ae']
        self.Tsys[name] = self.sys[name][ele][band]['Tsys']

        if len(self.sys[name]) > 1:
            print("Combining multiple elements/bands into single arrays. Assumes matching frequency arrays!")
            print("YOU SHOULD REALLY FIX THIS TO HANDLE DIFFERENT FREQUENCY ARRAYS PROPERLY.")
            raise ValueError("Not ready yet.")
        # self.Ae = np.zeros(len(self.f)) * u.Unit("m2")
        # self.Tsys = np.zeros(len(self.f)) * u.Unit("K")
        # self.sefd = np.zeros(len(self.f)) * (1.0 / u.Unit("Jy"))
        # for ele in self.sys:
        #     for band in self.sys[ele]:
        #         self.f = self.sys[ele][band]['f']
        #         if self.sys[ele][band]['Ae'] is not None:
        #             self.Ae += self.sys[ele][band]['Ae']
        #         if self.sys[ele][band]['Tsys'] is not None:
        #             self.Tsys += self.sys[ele][band]['Tsys'] * self.sys[ele][band]['N'] / self.N
        #         if self.sys[ele][band]['sefd'] is not None:
        #             self.sefd += (1.0 / self.sys[ele][band]['sefd']) * self.sys[ele][band]['N'] / self.N
        # self.sefd = 1.0 / self.sefd

    def set_range(self, par='sefd', mult=1.5, name=None):
        """
        Cull data (f, sefd, Ae, Tsys) to only include points within a factor of `mult` of the minimum or sefd,Tsys or maximum of Ae.
        """
        if name is None:
            name = self._name
        parattr = getattr(self, par)[name]
        before = len(parattr)
        if par == 'Ae':
            epar = np.max(parattr)
            keep = np.where(parattr > epar / mult)[0]
            s = '/'
        else:
            epar = np.min(parattr)
            keep = np.where(parattr < epar * mult)[0]
            s = 'x'
        self.f[name] = self.f[name][keep]
        if self.Ae[name] is not None:
            self.Ae[name] = self.Ae[name][keep]
        if self.Tsys[name] is not None:
            self.Tsys[name] = self.Tsys[name][keep]
        if self.sefd[name] is not None:
            self.sefd[name] = self.sefd[name][keep]
        pc = 100.0 * len(keep) / before
        if pc < 100.0:
            print(f"\t{name}: Keeping {pc:.0f}% of {par} -- {epar:.1f} {s} {mult}")

    def calc_Smin(self, delta_nu=1.0, t_int=300.0, SNR=5, signal_type='bandlimited', name=None):
        if name is None:
            name = self._name
        self.delta_nu = delta_nu
        self.t_int = t_int
        self.SNR = SNR
        self.signal_type = signal_type
        self.Smin[name] = Smin(self.sefd[name], self.delta_nu, self.t_int, self.SNR, signal_type=signal_type)

    def calc_Tx(self, d_ly=100.0, name=None):
        """
        Calculate the required transmitter power (Tx) to achieve a given flux density (S) at distance (d).

        Parameters:
        S : float
            Desired flux density in Jy.
        d : float
            Distance to the source in meters.

        Returns:
        Tx : float
            Required transmitter power in Watts.
        """
        if name is None:
            name = self._name
        self.d_ly = d_ly
        # Convert distance from light-years to meters
        d = d_ly * 9.461e15
        # Convert S from Jy to W/m^2/Hz
        S_wm2hz = self.Smin[name] * 1e-26
        # Calculate Tx using the formula Tx = S * 4 * pi * d^2
        self.Tx[name] = S_wm2hz * 4 * np.pi * d**2