"""Settings for the thesis code.

Set these environment variables before running (or edit the defaults below):
  THESIS_DATA_PATH  folder where datasets and results are stored (default: ./data)
  INFURA_KEY        your Infura API key (only needed for scraping and the online tests)
"""
import os

global_path = os.environ.get(
    "THESIS_DATA_PATH",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "data"),
)
global_path = os.path.join(global_path, "")  # the code expects a trailing slash

_key = os.environ.get("INFURA_KEY", "").strip()
API_key = _key if _key.startswith("http") else ("https://mainnet.infura.io/v3/" + _key if _key else "")

# Folders the experiment code reads from and writes to.
_FOLDERS = (
    ["Scrap Blockchain Database", "Blockchain Database", "Individual retrieval time dataset",
     "Compressed M1 dataset", "DCBF dataset", "Group bf plots", "DTI plots", "CBF plots"]
    + ["Group blockchain Method%d Dataset" % i for i in range(1, 5)]
    + ["DTI M%d blockchain Dataset" % i for i in range(1, 15)]
)
for _folder in _FOLDERS:
    os.makedirs(os.path.join(global_path, _folder), exist_ok=True)
