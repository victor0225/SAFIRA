import argparse
import struct
import time
import wave


MIC_MAGIC = b"MIC0"
SPK_MAGIC = b"SPK0"
SAMPLE_RATE = 8000
FRAME_SAMPLES = 80
HEADER = struct.Struct("<4sHH")
PACKET_BYTES = HEADER.size + (FRAME_SAMPLES * 2)


def start_bridge(port):
    deadline = time.time() + 8
    last_start = 0
    while time.time() < deadline:
        if time.time() - last_start >= 1:
            port.write(b"START\n")
            last_start = time.time()
        line = port.readline().decode("ascii", errors="ignore").strip()
        if line:
            print(line)
        if line == "STARTED":
            return
    raise TimeoutError("ESP32 STARTED message not received")


def read_mic_packet(port):
    magic_pos = 0
    while True:
        byte = port.read(1)
        if not byte:
            raise TimeoutError("timed out while waiting for MIC0 packet")
        if byte[0] == MIC_MAGIC[magic_pos]:
            magic_pos += 1
            if magic_pos == len(MIC_MAGIC):
                break
        else:
            magic_pos = 1 if byte == MIC_MAGIC[:1] else 0

    header_tail = port.read(4)
    if len(header_tail) != 4:
        raise TimeoutError("incomplete MIC0 header")
    _, sequence, samples = HEADER.unpack(MIC_MAGIC + header_tail)
    if samples != FRAME_SAMPLES:
        raise ValueError(f"unexpected MIC sample count: {samples}")

    payload = port.read(samples * 2)
    if len(payload) != samples * 2:
        raise TimeoutError("incomplete MIC payload")
    return sequence, payload


def write_speaker_packet(port, sequence, payload):
    port.write(HEADER.pack(SPK_MAGIC, sequence & 0xFFFF, FRAME_SAMPLES))
    port.write(payload)


def main():
    import serial

    parser = argparse.ArgumentParser(description="Echo ESP32 voice mic packets back to PCM5102A/PAM8403 speaker output.")
    parser.add_argument("--port", default="COM3")
    parser.add_argument("--seconds", type=float, default=20.0)
    parser.add_argument("--save", default="")
    args = parser.parse_args()

    frames = []
    with serial.Serial(args.port, 921600, timeout=1, write_timeout=1) as port:
        port.reset_input_buffer()
        port.reset_output_buffer()
        start_bridge(port)

        end_at = time.time() + args.seconds
        frame_count = 0
        last_print = time.time()
        while time.time() < end_at:
            sequence, payload = read_mic_packet(port)
            write_speaker_packet(port, sequence, payload)
            if args.save:
                frames.append(payload)
            frame_count += 1
            if time.time() - last_print >= 1:
                print(f"looped {frame_count * FRAME_SAMPLES / SAMPLE_RATE:.1f}/{args.seconds:.1f} sec")
                last_print = time.time()

    if args.save:
        with wave.open(args.save, "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(SAMPLE_RATE)
            wav.writeframes(b"".join(frames))
        print(args.save)


if __name__ == "__main__":
    main()
