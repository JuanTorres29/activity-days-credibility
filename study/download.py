"""Download the public NHANES files the study needs into data/raw: about 1 GB. Nothing is redistributed in this repository."""
import concurrent.futures
import pathlib
import time
import urllib.request

RAW = pathlib.Path("data/raw")
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; research script)"}
SURVEY = "https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public"
DEATHS = "https://ftp.cdc.gov/pub/Health_Statistics/NCHS/datalinkage/linked_mortality"
YEARS = {"C": 2003, "D": 2005, "G": 2011, "H": 2013}
ANSWERS = ["DEMO", "BMX", "SMQ", "DIQ", "HUQ", "MCQ", "PFQ"]  # who they are, weight, smoking, diabetes, own rating, diagnoses, walking


def files():
    for cycle, year in YEARS.items():
        folder = f"{SURVEY}/{year}/DataFiles"
        for name in ANSWERS:
            yield f"{name}_{cycle}.xpt", f"{folder}/{name}_{cycle}.xpt"
        sensor = f"PAXRAW_{cycle}.zip" if year < 2010 else f"PAXDAY_{cycle}.xpt"
        yield sensor, f"{folder}/{sensor}"
        yield f"MORT_{cycle}.dat", f"{DEATHS}/NHANES_{year}_{year + 1}_MORT_2019_PUBLIC.dat"


def save(name, url, tries=5):
    path, part = RAW / name, RAW / f"{name}.part"
    for attempt in range(tries):
        if path.exists():
            break
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=300) as answer, open(part, "wb") as f:
                while block := answer.read(1 << 20):
                    f.write(block)
            size = answer.headers["Content-Length"]
            if size and part.stat().st_size != int(size):
                raise OSError(f"{name} came cut short")
            part.replace(path)
        except OSError:
            if attempt == tries - 1:
                raise
            time.sleep(5 * (attempt + 1))
    return path.stat().st_size


if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        sizes = list(pool.map(lambda item: save(*item), files()))
    print(f"{len(sizes)} files, {sum(sizes) / 1e6:.0f} MB")
