"""Download the Met Office Hadley Centre Central England Temperature (HadCET) series.

Source: https://www.metoffice.gov.uk/hadobs/hadcet/data/download.html
Licence: Open Government Licence (acknowledge www.metoffice.gov.uk/hadobs).
"""
from pathlib import Path
import requests

BASE = "https://www.metoffice.gov.uk/hadobs/hadcet/data/"
FILES = [
    "meantemp_monthly_totals.txt",
    "meantemp_daily_totals.txt",
    "mintemp_daily_totals.txt",
    "maxtemp_daily_totals.txt",
]
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        r = requests.get(BASE + name, timeout=120, headers={"User-Agent": "portfolio-project (github.com/anthony07-max)"})
        r.raise_for_status()
        (RAW / name).write_bytes(r.content)
        print(f"saved {name} ({len(r.content)/1e6:.2f} MB)")


if __name__ == "__main__":
    main()
