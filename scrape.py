"""Download Ethereum logs and bloom filters from Infura and store them locally.

Usage:
    python scrape.py --start 19860000 --end 19861000 --infura-key <your-key>

The blocks from --start up to, but not including, --end are downloaded
(19860000-19861000 = 1,000 blocks). Two files are written to
<data folder>/Scrap Blockchain Database/:
    "Logs for blocks <start> to <end>"
    "Bloom filters for blocks <start> to <end>"
These are the datasets that every experiment in this repo reads.
"""
import argparse
import os
import sys


def infura_url(key: str) -> str:
    """Accept either the bare Infura key or the full endpoint URL."""
    key = key.strip()
    if key.startswith("http://") or key.startswith("https://"):
        return key
    return "https://mainnet.infura.io/v3/" + key


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Store real Ethereum blockchain data (logs and bloom filters) from Infura locally.")
    parser.add_argument("--start", type=int, required=True, help="first block to download")
    parser.add_argument("--end", type=int, required=True, help="end block (not included)")
    parser.add_argument("--infura-key", default=os.environ.get("INFURA_KEY"),
                        help="Infura API key or full endpoint URL (default: the INFURA_KEY environment variable)")
    parser.add_argument("--data-path", default=None,
                        help="folder for the datasets (default: THESIS_DATA_PATH, or ./data)")
    args = parser.parse_args()

    if args.end <= args.start:
        parser.error("--end must be larger than --start")
    if not args.infura_key:
        parser.error("give your Infura API key with --infura-key (or set INFURA_KEY)")

    # The data folder must be set before the thesis modules read config.py.
    if args.data_path:
        os.environ["THESIS_DATA_PATH"] = args.data_path

    from web3 import Web3
    import real_Ethereum_data_functions as eth

    url = infura_url(args.infura_key)

    # Check the connection first: the scraper retries failed requests forever,
    # so a wrong key would otherwise just print errors in a loop.
    try:
        latest = Web3(Web3.HTTPProvider(url)).eth.block_number
    except Exception as error:
        sys.exit("Could not connect to Infura. Check your API key and internet connection.\n(" + str(error) + ")")
    if args.end > latest + 1:
        sys.exit("--end is beyond the latest block (" + str(latest) + ").")

    eth.API_key = url
    print("Downloading blocks", args.start, "to", args.end - 1,
          "(" + str(args.end - args.start) + " blocks) into", eth.global_path + "Scrap Blockchain Database/")
    eth.Scrap_Blockchain_Data(args.start, args.end)
    print("Done.")


if __name__ == "__main__":
    main()
