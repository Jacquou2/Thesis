# Bloom Filter Variants for Faster Log Retrieval on Ethereum

Diploma thesis, *"Evaluating the Performance of Bloom Filters on the Ethereum Blockchain"*,
School of Electrical and Computer Engineering, Democritus University of Thrace (October 2024),
supervised by Prof. Pavlos Efraimidis.
Part of this work was published as **["Bloom Filter Variations for Enhanced Log Search in Ethereum"](https://ieeexplore.ieee.org/document/11114420)**
at the IEEE International Conference on Blockchain and Cryptocurrency (ICBC) 2025.

## Summary

Smart contracts on Ethereum store information in **logs**, and there are more than 4 billion of them.
To find a log, an Ethereum node first checks a 2048-bit **bloom filter** in each block header
and only reads the block's logs when the filter answers "maybe". Bloom filters allow false
positives, and every false positive means reading a whole block for nothing.

This project:

1. measures how much the bloom filter speeds up log retrieval compared with brute force, using real
   Ethereum data downloaded from Infura,
2. shows that most of Ethereum's false positives are **justified**: the address and topics really are
   in the block, but in different logs, because many logs share the same addresses and topics,
3. designs and tests new bloom filter variants that use these properties of Ethereum
   (**group**, **DTI** and **compressed** bloom filters).

## Results

Measured by retrieving 1,000 random logs from two datasets of 1,000 real Ethereum blocks each
(blocks 19,860,000–19,861,000 and 19,870,000–19,871,000) and comparing the number of blocks checked
with Ethereum's own bloom filter.

| Variant | False-positive improvement (dataset 1 / dataset 2) | Storage | Trade-off |
|---|---|---|---|
| Compressed DTI bloom filter | **60% / 49.3%** | −12.9% | adds the transaction hash; filters must be decompressed |
| Group bloom filter, Method 4 | **58.6% / 57.2%** | same | changes how logs are assigned to blocks; checks 4× fewer filters |
| DTI Method 3.1 | 48.8% / 29% | same | adds the transaction hash to the filter |
| Compressed bloom filter | 11.3% / 11.8% | −3% | filters must be decompressed |
| DTI Method 2.1 | 5.7% / −1.2% (+1.4% with 10,000 logs) | same | **no extra cost** |

**Compressed DTI bloom filter** (best result): 30,189 blocks checked instead of 76,081 with Ethereum's bloom filter
![Blocks checked: bloom filter vs brute force vs compressed DTI bloom filter](images/compressed_dti_blocks_checked.png)

**Group bloom filter, Method 4**
![Blocks checked: bloom filter vs brute force vs group bloom filter Method 4](images/group_bf_method4_blocks_checked.png)

**DTI Method 3.1**
![Blocks checked: bloom filter vs brute force vs DTI Method 3.1](images/dti_m3_1_blocks_checked.png)

**Compressed bloom filter**
![Blocks checked: bloom filter vs brute force vs compressed bloom filter](images/compressed_bf_blocks_checked.png)

*Number of blocks checked when retrieving 1,000 random logs from blocks 19,860,000–19,861,000 (lower is better).*

**The variants in short**
- **Group bloom filter:** logs from groups of 4 blocks are split by a hash of their address, so logs
  that share an address end up in the same filter. Method 4 also places those logs in the same block.
- **DTI (Different Topic Insertion):** changes *what* is inserted into the filter (e.g. address joined
  with topics, or the transaction hash) and how many bits each element sets.
- **Compressed bloom filter:** a larger, sparser filter (m = 5,000, k = 1) that is compressed with
  arithmetic coding to about the size of Ethereum's 2048-bit filter.

## Repository structure

| File | Contents |
|---|---|
| `scrape.py` | command-line tool that downloads real Ethereum data from Infura and stores it locally |
| `config.py` | settings: data folder and Infura key |
| `real_Ethereum_data_functions.py` | data scraping, and bloom filter vs brute force retrieval (offline and online) — Chapter 3 |
| `group_bloom_filter.py` | group bloom filter Methods 1–4 — Chapter 4.2 |
| `dti_bloom_filter.py` | DTI method families 1–3 and compressed DTI — Chapters 4.3 and 4.4.5 |
| `compressed_bloom_filter.py` | compressed and dynamically compressed bloom filters — Chapter 4.4 |
| `fake_data_functions.py` | the same comparison on randomly generated data |
| `example.py` | small-scale examples of every experiment in the thesis |
| `performance_test_examples.py` | examples for the fake-data and Chapter 3 tests |

## How to run

### 1. Install

You need Python 3.8 or newer.

```bash
git clone https://github.com/Jacquou2/Thesis.git
cd Thesis
pip install -r requirements.txt
```

On Windows, use `py -m pip install -r requirements.txt` if `pip` is not recognised.

> `web3` is pinned below version 7 in `requirements.txt`. From version 7 on, `.hex()` returns values
> without the `0x` prefix that this code relies on when it stores and parses logs.

### 2. Download real Ethereum data from Infura

Create a free account at [infura.io](https://www.infura.io/) and copy your API key. Then run:

```bash
python scrape.py --start 19860000 --end 19861000 --infura-key YOUR_INFURA_KEY
```

| Option | Meaning |
|---|---|
| `--start` | first block to download |
| `--end` | end block, **not included** (19860000–19861000 = 1,000 blocks) |
| `--infura-key` | your Infura API key, or the full endpoint URL `https://mainnet.infura.io/v3/<key>` |
| `--data-path` | *(optional)* where to store the data; default is the `data/` folder in the repo |

This creates two files in `data/Scrap Blockchain Database/`:
- `Logs for blocks 19860000 to 19861000`: one line per block. Each log is stored as
  `address topic1 ... topicN transactionHash`, and logs are separated by commas.
- `Bloom filters for blocks 19860000 to 19861000`: each block's bloom filter as an integer, one per line.

Scraping makes two requests per block, so large ranges take a long time. Datasets of up to
10,000 blocks are recommended. Each range only needs to be downloaded once.

To keep the key out of your command history, set it as an environment variable instead and leave out
`--infura-key`:

```powershell
$env:INFURA_KEY = "YOUR_INFURA_KEY"   # Windows PowerShell
```
```bash
export INFURA_KEY=YOUR_INFURA_KEY     # macOS / Linux
```

### 3. Run the experiments

Every experiment reads the downloaded files, so download the block range first.
Each test prints its results and shows its plots. The Chapter 4 tests also save the plots in
`data/Group bf plots/`, `data/DTI plots/` and `data/CBF plots/`, and the Chapter 3 tests save the
retrieval time of every log in `data/Individual retrieval time dataset/`.

**Bloom filter vs brute force (Chapter 3)**

```python
import real_Ethereum_data_functions as eth

# Logs at the start, middle and end of the range: 10 logs each with 1, 2 and 3 topics
eth.Log_Retrieval_TimeComparison_PositionBased_OfflineTest_plot((10, 10, 10), (19860000, 19861000))

# Logs with 1, 2 or 3 topics, plus logs that are not in the range,
# taken from a second downloaded dataset (here 19870000-19870100)
eth.Log_Retrieval_TimeComparison_TopicBased_OfflineTest_plot((10, 10, 10), (19860000, 19861000), (19870000, 19870100))
```

The `..._OnlineTest_plot` versions take the same arguments but retrieve the logs live from Infura.
They need `INFURA_KEY` to be set.

**Group bloom filters (Chapter 4.2)**

```python
import group_bloom_filter as gbf

dataset = (19860000, 19861000)
gbf.Create_Group_BF_from_Scraped_data_4G_Method4(*dataset)              # build the filters once
gbf.Log_Retrieval_Random_TopicBased_Bloom_Brute_GBF_plot(1000, dataset, 4)  # retrieve 1,000 random logs
```

**DTI bloom filters (Chapter 4.3)**

```python
import dti_bloom_filter as dti

dataset = (19860000, 19861000)
dti.Create_DTI_M11_BF_from_Scraped_data(*dataset)                       # DTI Method 3.1
dti.Log_Retrieval_Random_TopicBased_Bloom_Brute_DTI_plot(1000, dataset, 11)
```

**Compressed bloom filters (Chapter 4.4)**

```python
import compressed_bloom_filter as cbf

dataset = (19860000, 19861000)
cbf.Create_compressed_bf_dataset_M1(dataset)
cbf.Log_Retrieval_Random_TopicBased_Bloom_Brute_CompBF_plot(1000, dataset)

cbf.Create_dynamic_compressed_bf_dataset(dataset)                       # dynamically compressed (slow: tunes every block)
cbf.Log_Retrieval_Random_TopicBased_Bloom_Brute_DCBF_plot(1000, dataset)
```

`example.py` runs every experiment on a small dataset (blocks 19850000–19850100).

#### Thesis method → code

| Thesis | Create function | Method number in the test function |
|---|---|---|
| Group bloom filter Method 1–4 | `Create_Group_BF_from_Scraped_data_4G_Method1` … `Method4` | `1` … `4` |
| DTI Method 1.1 / 1.2 / 1.3 / 1.4 | `Create_DTI_M1` / `M2` / `M3` / `M8_BF_from_Scraped_data` | `1` / `2` / `3` / `8` |
| DTI Method 2.1 / 2.2 | `Create_DTI_M6` / `M7_BF_from_Scraped_data` | `6` / `7` |
| DTI Method 3.1 / 3.2 / 3.3 | `Create_DTI_M11` / `M12` / `M13_BF_from_Scraped_data` | `11` / `12` / `13` |
| Compressed DTI bloom filter | `Create_DTI_M14_BF_from_Scraped_data` | `14` |

DTI methods 4, 5, 9 and 10 are additional variants in the code that are not described in the thesis.

### Fake-data test

`fake_data_functions.py` compares bloom filter and brute-force retrieval on randomly generated
blockchains of different sizes and plots the result as a heatmap. See `performance_test_examples.py`.

## Settings

`config.py` reads two environment variables:

| Variable | Default | Used for |
|---|---|---|
| `THESIS_DATA_PATH` | `data/` in the repo | where datasets, results and plots are stored |
| `INFURA_KEY` | empty | scraping and the online tests |

The folders the experiments need are created automatically.

## Built with

Python · [web3.py](https://web3py.readthedocs.io/) · [Infura](https://www.infura.io/) ·
[eth-bloom](https://github.com/ethereum/eth-bloom) · PyCryptodome (Keccak-256) ·
[arithmetic-compressor](https://pypi.org/project/arithmetic-compressor/) · NumPy · Matplotlib
