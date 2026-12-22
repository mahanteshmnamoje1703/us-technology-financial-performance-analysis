"""Run the complete extraction and cleaning pipeline."""
from python.sec_downloader import download_all
from python.data_cleaning import main as clean_main

if __name__ == "__main__":
    download_all()
    clean_main()
