"""Verify the four Shannon GeoTIFFs or reassemble the fine grid. Python 3.9+."""
import argparse
import hashlib
import json
from pathlib import Path
from tempfile import NamedTemporaryFile

HERE = Path(__file__).resolve().parent


def stream(source, output=None, whole=None):
    digest = hashlib.sha256()
    with source.open("rb") as f:
        for chunk in iter(lambda: f.read(2**20), b""):
            digest.update(chunk)
            if whole is not None:
                whole.update(chunk)
            if output is not None:
                output.write(chunk)
    return digest.hexdigest()


def assemble(manifest, output=None):
    whole = hashlib.sha256()
    total = 0
    for i, record in enumerate(manifest["parts"]):
        name = f"fine/Shannon_0p01.tif.part{i:02d}"
        path = HERE / name
        if record["path"] != name or path.stat().st_size != record["bytes"]:
            raise ValueError(f"Check file order and length for {name}")
        if stream(path, output, whole) != record["sha256"]:
            raise ValueError(f"Incorrect part checksum for {name}")
        total += record["bytes"]
    if total != manifest["bytes"] or whole.hexdigest() != manifest["sha256"]:
        raise ValueError("Reconstructed file does not match the fine raster")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--verify-only", action="store_true")
    mode.add_argument("--output", type=Path, help="Directory for Shannon_0p01.tif")
    args = parser.parse_args()
    fine = "Shannon_0p01.tif"
    files = ("Shannon_direct_0p1.tif", "Shannon_area_mean_0p1.tif",
             "Shannon_area_support_0p1.tif")
    manifest = json.loads((HERE / "fine.json").read_text(encoding="utf-8"))
    digest = {name: h for h, name in (line.split() for line in
              (HERE / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines())}
    if manifest["name"] != fine or digest[fine] != manifest["sha256"]:
        raise ValueError("Inconsistent fine-grid checksum or filename")
    if args.verify_only:
        for name in files:
            if stream(HERE / name) != digest[name]:
                raise ValueError(f"Incorrect checksum for {name}")
        assemble(manifest)
        print("Verified the three 0.1 degree files and the complete 0.01 degree raster.")
        return
    args.output.mkdir(parents=True, exist_ok=True)
    dest = args.output / fine
    if dest.exists():
        if stream(dest) != digest[fine]:
            raise FileExistsError(f"An unrelated file already exists at {dest}")
    else:
        with NamedTemporaryFile(dir=args.output, suffix=".partial", delete=False) as out:
            tmp = Path(out.name)
            assemble(manifest, out)
        if stream(tmp) != digest[fine]:
            raise ValueError(f"Readback failed for {tmp}")
        tmp.rename(dest)
    print(f"Verified {dest}")


if __name__ == "__main__":
    main()
