import sys,pathlib
from littlefs import LittleFS
out,start,blocks=sys.argv[1],int(sys.argv[2],0),int(sys.argv[3])
fs=LittleFS(block_size=4096,block_count=blocks,prog_size=256,read_size=1,cache_size=256,lookahead_size=32)
for f in sys.argv[4:]:
    n,_,p=f.rpartition('='); p=pathlib.Path(p); b=p.read_bytes()
    with fs.open(n or p.name,'wb') as h: h.write(b+b'\0')
img=bytearray(b'\xff'*0x200000); img[start-0x10000]=0x33; img[start-0x10000+1]=0
img[start:start+len(fs.context.buffer)]=fs.context.buffer
open(out,'wb').write(img)
