import argparse
import struct
import sys
import time
import wave
from pathlib import Path

HEADER_PREFIX = "SAFIRA_PCM3_V1"
PACKET_HEADER = struct.Struct("<4sHI")
PACKET_MAGIC = b"S3P1"


def parse_header_line(line):
    line = line.strip()
    if not line.startswith(HEADER_PREFIX):
        raise ValueError(f"unexpected header: {line!r}")

    values = {}
    for part in line.split()[1:]:
        key, value = part.split("=", 1)
        values[key] = int(value)
    return values


def split_interleaved_3ch(payload):
    if len(payload) % 6 != 0:
        raise ValueError("3-channel 16-bit PCM payload length must be a multiple of 6")

    left = bytearray()
    right = bytearray()
    voice = bytearray()
    for offset in range(0, len(payload), 6):
        left.extend(payload[offset : offset + 2])
        right.extend(payload[offset + 2 : offset + 4])
        voice.extend(payload[offset + 4 : offset + 6])
    return bytes(left), bytes(right), bytes(voice)


def write_wavs(paths, sample_rate, ambient_left, ambient_right, voice):
    for name, payload in {
        "ambient_left": ambient_left,
        "ambient_right": ambient_right,
        "voice": voice,
    }.items():
        path = paths[name]
        path.parent.mkdir(parents=True, exist_ok=True)
        with wave.open(str(path), "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(sample_rate)
            wav.writeframes(payload)


def print_recording_start():
    print("START")


def print_recording_done():
    print("DONE")


def read_recording(
    serial_port,
    header_timeout_seconds=20,
    command_interval_seconds=1,
    monotonic=time.monotonic,
):
    serial_port.reset_input_buffer()

    started_at = monotonic()
    last_command_at = None
    while True:
        now = monotonic()
        if last_command_at is None or now - last_command_at >= command_interval_seconds:
            serial_port.write(b"REC\n")
            last_command_at = now

        if now - started_at > header_timeout_seconds:
            raise TimeoutError(
                "ESP32 did not start recording. Upload the three mic recorder firmware, "
                "close PlatformIO Monitor, and check the COM port."
            )

        line = serial_port.readline().decode("ascii", errors="ignore").strip()
        if line == "START":
            print_recording_start()
        if line.startswith(HEADER_PREFIX):
            header = parse_header_line(line)
            break

    expected_frames = header["frames"]
    expected_bytes_per_channel = expected_frames * 2
    channels = [bytearray(), bytearray(), bytearray()]
    last_progress_second = -1

    while len(channels[0]) < expected_bytes_per_channel:
        packet_header = serial_port.read(PACKET_HEADER.size)
        if len(packet_header) != PACKET_HEADER.size:
            raise TimeoutError("timed out while reading packet header")

        magic, samples_per_channel, _sequence = PACKET_HEADER.unpack(packet_header)
        if magic != PACKET_MAGIC:
            raise ValueError(f"bad packet magic: {magic!r}")

        payload = serial_port.read(samples_per_channel * 3 * 2)
        if len(payload) != samples_per_channel * 3 * 2:
            raise TimeoutError("timed out while reading packet payload")

        left, right, voice = split_interleaved_3ch(payload)
        channels[0].extend(left)
        channels[1].extend(right)
        channels[2].extend(voice)

        recorded_seconds = len(channels[0]) // 2 // header["sample_rate"]
        if recorded_seconds != last_progress_second:
            last_progress_second = recorded_seconds
            print(f"recorded {recorded_seconds}/{expected_frames // header['sample_rate']} sec")

    return header, [bytes(channel[:expected_bytes_per_channel]) for channel in channels]


def main():
    parser = argparse.ArgumentParser(description="Record 3 ESP32 microphone channels into 3 WAV files.")
    parser.add_argument("--port", default="COM3")
    parser.add_argument("--baud", type=int, default=921600)
    parser.add_argument("--out", default="recordings")
    args = parser.parse_args()

    try:
        import serial
    except ImportError:
        print("pyserial is required. Install it with: python -m pip install pyserial", file=sys.stderr)
        return 1

    out_dir = Path(args.out)
    paths = {
        "ambient_left": out_dir / "ambient_left.wav",
        "ambient_right": out_dir / "ambient_right.wav",
        "voice": out_dir / "voice.wav",
    }

    with serial.Serial(args.port, args.baud, timeout=5) as serial_port:
        header, channels = read_recording(serial_port)

    write_wavs(paths, header["sample_rate"], channels[0], channels[1], channels[2])
    for path in paths.values():
        print(path)
    print_recording_done()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
