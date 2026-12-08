# Step 1: Configure repository-relative data and output locations.
from pathlib import Path
import sys
_search_start = Path(__file__).resolve().parent
REPO_ROOT = next((p for p in (_search_start, *_search_start.parents)
                  if (p / ".vismore-root").is_file()), None)
if REPO_ROOT is None:
    raise RuntimeError("Start this notebook or script inside the VISMORE repository.")
DATA_ROOT = REPO_ROOT / "inputs" / "2D"
RESULTS_ROOT = REPO_ROOT / "results" / "2D"
SUPPORT_ROOT = REPO_ROOT / "2D" / "support"
sys.path.insert(0, str(SUPPORT_ROOT))
# Configure the retained sample RUN_ID and input filenames below before execution.

import os
import glob
import shutil
from pathlib import Path
import numpy as np
import pandas as pd
from tqdm import tqdm
from pathos.multiprocessing import ProcessingPool as Pool

import cv2
from skimage.io import imread
from scipy.spatial import KDTree
from skimage.feature import peak_local_max
import tifffile

CHANNELS = ['cy3_before_UV', 'cy5_before_UV', 'FAM_before_UV', 'TxRed_before_UV','cy3_after_UV','cy5_after_UV','FAM_after_UV','TxRed_after_UV']
# Map optical round/channel identities to actual stitched filenames.
# Set these explicitly if stage 1 produced cyc_* names; no UV order is inferred.
CHANNEL_FILES = {channel: f"{channel}.tif" for channel in CHANNELS}
BASE_DIR = Path(str(RESULTS_ROOT))
RUN_ID = "section_01"
src_dir = BASE_DIR / RUN_ID
stc_dir = src_dir / 'stitched'
read_dir = src_dir / 'readout'
tmp_dir = read_dir / 'tmp'
os.makedirs(read_dir, exist_ok=True)
os.makedirs(tmp_dir, exist_ok=True)

# parameters
TOPHAT_KERNEL_SIZE = 7
TOPHAT_BREAK = 100 #50
LOCAL_MAX_ABS_THRE = 400 # 100
INTENSITY_THRE = None # INTENSITY_ABS_THRE should be a little bigger than LOCAL_MAX_ABS_THRE
CHECK_SNR = False

# Threshold after extracting points
SUM_THRESHOLD = 400 # SUM_THRESHOLD should be 5 * INTENSITY_ABS_THRE
G_ABS_THRESHOLD = 1500
G_THRESHOLD = 3 #
G_MAXVALUE = 5 #

def tophat_spots(image):
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (TOPHAT_KERNEL_SIZE, TOPHAT_KERNEL_SIZE))
    return cv2.morphologyEx(image, cv2.MORPH_TOPHAT, kernel)

def divide_main(shape, max_volume=10**8, overlap=500, data_dict=None):
    def decorator(func):
        def wrapper(*args, **kwargs):
            if len(shape) == 3:
                zrange, xrange, yrange = shape
            elif len(shape) == 2:
                yrange, xrange = shape
                zrange = 1

            xy_size = int(np.sqrt(max_volume / zrange))
            x_num = -(-(xrange - overlap) // (xy_size - overlap))
            y_num = -(-(yrange - overlap) // (xy_size - overlap))
            cut_x = xrange // x_num + overlap
            cut_y = yrange // y_num + overlap
            print(f"n_tile: {x_num * y_num};",
                  f"\nx_tile_num: {x_num};", f"y_tile_num: {y_num};",
                  f"\nblock_x: {cut_x};", f"block_y: {cut_y};", f"overlap: {overlap};")

            with tqdm(total=x_num * y_num, desc='tile') as pbar:
                for x_pos in range(x_num):
                    pad_x = x_pos * (cut_x - overlap)
                    for y_pos in range(y_num):
                        pad_y = y_pos * (cut_y - overlap)
                        func_args = {
                            'pad_x': pad_x, 'cut_x': cut_x,
                            'pad_y': pad_y, 'cut_y': cut_y,
                            'x_pos': x_pos, 'y_pos': y_pos,
                            'x_num': x_num, 'y_num': y_num,
                            'overlap': overlap,
                            'data_dict': data_dict
                        }
                        func_args.update(kwargs)
                        func(*args, **func_args)
                        pbar.update(1)
        return wrapper
    return decorator

def extract_coordinates(image, local_max_thre=200, intensity_thre=None): #quantile=0.96):
    meta = {}
    coordinates = peak_local_max(image, min_distance=2, threshold_abs=local_max_thre)
    meta['Coordinates brighter than given SNR'] = coordinates.shape[0]
    meta['Image mean intensity'] = float(np.mean(image))
    if intensity_thre is not None:
        if intensity_thre<=1:
            intensities = image[coordinates[:, 0], coordinates[:, 1]]
            meta[f'{intensity_thre} quantile'] = float(np.quantile(intensities, intensity_thre))
            intensity_thre = np.quantile(intensities, intensity_thre)
        coordinates = coordinates[image[coordinates[:, 0], coordinates[:, 1]]>intensity_thre]

    meta['Final spots count'] = coordinates.shape[0]
    return coordinates

def calculate_snr(image, points, neighborhood_size=10, verbose=True):
    """
    Calculate the Signal-to-Noise Ratio for given points in an image.
    SNR is defined as the value at the point divided by the minimum value in its neighborhood.

    :param image_path: Path to the TIF image file.
    :param points: List of tuples (x, y) representing the coordinates in the image.
    :param neighborhood_size: Size of the square neighborhood around the point.
    :return: Dictionary of SNR values for each point.
    """
    # Calculate the half size of the neighborhood
    offset = -int( - neighborhood_size // 2)
    padded_img = np.pad(image, offset, mode='edge')
    snr_values = []
    # Process each point
    for point in tqdm(points, disable=not verbose, desc='Calculating snr', position=1, leave=False):
        y, x = point
        # Define the neighborhood bounds
        x_min = x
        x_max = x + neighborhood_size
        y_min = y
        y_max = y + neighborhood_size

        # Extract the neighborhood
        neighborhood = padded_img[y_min:y_max, x_min:x_max]
        # Find the minimum value in the neighborhood
        min_val = np.min(neighborhood)
        # Calculate SNR
        point_val = image[y, x]
        snr = point_val / min_val if min_val != 0 else float('inf')  # Avoid division by zero
        # Store the result
        snr_values.append(snr)

    return snr_values

def extract_signal(image_big, pad_x, cut_x, pad_y, cut_y,
                   tophat_mean, snr=8, # peak local max threshold
                   QUANTILE=0.1, # intensity threshold
                   check_snr=False,
                   kernel=np.ones((3, 3), np.uint8)): ### 20241022 5,5

    image_raw = image_big[pad_y: pad_y + cut_y, pad_x: pad_x + cut_x]
    # tophat spots
    image = tophat_spots(image_raw)
    image[image < TOPHAT_BREAK] = 0

    # extract coordinates
    coordinates = extract_coordinates(image, local_max_thre=LOCAL_MAX_ABS_THRE, intensity_thre=INTENSITY_THRE) #quantile=QUANTILE)

    if check_snr: snr = calculate_snr(image_raw, coordinates)
    else: snr = None
    del image_raw

    # find signal
    Maxima = np.zeros(image.shape, dtype=np.uint16)
    Maxima[coordinates[:, 0], coordinates[:, 1]] = 255
    image[Maxima <= 0] = 0  # Mask

    # dilation of image
    image = cv2.dilate(image, kernel, iterations=1)
    return coordinates, snr, image

def read_intensity(image_dict, coordinates, channel, snr=None):
    if snr is None: intensity = pd.DataFrame({'Y': coordinates[:, 0], 'X': coordinates[:, 1], 'Channel': [channel]*len(coordinates)})
    else: intensity = pd.DataFrame({'Y': coordinates[:, 0], 'X': coordinates[:, 1], 'Channel': [channel]*len(coordinates), 'snr': snr})

    for image_name, image in image_dict.items():
        intensity[image_name] = image[coordinates[:, 0], coordinates[:, 1]]
    return intensity

def remove_duplicates(coordinates):
    tree = KDTree(coordinates)
    pairs = tree.query_pairs(2)
    neighbors = {}  # dictionary of neighbors
    for i, j in pairs:  # iterate over all pairs
        if i not in neighbors: neighbors[i] = set([j])
        else: neighbors[i].add(j)
        if j not in neighbors: neighbors[j] = set([i])
        else: neighbors[j].add(i)

    keep = []
    discard = set()  # a list would work, but I use a set for fast member testing with `in`
    nodes = set([s[0] for s in pairs]+[s[1] for s in pairs])
    for node in nodes:
        if node not in discard:  # if node already in discard set: skip
            keep.append(node)  # add node to keep list
            # add node's neighbors to discard set
            discard.update(neighbors.get(node, set()))
    centroids_simplified = np.delete(coordinates, list(discard), axis=0)
    return centroids_simplified

def main(max_memory = 24): # unit: GB
    with tifffile.TiffFile(stc_dir / CHANNEL_FILES[CHANNELS[0]]) as tif:
        image_shape = tif.series[0].shape
    if len(image_shape) != 2:
        raise ValueError(f"Expected registered YX section images, got {image_shape}")
    print(f"2D section dimensions (Y, X): {image_shape}")

    # Read the image file size.
    file_size_bytes = os.path.getsize(stc_dir / CHANNEL_FILES[CHANNELS[0]])
    file_size_gegabytes = file_size_bytes / (1024 ** 3)  # Convert bytes to GiB.
    print(f'Image file size: {file_size_bytes} bytes ({file_size_gegabytes:.2f} GB)')
    max_volume = (max_memory) * 1024 ** 3 # byte
    max_volume /= 2 # 2byte for one pixel
    max_volume /= 4 # 4 channel
    max_volume /= 2 # tophat to double
    max_volume /= 2 # more space

    # extract intensity
    tophat_mean_dict = dict()
    for channel in CHANNELS:
        with tifffile.TiffFile(stc_dir / CHANNEL_FILES[channel]) as tif:
            image = tif.asarray()
            memmap_shape = image.shape
            memmap_dtype = image.dtype

            if f'{channel}.dat' not in os.listdir(tmp_dir):
                memmap_array = np.memmap(tmp_dir / f'{channel}.dat', dtype=memmap_dtype, mode='w+', shape=memmap_shape)
                memmap_array[:] = image[:]
                memmap_array.flush()
                del memmap_array

            tophat_mean_dict[channel] = np.mean(tophat_spots(image))

    @divide_main(shape=image_shape, max_volume=max_volume, overlap=500)
    def extract_intensity(channels=CHANNELS, **kwargs):
        pad_x = kwargs['pad_x']
        cut_x = kwargs['cut_x']
        pad_y = kwargs['pad_y']
        cut_y = kwargs['cut_y']
        x_pos = kwargs['x_pos']
        y_pos = kwargs['y_pos']

        image_dict = {}
        coordinate_dict = {}
        snr_dict = {}

        def process_channel(channel, check_snr=CHECK_SNR):
            image_path = tmp_dir / f'{channel}.dat'
            image = np.memmap(str(image_path), dtype=memmap_dtype, mode='r', shape=memmap_shape)
            coordinate, snr, image_data = extract_signal(image, pad_x, cut_x, pad_y, cut_y,
                                                         snr=4, tophat_mean=tophat_mean_dict[channel], check_snr=check_snr)
            return channel, coordinate, snr, image_data

        with Pool() as pool:
            results = pool.map(process_channel, channels)

        for channel, coordinate, snr, image_data in results:
            coordinate_dict[channel] = coordinate
            image_dict[channel] = image_data
            if CHECK_SNR: snr_dict[channel] = snr

        # for channel in channels:
        #     # extract signal
        #         image, pad_x, cut_x, pad_y, cut_y, snr=8, tophat_mean=tophat_mean_dict[channel])
        if CHECK_SNR: intensity = pd.concat([read_intensity(image_dict, coordinate_dict[channel], channel=channel, snr=snr_dict[channel]) for channel in coordinate_dict.keys()])
        else: intensity = pd.concat([read_intensity(image_dict, coordinate_dict[channel], channel=channel) for channel in coordinate_dict.keys()])
        intensity['X'] = intensity['X'] + pad_x
        intensity['Y'] = intensity['Y'] + pad_y
        intensity.to_csv(tmp_dir / f'intensity_block_{x_pos}_{y_pos}.csv')

    extract_intensity(channels=CHANNELS)

    # stitch all block
    global intensity
    intensity = pd.DataFrame()

    @divide_main(shape=image_shape, max_volume=max_volume, overlap=500)
    def stitch_all_block(**kwargs):
        global intensity
        pad_x = kwargs['pad_x']
        cut_x = kwargs['cut_x']
        pad_y = kwargs['pad_y']
        cut_y = kwargs['cut_y']
        x_pos = kwargs['x_pos']
        y_pos = kwargs['y_pos']
        x_num = kwargs['x_num']
        y_num = kwargs['y_num']
        overlap = kwargs['overlap']

        tmp_intensity = pd.read_csv(tmp_dir / f'intensity_block_{x_pos}_{y_pos}.csv', index_col=0)
        xmin, xmax = pad_x + overlap//4, pad_x + cut_x - overlap//4
        if x_pos == 1: xmin = 0
        elif x_pos == x_num: xmax = pad_x + cut_x

        ymin, ymax = pad_y + overlap//4, pad_y + cut_y - overlap//4
        if y_pos == 1: ymin = 0
        elif y_pos == y_num: ymax = pad_y + cut_y

        tmp_intensity = tmp_intensity[(tmp_intensity['Y'] >= ymin) & (tmp_intensity['Y'] <= ymax) &
                                      (tmp_intensity['X'] >= xmin) & (tmp_intensity['X'] <= xmax)]

        intensity = pd.concat([intensity, tmp_intensity])

    stitch_all_block()

    # save original intensity file
    intensity = intensity.rename(columns={'cy5_before_UV': 'R_1','cy5_after_UV': 'R_2','TxRed_before_UV': 'Ye_1','TxRed_after_UV': 'Ye_2', 'cy3_before_UV': 'G_1','cy3_after_UV': 'G_2', 'FAM_before_UV': 'B_1','FAM_after_UV': 'B_2'})
    intensity = intensity.reset_index(drop=True)
    intensity.to_csv(tmp_dir / 'intensity_all.csv')
    print('raw_read:', len(intensity))

    # crosstalk elimination

    # remove tmp files
    for file_path in glob.glob(str(tmp_dir / '*.dat')):
        os.remove(file_path)
    print(f"Removed .dat files")

    # remove tmp files
    # if os.path.exists(tmp_dir):
    #     shutil.rmtree(tmp_dir)
    # else: print(f"The directory '{tmp_dir}' does not exist.")

if __name__ == '__main__':
    # copy this file to the dest_dir
    current_file_path = os.path.abspath(__file__)
    target_file_path = os.path.join(read_dir, os.path.basename(current_file_path))
    try: shutil.copy(current_file_path, target_file_path)
    except shutil.SameFileError: print('The file already exists in the destination directory.')
    except PermissionError: print("Permission denied: Unable to copy the file.")
    except FileNotFoundError: print("File not found: Source file does not exist.")
    except Exception as e: print(f"An error occurred: {e}")
    print('RUN_ID:', RUN_ID)
    main()
