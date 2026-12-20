"""Reproduce all claims from certificates using standard Python (3.10+)."""
from pathlib import Path
from subprocess import run
import sys
root=Path(__file__).resolve().parent
for file in ['verify','audit','check_tiles','query']:
    output=run([sys.executable,'-B',file+'.py'],cwd=root,check=True,capture_output=False,stdout=-1,text=True).stdout
    print(output,end='',flush=True)
    expected=(root/'expected'/(file+'.txt')).read_text()
    if output!=expected:raise RuntimeError('output mismatch for '+file)
print('All four transcripts agree.')
