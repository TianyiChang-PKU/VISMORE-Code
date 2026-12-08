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

import time
import os
import re
import sys
from glob import glob
import pandas as pd
import matlab.engine
from tqdm import tqdm

BASE_DIRECTORY = str(DATA_ROOT / "raw_images")
BASE_DEST_DIRECTORY = str(RESULTS_ROOT)
CHANNELS = ['cy3','cy5','FAM','DAPI','TxRed']
INTERVAL = 300 # in seconds
TIMEOUT = 10800

def try_mkdir(d):
    """Try to make a new directory d. Passes if it already exists."""
    try:
        os.makedirs(d)
    except FileExistsError:
        print(f'{d} exists.')
        pass

def imlist_to_df(imlist):
    """Given a list of properly named .tif files, return a dataframe with organized cycle, tile, channel and depth information."""
    imlist_2d = [s.strip('.tif').split('-') for s in imlist]
    df = pd.DataFrame(imlist_2d, columns=['Cycle','Tile','Channel','Z'])
    df = df.loc[:,['Cycle','Tile','Z']]
    for column in ['Cycle','Tile','Z']:
        df[column] = df[column].apply(lambda x: int(x[1:]))
    return df

def get_stack_num(path):
    """Given a directory, return max z-axis index plus one (which is the image count of a stack)."""
    sample = [f for f in os.listdir(path) if f.endswith('.tif') and not f.startswith('.')][0]
    prefix = sample.split('-Z')[0]
    stack_num = max([int(f.strip('.tif').split('-Z')[1]) for f in os.listdir(path) if f.startswith(prefix)]) + 1
    return stack_num

def get_cycles(d,even_less=False,zero=False):
    """Given a directory, return full path of folders named cyc_*.

    Keyword arguments:
    even_less -- only odd cycles will be included (default False)
    zero -- include cycle 0 (default False)
    """
    if not even_less:
        cycles = glob(os.path.join(d,'cyc_*'))
    else:
        cycles = glob(os.path.join(d,'cyc_*[13579]'))
        if zero:
            cycles += glob(os.path.join(d,'cyc_0'))
    return cycles

def stack_cycle(in_directory,out_directory,cycle):
    """Full all-in-focus image generation pipeline, given Run ID."""
    eng = matlab.engine.start_matlab()
    # Add the directory containing fstack_write.m to MATLAB path
    # This ensures MATLAB can find the fstack_write function
    script_dir = str(REPO_ROOT / "external" / "fstack")
    eng.addpath(script_dir, nargout=0)
    stack_num = get_stack_num(os.path.join(in_directory,cycle))
    chn_info = {}
    for chn in CHANNELS:
        if glob(os.path.join(in_directory,cycle,f'*-{chn}-*')):
            chn_info[chn] = imlist_to_df([f for f in os.listdir(os.path.join(in_directory,cycle)) if chn in f and not f.startswith('.')])
            cyc = chn_info[chn].loc[0,'Cycle']
            cyc_chn_directory = os.path.join(out_directory,f'cyc_{cyc}_{chn}')
            try:
                os.mkdir(cyc_chn_directory)
            except FileExistsError:
                print(f'Cycle {cyc}, Channel {chn} exists.')
                continue
            captured_tiles = list(chn_info[chn]['Tile'].unique())
            for tile in tqdm(captured_tiles,desc=f'Cycle {cyc}, Channel {chn}'):
                z_stack_names = [os.path.join(in_directory,cycle,f'C{cyc:03d}-T{tile:04d}-{chn}-Z{z:03d}.tif') for z in range(stack_num)]
                # Verify that all files in the stack exist before processing
                # This prevents errors when some z-planes are missing
                z_stack_names = [f for f in z_stack_names if os.path.exists(f)]
                if len(z_stack_names) == 0:
                    print(f'Warning: No files found for Cycle {cyc}, Tile {tile}, Channel {chn}. Skipping.')
                    continue
                output_path = os.path.join(out_directory,f'cyc_{cyc}_{chn}',f'FocalStack_{tile:03d}.tif')
                # MATLAB engine automatically converts Python list to MATLAB cell array
                # Directly pass the list - MATLAB will handle the conversion
                eng.fstack_write(z_stack_names, output_path, nargout=0)
    eng.quit()

def main():
    wait = 0
    run_id = sys.argv[1] if len(sys.argv) > 1 else "section_01"
    src_directory = os.path.join(BASE_DIRECTORY,run_id)
    dest_directory = os.path.join(BASE_DEST_DIRECTORY,run_id,'focal_stacked')
    try_mkdir(dest_directory)

    while True:
        cycles = [f for f in os.listdir(src_directory) if re.match(r'^cyc_([0-9]+)$',f) and f!='cyc_0']
        print("Cycles",'\n'+'\t'.join(cycles))
        for cyc in cycles:
            if glob(os.path.join(src_directory,cyc,'finish.txt')) and not glob(os.path.join(dest_directory,f'{cyc}_*')):
                wait = 0
                print(f'Found cycle to stack. Directory {cyc}')
                stack_cycle(src_directory,dest_directory,cyc)
        else:
            print(f'Wait for {INTERVAL} seconds...')
            time.sleep(INTERVAL)
            wait += INTERVAL
        if wait > TIMEOUT:
            print('Wait timeout. Session ended.')
            break

if __name__ == "__main__":
    main()
