import os
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"

from pathlib import Path
from astropy.io import fits
import matplotlib.pyplot as plt
import numpy as np
import cv2

file = '/user/home/oh23984/euc_data/EUC_PHZ_PHZCAT__20241120T003850.158262Z_00.00.fits'

n_spectra = 20

with fits.open(file, memmap=True) as hdu:
    print(hdu.info())
    table = hdu[1].data
    # cols = hdu[1].columns
    # print(cols.names)
    data = table[0:n_spectra]

    del hdu[1].data

step = 0.01
z_vals = np.arange(0, 6+step, step)

plt.plot(z_vals, data[0][1], c='k', linewidth=0.2)
plt.show()
plt.savefig('firstphzspectrum.png')

spectra = np.zeros((len(data), len(data[0][1])))

    
for i, line in enumerate(data):
    print(i)
    arr = line[1]
    spectra[i, :] = arr
    print(arr.shape)
print(spectra.shape)


for i in range(len(spectra)):
    plt.plot(z_vals, spectra[i], color='k', linewidth=0.2)
plt.show()
plt.savefig('stackedphzspectra.png')