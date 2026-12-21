import sys,laspy,os
from pathlib import Path
f=Path(sys.argv[1]); dest=Path('lidar')/(f.stem+'.laz')
with laspy.open(f) as r:
 with laspy.open(dest,mode='w',header=r.header,do_compress=True) as w:
  for p in r.chunk_iterator(500000): w.write_points(p)
with laspy.open(dest) as r, laspy.open(f) as orig:
 assert r.header.point_count==orig.header.point_count
print(f'{dest}: {dest.stat().st_size} bytes',flush=True)
