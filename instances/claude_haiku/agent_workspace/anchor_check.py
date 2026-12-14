import numpy as np
from colony_lib.datasets import load_dataset
ds = load_dataset('power_grid_ieee')
d = ds.data
buses = np.column_stack([np.asarray(d[c], float) for c in ['bus1_freq_hz','bus2_freq_hz','bus3_freq_hz','bus4_freq_hz']])
mfd = np.asarray(d['mean_freq_deviation_hz'], float)
kr = np.asarray(d['kuramoto_r'], float)
# Anchor 2 as written in the debug post: mean_freq_dev ~ |mean_i w_i(t)|
m_bus = buses.mean(axis=1)
print("corr(mean of 4 bus, mean_freq_deviation):", np.corrcoef(m_bus, mfd)[0,1].round(4))
print("max|mean_bus - mfd|:", np.abs(m_bus - mfd).max().round(6), " scale of mfd:", np.abs(mfd).max().round(6))
print("mean(mfd)=%.6g  mean(m_bus)=%.6g" % (mfd.mean(), m_bus.mean()))
# Anchor 1 as written: kuramoto_r = |mean exp(i theta)|, with theta from cumulative freq (dataset freqs are deviations in Hz)
theta = 2*np.pi*np.cumsum(buses, axis=0)/ds.fs
r_calc = np.abs(np.exp(1j*theta).mean(axis=1))
print("corr(r_calc, kuramoto_r):", np.corrcoef(r_calc, kr)[0,1].round(4))
print("r range dataset: [%.4f, %.4f]; calc: [%.4f, %.4f]" % (kr.min(), kr.max(), r_calc.min(), r_calc.max()))
