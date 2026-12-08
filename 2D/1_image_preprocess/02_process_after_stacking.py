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
from pathlib import Path
import pandas as pd
from tqdm import tqdm
import numpy as np
from lib.utils.io_utils import get_tif_list
from lib.cidre import cidre_walk
from lib.register import register_meta
from lib.stitch import patch_tiles
from lib.stitch import template_stitch
from lib.stitch import stitch_offset
from lib.os_snippets import try_mkdir
from lib.register import register_manual
from skimage.transform import resize
from skimage.util import img_as_uint

import shutil
from skimage.io import imread
from skimage.io import imsave
from scipy.io import loadmat

SRC_DIR = Path(str(DATA_ROOT / "raw_images"))
BASE_DIR = Path(str(RESULTS_ROOT))
RUN_ID = "section_01"
src_dir = SRC_DIR / RUN_ID
dest_dir = BASE_DIR / RUN_ID
aif_dir = dest_dir / 'focal_stacked'
sdc_dir = dest_dir / 'background_corrected'
rgs_dir = dest_dir / 'registered'
stc_dir = dest_dir / 'stitched'
rsz_dir = dest_dir / 'resized'
matdir = dest_dir / 'TileInfo.mat'

def resize_pad(img, size):
    img_resized = resize(img, size, anti_aliasing=True)
    img_padded = np.zeros(img.shape)
    y_start, x_start = (img.shape[0] - size[0]) // 2, (img.shape[1] - size[1]) // 2
    img_padded[y_start:y_start+size[0], x_start:x_start+size[1]] = img_resized
    img_padded = img_as_uint(img_padded)
    return img_padded

def resize_dir(in_dir, out_dir, chn):
    Path(out_dir).mkdir(exist_ok=True)
    chn_sizes = {'cy3': 2302, 'TxRed': 2303, 'FAM': 2301, 'DAPI': 2300}
    size = chn_sizes[chn]
    im_list = list(Path(in_dir).glob(f'*.tif'))
    for im_path in tqdm(im_list, desc=Path(in_dir).name):
        im = imread(im_path)
        im = resize_pad(im, (size, size))
        imsave(Path(out_dir)/im_path.name, im, check_contrast=False)

def resize_batch(in_dir, out_dir):
    try_mkdir(out_dir)
    cyc_paths = list(Path(in_dir).glob('cyc_*_*'))
    for cyc_path in cyc_paths:
        chn = cyc_path.name.split('_')[-1]
        if chn == 'cy5': shutil.copytree(cyc_path, Path(out_dir)/cyc_path.name, dirs_exist_ok=True)
        else: resize_dir(cyc_path, Path(out_dir)/cyc_path.name, chn)

def main():
    # load Tile size
    # TileX, TileY = 17, 13
    tile_data = loadmat(matdir)
    variable_names = [name for name in tile_data.keys() if not name.startswith('__')]
    TileX, TileY = int(tile_data[variable_names[0]][0][0]), int(tile_data[variable_names[1]][0][0])

    # background correction
    cidre_walk(aif_dir, sdc_dir)

    # color correction
    resize_batch(aif_dir, rsz_dir)

    # register
    ref_cyc = 1
    ref_chn_rgs = 'FAM'
    ref_dir = rsz_dir / f'cyc_{ref_cyc}_{ref_chn_rgs}'
    im_names = get_tif_list(ref_dir)
    meta_df = register_meta(str(rsz_dir), str(rgs_dir), ['FAM', 'TxRed', 'DAPI'], im_names, ref_cyc, ref_chn_rgs)
    meta_df.to_csv(rgs_dir / 'integer_offsets.csv')
    register_manual(rgs_dir/f'cyc_1_{ref_chn_rgs}', rsz_dir/'cyc_1_cy3', rgs_dir/'cyc_1_cy3')
    register_manual(rgs_dir/f'cyc_1_{ref_chn_rgs}', rsz_dir/'cyc_1_cy5', rgs_dir/'cyc_1_cy5')

    # stitch
    patch_tiles(rgs_dir/f'cyc_{ref_cyc}_{ref_chn_rgs}', 28 * 22)
    ref_chn_stc = 'FAM'
    stc_dir.mkdir(exist_ok=True)
    template_stitch(rgs_dir/f'cyc_{ref_cyc}_{ref_chn_stc}', stc_dir, 28, 22)
    offset_df = pd.read_csv(rgs_dir / 'integer_offsets.csv', index_col=0)
    stitch_offset(rgs_dir, stc_dir, offset_df)

if __name__ == "__main__":
    dest_dir.mkdir(parents=True, exist_ok=True)
    print('RUN_ID:', RUN_ID)
    main()
