"""Restore the exact witness files. Leave unrelated or changed local data alone."""
from hashlib import sha256
from pathlib import Path
from io import BytesIO
import tarfile

root = Path(__file__).resolve().parent
data = root / "data"
manifest = dict()
for line in (data / "SHA256SUMS").read_text().splitlines():
    digest, name = line.split()
    manifest[name] = digest
names = ("d3.bin", "d4.bin", "d5.bin", "tiles.bin")
packed = b"".join((data / f"certificates.tar.xz.{i:02d}").read_bytes() for i in range(9))
with tarfile.open(fileobj=BytesIO(packed), mode="r:xz") as archive:
    for name in names:
        content = archive.extractfile(name).read()
        if sha256(content).hexdigest() != manifest[name]:
            raise ValueError(f"Digest mismatch for {name}")
        path = root / name
        if path.exists():
            if path.read_bytes() != content:
                raise FileExistsError(f"Local file differs, refusing to overwrite {name}")
        else:
            with path.open("xb") as dest:
                dest.write(content)
        print(f"{name}  {len(content):,} bytes  OK")
