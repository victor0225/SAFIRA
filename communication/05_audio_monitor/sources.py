"""The demo contract is explicitly 16 kHz / PCM16 / mono."""
import wave
import time


class PreparedSource:
    """Keep the WAV intact during AI calibration and its one-second context fill."""
    def __init__(self, source, ready, clock=time.monotonic):
        self.source, self.ready, self.clock = source, ready, clock
        self.began = None

    @property
    def eof(self):
        return self.source.eof

    def read_frame(self):
        if self.began is None:
            if not self.ready():
                return bytes(640)
            self.began = self.clock()
        if self.clock() - self.began < 1.0:
            return bytes(640)
        return self.source.read_frame()

    def close(self):
        self.source.close()


class WavSource:
    def __init__(self, path):
        self.reader = wave.open(str(path), 'rb')
        w = self.reader
        if (w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getcomptype()) != (1, 2, 16000, 'NONE'):
            w.close()
            raise ValueError('WAV는 16000 Hz / PCM16 / mono 형식이어야 합니다.')
        if not w.getnframes():
            w.close()
            raise ValueError('빈 WAV 파일입니다.')
        self.seconds = w.getnframes()/16000
        self.eof = False

    def read_frame(self):
        data = self.reader.readframes(320)
        self.eof = self.reader.tell() >= self.reader.getnframes()
        return data + bytes(640-len(data))

    def close(self):
        self.reader.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
