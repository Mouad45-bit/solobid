"""Download the TED notices used by SoloBid and keep only France (US-01-02).

Usage, from the project root:
    python scripts/fetch_ted_data.py

The archives go to data/raw/ and the filtered files to data/france/.
Only the Python standard library is needed.
"""

import csv
import io
import shutil
import urllib.request
import zipfile
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
RAW = DATA / "raw"
FRANCE = DATA / "france"

STORE = "https://data.europa.eu/api/hub/store/data"
CODEBOOK_URL = "https://data.europa.eu/data-management/store/file/01M6JY0J9Z04X8DWQS2XVES9YX/download/"

# Output file -> official archive.
# cfc = contract notices (calls for competition), can = contract award notices.
# Contract notices also cover the previous year: a contract awarded in 2022
# may have been announced in 2021.
SOURCES = {
    "fr_cfc_2021.csv": "ted-contract-notices-2021.zip",
    "fr_cfc_2022.csv": "ted-contract-notices-2022.zip",
    "fr_can_2022.csv": "ted-contract-award-notices-2022.zip",
}


def download(url, target):
    """Download a file once. A partial download never gets the final name."""
    if target.exists():
        print(f"{target.name}: already downloaded")
        return
    partial = target.with_name(target.name + ".part")
    with urllib.request.urlopen(url, timeout=120) as response, open(partial, "wb") as file:
        shutil.copyfileobj(response, file)
    partial.replace(target)
    print(f"{target.name}: {target.stat().st_size / 1e6:.1f} MB")


def keep_france(archive, target):
    """Copy the header and the French rows, leaving every value unchanged."""
    total = kept = 0
    with zipfile.ZipFile(archive) as zipped:
        members = [name for name in zipped.namelist() if name.lower().endswith(".csv")]
        if len(members) != 1:
            raise ValueError(f"{archive.name}: expected one CSV file, found {members}")
        with (
            zipped.open(members[0]) as binary,
            io.TextIOWrapper(binary, encoding="utf-8-sig", newline="") as source,
            open(target, "w", encoding="utf-8", newline="") as output,
        ):
            reader = csv.reader(source)
            writer = csv.writer(output, lineterminator="\n")
            header = next(reader)
            country = header.index("ISO_COUNTRY_CODE")
            writer.writerow(header)
            for row in reader:
                if len(row) != len(header):
                    raise ValueError(f"{archive.name}: malformed row near line {reader.line_num}")
                total += 1
                if row[country] == "FR":
                    writer.writerow(row)
                    kept += 1
    print(f"{target.name}: {kept:,} French rows out of {total:,}")


def main():
    csv.field_size_limit(10_000_000)  # some text fields are very long
    RAW.mkdir(parents=True, exist_ok=True)
    FRANCE.mkdir(parents=True, exist_ok=True)

    download(CODEBOOK_URL, FRANCE / "ted_codebook.pdf")
    for output, archive in SOURCES.items():
        download(f"{STORE}/{archive}", RAW / archive)
        keep_france(RAW / archive, FRANCE / output)


if __name__ == "__main__":
    main()
