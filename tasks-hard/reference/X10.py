open("decode.py", "w").write('''import json
import struct
import sys

raw = open(sys.argv[1], "rb").read()
body, total = raw[4:-2], 0
for b in body:
    total = (total * 31 + b) & 0xFFFF
if total != int.from_bytes(raw[-2:], "little"):
    print("bad checksum", file=sys.stderr)
    sys.exit(1)
at = 0


def take(n):
    global at
    at += n
    return body[at - n:at]


def varint():
    n = shift = 0
    while True:
        b = take(1)[0]
        n |= (b & 127) << shift
        shift += 7
        if b < 128:
            return n


def signed():
    n = varint()
    return n >> 1 if n % 2 == 0 else -(n >> 1) - 1


doc = {"device": varint(), "start": struct.unpack(">I", take(4))[0], "records": []}
names = [bytes(c ^ 0x5A for c in take(varint())).decode() for _ in range(varint())]
time, last = doc["start"] * 1000, {}
for _ in range(varint()):
    tag = take(1)[0]
    sensor = names[varint()]
    time += signed()
    kind = tag & 15
    if kind == 3:
        value = signed() + (last[sensor] if tag & 64 else 0)
        last[sensor] = value
    elif kind == 4:
        value = struct.unpack("<f", take(4))[0]
    elif kind == 5:
        value = names[varint()]
    else:
        value = [None, True, False][kind]
    doc["records"].append({"time_ms": time, "sensor": sensor, "value": value, "alarm": tag >= 128})
print(json.dumps(doc, ensure_ascii=False))
''')
