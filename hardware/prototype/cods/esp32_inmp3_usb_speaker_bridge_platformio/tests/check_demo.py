"""Compare actual C++ DSP with Python and validate fragmented M3C0 packets."""
import importlib.util
from pathlib import Path
import random
import struct
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("loopback", root / "tools/voice_loopback.py")
loopback = importlib.util.module_from_spec(spec)
spec.loader.exec_module(loopback)
rng = random.Random(16)
samples = [(-32768, -32768, -32768), (32767, 32767, 32767), (-1, 0, 0), (0, 0, 0)]
samples += [tuple(rng.randint(-32768, 32767) for _ in range(3)) for _ in range(3196)]
expected = []
lowpass = loopback.LowPassFilter(2400)
reader = loopback.MicPacketReader()
for frame in range(10):
    triples = samples[frame * 320:(frame + 1) * 320]
    payload = struct.pack("<960h", *(value for triple in triples for value in triple))
    output = lowpass.apply(loopback.scale_pcm16(loopback.mix_input_channels(payload, "mix"), 0.01))
    expected.extend(struct.unpack("<320h", output))
    packet = struct.pack("<4sHH", b"M3C0", frame, 320) + payload
    assert len(packet) == 1928
    for offset in range(0, len(packet), 17):
        reader.buffer.extend(packet[offset:offset + 17])
        result = reader._pop_packet()
        if offset + 17 < len(packet):
            assert result is None
        else:
            assert result == (frame, payload)
with tempfile.TemporaryDirectory() as directory:
    executable = str(Path(directory) / "mix_check.exe")
    subprocess.run(["g++", "-std=c++11", "-Wall", "-Wextra", str(root / "tests/mix_native.cpp"), "-o", executable], check=True)
    result = subprocess.run([executable], input="".join(f"{a} {b} {c}\n" for a, b, c in samples), text=True, capture_output=True, check=True)
    actual = [int(value) for value in result.stdout.split()]
    assert actual == expected, "C++ mix differs from Python"
print("PASS: 3200 C++ samples match Python; 10 fragmented 1928-byte M3C0 packets decode correctly.")
