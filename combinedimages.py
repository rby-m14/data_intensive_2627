import os
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"

from pathlib import Path
from astropy.io import fits
import matplotlib.pyplot as plt
import matplotlib.colors as colors
import numpy as np
import cv2
import matplotlib.patches as pchs
from astropy.wcs import WCS
from astropy import units
from astropy.coordinates import SkyCoord
from scipy.ndimage import map_coordinates

img = '~/euc_data/EUC_MER_BGSUB-MOSAIC-VIS_TILE102159484-116033_20241025T015934.885975Z_00.00.fits'
cat = '~/euc_data/EUC_MER_FINAL-CAT_TILE102159484-EF6D85_20241026T003047.133877Z_00.00.fits'

with fits.open(img, memmap=True) as hdu:
    # print(hdu.info())
    w = WCS(hdu[0].header)
    total_rows = hdu[0].data.shape[0]
    pad_width = (1000-(total_rows%1000))

    arrays=[]
    

    for i in range (0, total_rows, 1000):
        start_row = i
        
        if (start_row+1000) > total_rows:
  
            padded_array = np.pad(hdu[0].data[start_row:total_rows, :], pad_width=((0,pad_width),(0,0)), mode='minimum')

            image_data = padded_array

            img_shaped = np.reshape(image_data, (100,10,1920,10))
            img_mean = np.mean(img_shaped, axis=(1,3))

            arrays.append(img_mean)
        else:
            image_data = hdu[0].data[start_row:start_row+1000, :]

            img_shaped = np.reshape(image_data, (100,10,1920,10))
            img_mean = np.mean(img_shaped, axis=(1,3))
            arrays.append(img_mean)


    n_patches = int(total_rows/50)

    patches = np.zeros((n_patches, n_patches))

    patch_size = 50


    for i in range(0, total_rows, patch_size):
        for j in range(0, total_rows, patch_size):
            start_row = i
            start_col = j
            x_loc = int(i/50)
            y_loc = int(j/50)
            patch = hdu[0].data[start_row:start_row+50, start_col:start_col+50]
    
            patch_mean = np.mean(patch)

            patches[x_loc,y_loc] = patch_mean


    del hdu[0].data



full_array = np.zeros(((len(arrays)*(arrays[0].shape[0])), (arrays[0].shape[1])))

for i, arr in enumerate(arrays):
    start = i*100
    end = start + 100
    full_array[start:end, :] = arr


thr = np.percentile(patches, 2)
patches_width = patches.shape[0]

mask = patches < thr
dark_indices = np.where(patches < thr)

min_val, max_val = np.percentile(full_array, [1, 99]) 


fig, ax = plt.subplots()

plt.imshow(full_array, cmap='gray', vmin=min_val, vmax=max_val)
for r,c in zip(dark_indices[0], dark_indices[1]):
    rect = pchs.Rectangle((c*5, r*5), 5, 5, linewidth=1, edgecolor='r', facecolor='none', alpha=0.6)
    ax.add_patch(rect)
plt.colorbar()
plt.savefig('rectanglesonfullimg.png')




with fits.open(cat, memmap=True) as hdu:
    # print(hdu.info())
    table = hdu[1].data
    cols = table.columns.names

    # subset = table[1000:1100]
    coords = np.zeros((2, len(table)))
    for i,object in enumerate(table):

        raw_ra = (object['RIGHT_ASCENSION'])
        raw_dec = (object['DECLINATION'])
     
        ra = raw_ra * units.deg
        dec = raw_dec * units.deg

        sky = SkyCoord(ra=ra, dec=dec, frame='icrs')
        x, y = w.world_to_pixel(sky)

        coords[0, i] = x
        coords[1, i] = y

    del hdu[1].data


fig, ax = plt.subplots()

comp_coords = coords

comp_coords[0] = coords[0]/10
comp_coords[1] = coords[1]/10



dark_list = []

with fits.open(img, memmap=True) as hdu:
    image_data = hdu[0].data
    signal_vals = []
    coords = np.array([coords[1], coords[0]])
    signal_vals = map_coordinates(image_data, coords, order=1)


    for c, r in zip(dark_indices[0], dark_indices[1]):
        dark_patch = image_data[c:c+50,r:r+50]
        dark_list.append(dark_patch)
    del hdu[0].data


dark_array = np.concatenate(dark_list)

bg_std = np.std(dark_array)
bg_mean = np.mean(dark_array)


noise_thr = bg_mean + (5*bg_std)
real_signals = signal_vals[signal_vals > noise_thr]
pos_signals = signal_vals[signal_vals > 0.0]


min_signal_val = np.min(signal_vals)
min_bright_sig = np.min(real_signals)

print(f'Background {bg_mean} +/- {bg_std}')
print(f'5 standard deviations is {5*bg_std} and mean plus this is {bg_mean + (5*bg_std)}')
print(f'Minimum pixel value of registered object is {min_signal_val}')
print(f'Signal-to-noise ratio is {(min_signal_val-bg_mean)/bg_std}')
print(f'Minimum significant signal is {min_bright_sig}')

