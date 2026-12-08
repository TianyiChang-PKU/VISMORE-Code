# Step 1: Configure repository-relative data and output locations.
from pathlib import Path
import sys
_search_start = Path(__file__).resolve().parent
REPO_ROOT = next((p for p in (_search_start, *_search_start.parents)
                  if (p / ".vismore-root").is_file()), None)
if REPO_ROOT is None:
    raise RuntimeError("Start this notebook or script inside the VISMORE repository.")
RUN_ID = "section_01"
DATA_ROOT = REPO_ROOT / "inputs" / "2D"
RESULTS_ROOT = REPO_ROOT / "results" / "2D"
SUPPORT_ROOT = REPO_ROOT / "2D" / "support"
sys.path.insert(0, str(SUPPORT_ROOT))
# Configure the retained sample RUN_ID and input filenames below before execution.

from pathlib import Path
from tqdm import tqdm
from math import ceil
import numpy as np
import cv2
import scipy.ndimage as ndi
from scipy.spatial import KDTree
from skimage.io import imread
from skimage import measure
from skimage.filters import threshold_local
from skimage.morphology import remove_small_objects
from skimage.morphology import disk
from skimage.feature import peak_local_max
from skimage.segmentation import watershed

MIN_REGION = 400
MIN_CELL_SIZE = 400
BLOCK_SIZE = 20000
BLOCK_STRIDE = BLOCK_SIZE - 100
PROCESSED_BASE_DIR = Path(str(RESULTS_ROOT))

def segment_cell(im,offset_value=400,BLOCK_SIZE=251): # offset_value 1000 for brain, cancer sample，400 for embryo
    threshold_im = threshold_local(im,BLOCK_SIZE,offset=-offset_value)
    threshold_sup = np.quantile(threshold_im,0.98)
    threshold_im[threshold_im>threshold_sup] = threshold_sup
    bool_mask = im > threshold_im
    bool_mask = remove_small_objects(bool_mask, MIN_REGION)
    cells = np.zeros(im.shape,dtype=np.uint16)
    cells[im>threshold_im] = 1000
    cells = cv2.dilate(cells,disk(3))
    cells = cv2.erode(cells,disk(2))
    cells = cells > 0
    cells = remove_small_objects(cells, MIN_REGION)
    distance = ndi.distance_transform_edt(cells)
    coordinates = peak_local_max(distance, min_distance=7)
    mask = np.zeros(distance.shape, dtype=bool)
    mask[tuple(coordinates.T)] = True
    markers = measure.label(mask)
    segmented = watershed(-distance,markers,mask=cells)
    unique, counts = np.unique(segmented, return_counts=True)
    small_labels = unique[counts<MIN_CELL_SIZE]
    segmented[np.isin(segmented,small_labels)] = 0.0
    coordinates = coordinates[segmented[coordinates[:,0],coordinates[:,1]]!=0.0]
    return coordinates,segmented

def block_segment(im,out_dir):
    overlap = BLOCK_STRIDE - BLOCK_SIZE
    y,x = im.shape
    y_steps = ceil((y-overlap) / BLOCK_STRIDE)
    x_steps = ceil((x-overlap) / BLOCK_STRIDE)
    print(f'Segmenting image with {im.shape}...')
    print(f'A total of {y_steps} x {x_steps} blocks...')
    for y_step in tqdm(range(y_steps)):
        for x_step in range(x_steps):
            block = im[y_step*BLOCK_STRIDE:y_step*BLOCK_STRIDE+BLOCK_SIZE,x_step*BLOCK_STRIDE:x_step*BLOCK_STRIDE+BLOCK_SIZE]
            coordinates,segmented = segment_cell(block)
            coordinates += [y_step*BLOCK_STRIDE,x_step*BLOCK_STRIDE]
            np.savetxt(Path(out_dir)/f'centroids_y_{y_step}_x_{x_step}.csv',coordinates,fmt='%d',delimiter=',')

def remove_duplicates(coordinates,distance=5):
    tree = KDTree(coordinates)
    pairs = tree.query_pairs(distance)
    neighbors = {}
    for i,j in pairs:
        if i not in neighbors:
            neighbors[i] = set([j])
        else:
            neighbors[i].add(j)
        if j not in neighbors:
            neighbors[j] = set([i])
        else:
            neighbors[j].add(i)
    keep = []
    discard = set()
    nodes = set([s[0] for s in pairs]+[s[1] for s in pairs])
    for node in nodes:
        if node not in discard:
            keep.append(node)
            discard.update(neighbors.get(node,set()))
    coordinates_simplified = np.delete(coordinates, list(discard), axis=0)
    return coordinates_simplified

def combine_centroids(in_dir):
    centroids_all = None
    centroids_list = list(Path(in_dir).glob('centroids_y_*_x_*.csv'))
    for path in centroids_list:
        centroids = np.loadtxt(path, delimiter=',',dtype=int)
        if len(centroids) == 0:
            continue
        elif len(centroids.shape) == 1:
            centroids = centroids[np.newaxis,:]
        if centroids_all is None:
            centroids_all = centroids
        else:
            centroids_all = np.unique(np.concatenate((centroids_all,centroids),axis=0),axis=0)
    print(f'Total number of centroids: {centroids_all.shape[0]}')
    centroids_all = remove_duplicates(centroids_all)
    print(f'Number of unique centroids: {centroids_all.shape[0]}')
    np.savetxt(Path(in_dir)/'centroids_all.csv',centroids_all,fmt='%d',delimiter=',')

def segment_pipeline(run_id):
    base_dir = PROCESSED_BASE_DIR / run_id
    stc_dir = base_dir / 'stitched'
    seg_dir = base_dir / 'segmented'
    seg_dir.mkdir(parents=True, exist_ok=True)
    cell_im_name = 'cyc_1_DAPI.tif'
    im = imread(stc_dir/cell_im_name)
    block_segment(im,seg_dir)
    combine_centroids(seg_dir)

#if __name__ == '__main__':
#    pass

if __name__ == '__main__':
    segment_pipeline(RUN_ID)
