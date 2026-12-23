import argparse
import math
import struct
import sys
import time
import wave
from contextlib import ExitStack
from pathlib import Path


MIC_MAGIC = b"M3C0"
SPK_MAGIC = b"SPK0"
DBG_MAGIC = b"DBG0"
SAMPLE_RATE = 16000
FRAME_SAMPLES = 320
INPUT_CHANNELS = 3
HEADER = struct.Struct("<4sHH")
DBG_PAYLOAD = struct.Struct("<IIIIII")
MIC_PAYLOAD_BYTES = FRAME_SAMPLES * INPUT_CHANNELS * 2
MIC_PACKET_BYTES = HEADER.size + MIC_PAYLOAD_BYTES
CHANNEL_NAMES = ("ambient_left", "ambient_right", "voice")


def clamp16(value):
    return max(-32768, min(32767, int(value)))


def rms_and_peak(samples):
    if not samples:
        return 0, 0
    total = sum(sample * sample for sample in samples)
    return int(math.sqrt(total / len(samples))), max(abs(sample) for sample in samples)


def unpack_channels(payload):
    samples = struct.unpack("<" + ("h" * FRAME_SAMPLES * INPUT_CHANNELS), payload)
    channels = [[], [], []]
    for i in range(FRAME_SAMPLES):
        base = i * INPUT_CHANNELS
        channels[0].append(samples[base])
        channels[1].append(samples[base + 1])
        channels[2].append(samples[base + 2])
    return channels


def make_speaker_payload(channels, source, volume):
    volume = max(0.0, min(1.0, volume))
    mixed = []
    for i in range(FRAME_SAMPLES):
        left = channels[0][i]
        right = channels[1][i]
        voice = channels[2][i]
        if source == "left":
            value = left
        elif source == "right":
            value = right
        elif source == "ambient":
            value = (left + right) // 2
        elif source == "voice":
            value = voice
        else:
            value = (left + right + voice) // 3
        mixed.append(clamp16(value * volume))
    return struct.pack("<" + ("h" * FRAME_SAMPLES), *mixed)


def create_ai_fallback_pipeline():
    ai_stem_root = Path(__file__).resolve().parents[4] / "AI stem"
    if str(ai_stem_root) not in sys.path:
        sys.path.insert(0, str(ai_stem_root))
    try:
        from safira_audio_ai.pipeline import StreamAudioPipeline
    except ModuleNotFoundError as error:
        raise RuntimeError("AI stem dependencies are missing; install AI stem/requirements.txt") from error
    return StreamAudioPipeline(sample_rate=SAMPLE_RATE, frame_samples=FRAME_SAMPLES)


def create_ai_model_pipeline(checkpoint_path):
    ai_stem_root = Path(__file__).resolve().parents[4] / "AI stem"
    if str(ai_stem_root) not in sys.path:
        sys.path.insert(0, str(ai_stem_root))
    try:
        from safira_audio_ai.pipeline import StreamAudioPipeline
    except ModuleNotFoundError as error:
        raise RuntimeError("AI stem dependencies are missing; install AI stem/requirements.txt") from error
    return StreamAudioPipeline.from_checkpoint(checkpoint_path, sample_rate=SAMPLE_RATE, frame_samples=FRAME_SAMPLES)


class MicPacketReader:
    def __init__(self):
        self.buffer = bytearray()
        self.bad_headers = 0
        self.resync_bytes = 0
        self.debug_packets = 0
        self.last_debug = None

    def feed(self, chunk):
        self.buffer.extend(chunk)

    def pop_packet(self):
        while True:
            mic_at = self.buffer.find(MIC_MAGIC)
            dbg_at = self.buffer.find(DBG_MAGIC)
            candidates = [(idx, magic) for idx, magic in ((mic_at, MIC_MAGIC), (dbg_at, DBG_MAGIC)) if idx >= 0]
            magic_at, magic = min(candidates, default=(-1, b""), key=lambda item: item[0])
            if magic_at < 0:
                keep = max(len(MIC_MAGIC), len(DBG_MAGIC)) - 1
                if len(self.buffer) > keep:
                    self.resync_bytes += len(self.buffer) - keep
                    del self.buffer[:-keep]
                return None

            if magic_at > 0:
                self.resync_bytes += magic_at
                del self.buffer[:magic_at]

            if len(self.buffer) < HEADER.size:
                return None

            packet_magic, sequence, samples = HEADER.unpack(bytes(self.buffer[:HEADER.size]))
            if packet_magic == DBG_MAGIC:
                if samples != DBG_PAYLOAD.size:
                    self.bad_headers += 1
                    del self.buffer[0]
                    continue
                packet_bytes = HEADER.size + DBG_PAYLOAD.size
                if len(self.buffer) < packet_bytes:
                    return None
                values = DBG_PAYLOAD.unpack(bytes(self.buffer[HEADER.size:packet_bytes]))
                self.last_debug = {
                    "seq": sequence,
                    "uptime_ms": values[0],
                    "mic_frames": values[1],
                    "speaker_packets": values[2],
                    "speaker_frames": values[3],
                    "voice_frames": values[4],
                    "free_heap": values[5],
                }
                self.debug_packets += 1
                del self.buffer[:packet_bytes]
                continue

            if samples != FRAME_SAMPLES:
                self.bad_headers += 1
                del self.buffer[0]
                continue

            if len(self.buffer) < MIC_PACKET_BYTES:
                return None

            payload = bytes(self.buffer[HEADER.size:MIC_PACKET_BYTES])
            del self.buffer[:MIC_PACKET_BYTES]
            return sequence, payload

    def read_packet(self, port):
        while True:
            packet = self.pop_packet()
            if packet is not None:
                return packet
            chunk = port.read(max(1, port.in_waiting or 1))
            if not chunk:
                raise TimeoutError(
                    "timed out waiting for M3C0; "
                    f"pending={len(self.buffer)}B debug={self.last_debug}"
                )
            self.feed(chunk)


def send_start(port, command):
    start_line = (command + "\n").encode("ascii")
    deadline = time.time() + 8
    last_start = 0
    while time.time() < deadline:
        if time.time() - last_start >= 1:
            port.write(start_line)
            last_start = time.time()
        line = port.readline().decode("ascii", errors="ignore").strip()
        if line:
            print(line)
        if line == "STARTED":
            return
    raise TimeoutError("ESP32 STARTED message not received")


def write_speaker_packet(port, sequence, payload):
    port.write(HEADER.pack(SPK_MAGIC, sequence & 0xFFFF, FRAME_SAMPLES) + payload)


def open_wavs(stack, prefix):
    wavs = []
    if not prefix:
        return wavs
    base = prefix[:-4] if prefix.lower().endswith(".wav") else prefix
    for name in CHANNEL_NAMES:
        wav = stack.enter_context(wave.open(f"{base}_{name}.wav", "wb"))
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)
        wavs.append(wav)
    return wavs


def write_wavs(wavs, channels):
    for wav, samples in zip(wavs, channels):
        wav.writeframes(struct.pack("<" + ("h" * len(samples)), *samples))


def print_levels(frame_count, started_at, reader, totals):
    audio_seconds = frame_count * FRAME_SAMPLES / SAMPLE_RATE
    wall_seconds = time.time() - started_at
    realtime = audio_seconds / wall_seconds if wall_seconds > 0 else 0.0
    parts = []
    for name, samples in zip(CHANNEL_NAMES, totals):
        rms, peak = rms_and_peak(samples)
        parts.append(f"{name}:rms={rms} peak={peak}")
        samples.clear()
    print(
        f"{audio_seconds:.1f}s audio, {wall_seconds:.1f}s wall, "
        f"realtime={realtime:.2f}x, resync={reader.bad_headers}/{reader.resync_bytes}B, "
        + " ".join(parts)
    )


def self_test():
    payload_samples = []
    for i in range(FRAME_SAMPLES):
        payload_samples.extend((i, -i, i * 2))
    payload = struct.pack("<" + ("h" * len(payload_samples)), *payload_samples)
    reader = MicPacketReader()
    reader.feed(b"noise" + HEADER.pack(MIC_MAGIC, 7, FRAME_SAMPLES) + payload)
    sequence, decoded_payload = reader.pop_packet()
    channels = unpack_channels(decoded_payload)
    speaker = make_speaker_payload(channels, "voice", 0.5)
    assert sequence == 7
    assert channels[0][10] == 10
    assert channels[1][10] == -10
    assert channels[2][10] == 20
    assert struct.unpack("<h", speaker[20:22])[0] == 10
    assert reader.resync_bytes == 5
    print("self-test ok")


def main():
    parser = argparse.ArgumentParser(description="Receive ESP32 INMP441x3 PCM16 frames on Raspberry Pi.")
    parser.add_argument("--port", default="/dev/ttyUSB0", help="Raspberry Pi serial port, often /dev/ttyUSB0 or /dev/ttyUSB1.")
    parser.add_argument("--baud", type=int, default=1000000)
    parser.add_argument("--seconds", type=float, default=0.0, help="0 means run until Ctrl+C.")
    parser.add_argument("--save-prefix", default="", help="Write 3 mono WAV files using this prefix.")
    parser.add_argument("--speaker", choices=["none", "mix", "ambient", "voice", "left", "right", "ai-fallback", "ai-model"], default="none")
    parser.add_argument("--model-checkpoint", default="", help="Required with --speaker ai-model.")
    parser.add_argument("--volume", type=float, default=0.01)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()

    if args.self_test:
        self_test()
        return

    import serial

    if args.speaker == "ai-model" and not args.model_checkpoint:
        parser.error("--model-checkpoint is required with --speaker ai-model")
    ai_pipeline = (
        create_ai_fallback_pipeline()
        if args.speaker == "ai-fallback"
        else create_ai_model_pipeline(args.model_checkpoint)
        if args.speaker == "ai-model"
        else None
    )
    start_command = "START_INMP_SPEAKER" if args.speaker != "none" else "START_INMP_ONLY"
    target_frames = None
    if args.seconds > 0:
        target_frames = max(1, round(args.seconds * SAMPLE_RATE / FRAME_SAMPLES))

    reader = MicPacketReader()
    totals = [[], [], []]
    frame_count = 0
    started_at = time.time()
    last_print = time.time()

    with ExitStack() as stack:
        wavs = open_wavs(stack, args.save_prefix)
        with serial.Serial(args.port, args.baud, timeout=1, write_timeout=1) as port:
            port.reset_input_buffer()
            port.reset_output_buffer()
            send_start(port, start_command)
            try:
                while target_frames is None or frame_count < target_frames:
                    sequence, payload = reader.read_packet(port)
                    channels = unpack_channels(payload)
                    if wavs:
                        write_wavs(wavs, channels)
                    for total, samples in zip(totals, channels):
                        total.extend(samples)
                    if args.speaker != "none":
                        speaker_payload = (
                            ai_pipeline.process_pcm16(channels).headset_pcm16
                            if ai_pipeline is not None
                            else make_speaker_payload(channels, args.speaker, args.volume)
                        )
                        write_speaker_packet(port, sequence, speaker_payload)
                    frame_count += 1
                    if time.time() - last_print >= 1:
                        print_levels(frame_count, started_at, reader, totals)
                        last_print = time.time()
            except KeyboardInterrupt:
                print("\nstopped")

    if any(totals):
        print_levels(frame_count, started_at, reader, totals)


if __name__ == "__main__":
    main()
