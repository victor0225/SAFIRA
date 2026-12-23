#!/usr/bin/env python3
"""Standalone Tkinter GUI for the SAFIRA Raspberry Pi audio monitor."""

import argparse
import math
import time
import tkinter as tk
from collections import deque


WINDOW_MS = 6000
FRAME_MS = 20
WAVEFORM_KEYS = (
    "source",
    "gun",
    "gun_processed",
    "drone",
    "drone_processed",
    "external_speech",
    "external_speech_processed",
)
COLORS = {
    "bg": "#071018",
    "panel": "#0b1822",
    "panel_alt": "#0d1d28",
    "line": "#20323e",
    "grid": "#19303b",
    "muted": "#718592",
    "text": "#eff7f7",
    "mint": "#56f0c7",
    "cyan": "#68d9ff",
    "separated": "#b5cad1",
    "danger": "#ff6577",
}


class RollingWaveformBuffer:
    def __init__(self, window_ms=WINDOW_MS):
        self.window_ms = window_ms
        self.entries = deque()

    def push(self, timestamp_ms, envelope):
        self.entries.append((timestamp_ms, envelope))

    def visible_at(self, now_ms):
        oldest = now_ms - self.window_ms
        while self.entries and self.entries[0][0] < oldest:
            self.entries.popleft()
        return [
            (now_ms - timestamp, envelope)
            for timestamp, envelope in self.entries
            if timestamp <= now_ms
        ]


def make_demo_frame(frame_index, now_ms=None):
    now_ms = time.time() * 1000 if now_ms is None else now_ms
    phase = frame_index * FRAME_MS / 1000
    gun = 0.92 if frame_index % 86 in (0, 1) else 0.05
    drone = 0.38 + 0.08 * math.sin(phase * math.tau * 0.7)
    speech = max(0.04, 0.55 * math.sin(phase * math.tau * 1.8) ** 2)

    def envelope(level, cycles, gain=1.0):
        points = []
        for index in range(8):
            amplitude = level * (0.72 + 0.28 * math.sin((phase + index / 8) * cycles))
            amplitude = max(0.01, min(0.98, amplitude * gain))
            points.append((-amplitude, amplitude))
        return points

    source = min(0.98, gun + drone * 0.45 + speech * 0.35)
    return {
        "mode": "DEMO",
        "captured_at_ms": now_ms - 84,
        "processed_at_ms": now_ms,
        "latency_ms": 84,
        "activity": {"gun": gun, "drone": drone, "external_speech": speech},
        "gain": {"gun": 0.28, "drone": 0.55, "external_speech": 1.35},
        "waveforms": {
            "source": envelope(source, 13),
            "gun": envelope(gun, 19),
            "gun_processed": envelope(gun, 19, 0.28),
            "drone": envelope(drone, 8),
            "drone_processed": envelope(drone, 8, 0.55),
            "external_speech": envelope(speech, 11),
            "external_speech_processed": envelope(speech, 11, 1.35),
        },
    }


class SafiraAudioMonitor(tk.Tk):
    """Tk window. Call push_frame(payload) from the real audio pipeline."""

    def __init__(self, demo=True, fullscreen=False):
        super().__init__()
        self.title("SAFIRA Audio Monitor")
        self.configure(bg=COLORS["bg"])
        self.geometry("1280x720")
        self.minsize(1024, 600)
        self.attributes("-fullscreen", fullscreen)
        self.bind("<Escape>", lambda _event: self.attributes("-fullscreen", False))

        self.buffers = {key: RollingWaveformBuffer() for key in WAVEFORM_KEYS}
        self.canvases = {}
        self.activity_vars = {name: tk.StringVar(value="0%") for name in ("gun", "drone", "external_speech")}
        self.gain_vars = {name: tk.StringVar(value="×1.00") for name in ("gun", "drone", "external_speech")}
        self.status_var = tk.StringVar(value="연결 대기")
        self.mode_var = tk.StringVar(value="—")
        self.latency_var = tk.StringVar(value="* 원본 대비 AI 처리 지연 — ms")
        self.clock_var = tk.StringVar(value="")
        self._demo_enabled = demo
        self._external_input = False
        self._demo_index = 0

        self._build_ui()
        self.after(20, self._tick_demo)
        self.after(33, self._render)

    def _build_ui(self):
        header = tk.Frame(self, bg=COLORS["bg"], height=72)
        header.pack(fill="x", padx=26)
        header.pack_propagate(False)

        mark = tk.Label(header, text="▮▮▮", bg="#0c212a", fg=COLORS["mint"], font=("Arial", 15, "bold"), padx=12, pady=11)
        mark.pack(side="left", pady=12)
        brand = tk.Frame(header, bg=COLORS["bg"])
        brand.pack(side="left", padx=12)
        tk.Label(brand, text="S A F I R A", bg=COLORS["bg"], fg=COLORS["mint"], font=("Arial", 8, "bold")).pack(anchor="w")
        tk.Label(brand, text="AI AUDIO MONITOR", bg=COLORS["bg"], fg=COLORS["text"], font=("Arial", 16, "bold")).pack(anchor="w")

        mode = tk.Label(header, textvariable=self.mode_var, bg=COLORS["bg"], fg=COLORS["cyan"], font=("Arial", 9, "bold"), bd=1, relief="solid", padx=10, pady=6)
        mode.pack(side="right", pady=20)
        tk.Label(header, textvariable=self.status_var, bg=COLORS["bg"], fg=COLORS["text"], font=("Arial", 10, "bold")).pack(side="right", padx=12)

        separator = tk.Frame(self, bg=COLORS["line"], height=1)
        separator.pack(fill="x", padx=26)

        body = tk.Frame(self, bg=COLORS["bg"])
        body.pack(fill="both", expand=True, padx=26, pady=16)
        body.grid_rowconfigure(0, weight=1)
        body.grid_columnconfigure(0, weight=42)
        body.grid_columnconfigure(1, weight=5)
        body.grid_columnconfigure(2, weight=53)

        self._build_source(body).grid(row=0, column=0, sticky="nsew")
        self._build_flow(body).grid(row=0, column=1, sticky="nsew")
        self._build_outputs(body).grid(row=0, column=2, sticky="nsew")

        footer = tk.Frame(self, bg=COLORS["bg"], height=38)
        footer.pack(fill="x", padx=26)
        footer.pack_propagate(False)
        tk.Label(footer, text="LOCAL PROCESSING", bg=COLORS["bg"], fg=COLORS["mint"], font=("Arial", 8, "bold")).pack(side="left")
        tk.Label(footer, text="새 파형은 왼쪽에서 시작해 6초 동안 오른쪽으로 이동합니다.", bg=COLORS["bg"], fg=COLORS["muted"], font=("Arial", 8)).pack(side="left", expand=True)
        tk.Label(footer, textvariable=self.clock_var, bg=COLORS["bg"], fg=COLORS["text"], font=("Courier", 9)).pack(side="right")

    def _panel(self, parent):
        return tk.Frame(parent, bg=COLORS["panel"], highlightthickness=1, highlightbackground=COLORS["line"])

    def _build_source(self, parent):
        panel = self._panel(parent)
        panel.grid_rowconfigure(2, weight=1)
        panel.grid_columnconfigure(0, weight=1)
        tk.Label(panel, text="01 · INPUT", bg=COLORS["panel"], fg=COLORS["mint"], font=("Arial", 8, "bold")).grid(row=0, column=0, sticky="w", padx=24, pady=(24, 4))
        heading = tk.Frame(panel, bg=COLORS["panel"])
        heading.grid(row=1, column=0, sticky="ew", padx=24, pady=(0, 18))
        tk.Label(heading, text="원본 혼합음", bg=COLORS["panel"], fg=COLORS["text"], font=("Arial", 24, "bold")).pack(side="left")
        tk.Label(heading, text="총 · 드론 · 말소리 · 환경음", bg=COLORS["panel"], fg=COLORS["muted"], font=("Arial", 8)).pack(side="right", anchor="s")
        self.canvases["source"] = self._wave_canvas(panel, COLORS["panel"])
        self.canvases["source"].grid(row=2, column=0, sticky="nsew", padx=24)
        meta = tk.Frame(panel, bg=COLORS["panel"])
        meta.grid(row=3, column=0, sticky="ew", padx=24, pady=18)
        for text in ("16 kHz  PCM16", "20 ms  frame", "6 sec  rolling"):
            tk.Label(meta, text=text, bg=COLORS["panel"], fg=COLORS["muted"], font=("Courier", 8, "bold")).pack(side="left", expand=True)
        return panel

    def _build_flow(self, parent):
        frame = tk.Frame(parent, bg=COLORS["bg"])
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)
        tk.Label(frame, text="AI  →", bg=COLORS["bg"], fg=COLORS["mint"], font=("Courier", 10, "bold")).grid(row=0, column=0)
        return frame

    def _build_outputs(self, parent):
        outer = tk.Frame(parent, bg=COLORS["bg"])
        outer.grid_columnconfigure(0, weight=1)
        outer.grid_rowconfigure(1, weight=1)
        outer.grid_rowconfigure(2, weight=1)
        outer.grid_rowconfigure(3, weight=1)

        columns = tk.Frame(outer, bg=COLORS["bg"])
        columns.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        columns.grid_columnconfigure(0, minsize=94)
        columns.grid_columnconfigure(1, weight=1)
        columns.grid_columnconfigure(2, weight=1)
        tk.Label(columns, text="분리", bg=COLORS["bg"], fg=COLORS["muted"], font=("Arial", 8)).grid(row=0, column=1)
        tk.Label(columns, text="증폭 / 감쇄", bg=COLORS["bg"], fg=COLORS["muted"], font=("Arial", 8)).grid(row=0, column=2)

        rows = (
            ("01", "총소리", "gun"),
            ("02", "드론", "drone"),
            ("03", "말소리", "external_speech"),
        )
        for row_index, (number, label, key) in enumerate(rows, start=1):
            self._build_stem_row(outer, number, label, key).grid(row=row_index, column=0, sticky="nsew", pady=5)

        tk.Label(outer, textvariable=self.latency_var, bg=COLORS["bg"], fg=COLORS["muted"], font=("Courier", 8)).grid(row=4, column=0, sticky="e", pady=(4, 0))
        return outer

    def _build_stem_row(self, parent, number, label, key):
        panel = self._panel(parent)
        panel.grid_rowconfigure(0, weight=1)
        panel.grid_columnconfigure(0, minsize=94)
        panel.grid_columnconfigure(1, weight=1)
        panel.grid_columnconfigure(2, weight=1)
        label_frame = tk.Frame(panel, bg=COLORS["panel"])
        label_frame.grid(row=0, column=0, sticky="nsew", padx=14, pady=14)
        tk.Label(label_frame, text=number, bg=COLORS["panel"], fg=COLORS["mint"], font=("Courier", 8, "bold")).pack(anchor="w")
        tk.Label(label_frame, text=label, bg=COLORS["panel"], fg=COLORS["text"], font=("Arial", 13, "bold")).pack(anchor="w", pady=(8, 4))
        tk.Label(label_frame, textvariable=self.activity_vars[key], bg=COLORS["panel"], fg=COLORS["muted"], font=("Courier", 8)).pack(anchor="w")

        self.canvases[key] = self._wave_canvas(panel, COLORS["panel"])
        self.canvases[key].grid(row=0, column=1, sticky="nsew")
        processed_frame = tk.Frame(panel, bg=COLORS["panel_alt"], highlightthickness=1, highlightbackground=COLORS["line"])
        processed_frame.grid(row=0, column=2, sticky="nsew")
        processed_frame.grid_rowconfigure(0, weight=1)
        processed_frame.grid_columnconfigure(0, weight=1)
        processed_key = f"{key}_processed"
        self.canvases[processed_key] = self._wave_canvas(processed_frame, COLORS["panel_alt"])
        self.canvases[processed_key].grid(row=0, column=0, sticky="nsew")
        tk.Label(processed_frame, textvariable=self.gain_vars[key], bg=COLORS["panel_alt"], fg=COLORS["mint"], font=("Courier", 8, "bold")).place(relx=0.98, y=7, anchor="ne")
        return panel

    @staticmethod
    def _wave_canvas(parent, background):
        return tk.Canvas(parent, bg=background, highlightthickness=0, bd=0)

    def push_frame(self, payload):
        """Thread-safe entry point for the teammate's real-time pipeline."""
        self._external_input = True
        self.after(0, self._apply_frame, payload)

    def set_input_lost(self):
        self.after(0, self._set_status, "INPUT LOST", "INPUT LOST")

    def _apply_frame(self, frame):
        captured = frame["captured_at_ms"]
        processed = frame["processed_at_ms"]
        self.buffers["source"].push(captured, frame["waveforms"]["source"])
        for key in WAVEFORM_KEYS[1:]:
            self.buffers[key].push(processed, frame["waveforms"][key])
        for key in ("gun", "drone", "external_speech"):
            self.activity_vars[key].set(f"{round(frame['activity'].get(key, 0) * 100)}%")
            self.gain_vars[key].set(f"×{frame['gain'].get(key, 0):.2f}")
        latency = frame.get("latency_ms", processed - captured)
        self.latency_var.set(f"* 원본 대비 AI 처리 지연 +{round(latency)} ms")
        mode = frame.get("mode", "LIVE")
        self._set_status("실시간 입력" if mode == "LIVE" else "예시 파형", mode)

    def _set_status(self, label, mode):
        self.status_var.set(label)
        self.mode_var.set(mode)

    def _tick_demo(self):
        if self._demo_enabled and not self._external_input:
            self._apply_frame(make_demo_frame(self._demo_index))
            self._demo_index += 1
        self.after(FRAME_MS, self._tick_demo)

    def _render(self):
        now_ms = time.time() * 1000
        self.clock_var.set(time.strftime("%H:%M:%S"))
        for key, canvas in self.canvases.items():
            self._draw_waveform(canvas, key, now_ms)
        self.after(33, self._render)

    def _draw_waveform(self, canvas, key, now_ms):
        width = max(2, canvas.winfo_width())
        height = max(2, canvas.winfo_height())
        canvas.delete("all")
        for fraction in (0.2, 0.4, 0.6, 0.8):
            x = width * fraction
            canvas.create_line(x, 0, x, height, fill=COLORS["grid"])
        for fraction in (0.25, 0.5, 0.75):
            y = height * fraction
            canvas.create_line(0, y, width, y, fill=COLORS["grid"])
        canvas.create_text(7, height - 6, text="0", fill=COLORS["muted"], anchor="sw", font=("Courier", 7))
        canvas.create_text(width - 7, height - 6, text="6s", fill=COLORS["muted"], anchor="se", font=("Courier", 7))

        color = COLORS["cyan"] if key == "source" else COLORS["mint"] if key.endswith("_processed") else COLORS["separated"]
        center_y = height / 2
        usable_height = height * 0.72
        frame_width = max(2, width * FRAME_MS / WINDOW_MS)
        for age_ms, envelope in self.buffers[key].visible_at(now_ms):
            base_x = age_ms / WINDOW_MS * width
            for index, (minimum, maximum) in enumerate(envelope):
                x = base_x + index / max(1, len(envelope)) * frame_width
                canvas.create_line(
                    x,
                    center_y - maximum * usable_height / 2,
                    x,
                    center_y - minimum * usable_height / 2,
                    fill=color,
                    width=1,
                )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fullscreen", action="store_true", help="모니터 전체 화면으로 시작")
    parser.add_argument("--no-demo", action="store_true", help="예시 파형 없이 빈 GUI로 시작")
    args = parser.parse_args(argv)
    app = SafiraAudioMonitor(demo=not args.no_demo, fullscreen=args.fullscreen)
    app.mainloop()


if __name__ == "__main__":
    main()
