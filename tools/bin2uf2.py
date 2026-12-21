"""bin2uf2.py: writes a .uf2 for the RP2040 from a firmware .bin.
    python3 tools/bin2uf2.py in.bin out.uf2"""
import struct, sys
data = open(sys.argv[1], "rb").read()
addr, fam, n = 0x10000000, 0xE48BFF56, (len(data) + 255) // 256
out = bytearray()
for i in range(n):
    chunk = data[i * 256:(i + 1) * 256].ljust(256, b"\0")
    out += struct.pack("<IIIIIIII", 0x0A324655, 0x9E5D5157, 0x2000, addr + i * 256, 256, i, n, fam)
    out += chunk + b"\0" * (476 - 256) + struct.pack("<I", 0x0AB16F30)
open(sys.argv[2], "wb").write(out)
print(n, "blocks")
