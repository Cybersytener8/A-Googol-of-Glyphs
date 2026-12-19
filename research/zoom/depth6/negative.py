"""Run in the output directory. Mutations are applied to small private copies."""
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import run
import resource

resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
here = Path.cwd()
with TemporaryDirectory() as name:
    tmp = Path(name)
    for path in ('level4.bin', 'level5.bin'):
        (tmp/path).symlink_to(here/path)
    original = (here/'d6.bin').read_bytes()
    for case in ('duplicate', 'unsafe'):
        data = bytearray(original)
        if case == 'duplicate':
            path = tmp/"level4.bin"
            path.unlink()
            path.write_bytes(bytes([1,1])+bytes(98))
        else:
            # Exchange two entries of one 10 by 10 group. This keeps bijectivity.
            data[:4], data[1005*4:1005*4+4] = data[1005*4:1005*4+4], data[:4]
        (tmp/'d6.bin').write_bytes(data)
        result = run([here/'check'], cwd=tmp, capture_output=True)
        print(case, result.returncode, result.stderr.decode().strip()[-120:])
        assert result.returncode != 0
        assert (b'!used' if case == 'duplicate' else b'safe(') in result.stderr
        if case == "duplicate":
            path.unlink()
            path.symlink_to(here/"level4.bin")
