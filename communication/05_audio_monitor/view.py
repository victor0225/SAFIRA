"""Tk display: real telemetry only, no generated demonstration waveforms."""
import json
from pathlib import Path
import queue
import socket
import time
import tkinter as tk
from tkinter import filedialog

from telemetry import History
from session import SessionController

BG, PANEL, MUTED, FG = '#191b1e', '#26282d', '#a1a6af', '#e6e8ec'


def db(value):
    return '−∞' if value is None else f'{value:.1f}'


class Monitor:
    def __init__(self, root, profile, wav, preview=False):
        self.root, self.wav = root, Path(wav)
        self.receiver = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.receiver.bind(('127.0.0.1', 0))
        self.receiver.setblocking(False)
        self.controller = SessionController(profile, self.receiver.getsockname()[1])
        self.history = History()
        self.closing = False
        root.title('SAFIRA · AI 음성 처리 모니터 — testRPI')
        root.configure(bg=BG)
        root.geometry('1240x800')
        root.minsize(1000, 650)
        top = tk.Frame(root, bg=BG)
        top.pack(fill='x', padx=16, pady=10)
        tk.Label(top, text='SAFIRA  Audio Monitor', bg=BG, fg=FG,
                 font=('sans-serif', 18, 'bold')).pack(side='left')
        for text, command in [('1  WAV 시연', lambda: self.choose('wav')),
                              ('2  실시간 통화', lambda: self.choose('live')),
                              ('정지', lambda: self.choose('stop')), ('WAV 선택', self.select_file)]:
            tk.Button(top, text=text, command=command, bg='#343840', fg=FG,
                      activebackground='#46566b', relief='flat', padx=10).pack(side='left', padx=4)
        self.status = tk.StringVar(value='준비 중 · 16 kHz / PCM16 / 20 ms · 실제 데이터 대기')
        tk.Label(root, textvariable=self.status, bg=BG, fg='#75c8ab', anchor='w').pack(fill='x', padx=18)
        self.file_label = tk.StringVar(value=str(self.wav.name))
        tk.Label(root, textvariable=self.file_label, bg=BG, fg=MUTED, anchor='w').pack(fill='x', padx=18)
        self.canvas = tk.Canvas(root, bg=BG, highlightthickness=0)
        self.canvas.pack(fill='both', expand=True, padx=12, pady=5)
        self.metrics = tk.StringVar(value='감지 점수 대기 · 음성 분류 점수는 제공되지 않습니다.')
        tk.Label(root, textvariable=self.metrics, bg=BG, fg=FG, anchor='w').pack(fill='x', padx=18)
        self.log = tk.StringVar(value='증감쇠 파형은 limiter/master 전입니다. 소리는 최종 AI 처리 후 출력됩니다.')
        tk.Label(root, textvariable=self.log, bg=BG, fg=MUTED, anchor='w', wraplength=1150).pack(fill='x', padx=18, pady=(4, 10))
        root.bind('1', lambda _: self.choose('wav'))
        root.bind('2', lambda _: self.choose('live'))
        root.protocol('WM_DELETE_WINDOW', self.close)
        if not preview:
            root.after(100, lambda: self.choose('idle'))
        root.after(67, self.tick)

    def select_file(self):
        path = filedialog.askopenfilename(title='16 kHz PCM16 mono WAV 선택', filetypes=[('WAV', '*.wav')])
        if path:
            self.wav = Path(path)
            self.file_label.set(self.wav.name)

    def choose(self, mode):
        if self.closing:
            return
        if self.controller.request(mode, self.wav):
            self.history.reset(self.controller.session)
            self.status.set('전환 중 · 기존 실행 정리 후 ' + {'idle':'무음 대기', 'wav':'WAV 시연', 'live':'실시간 통화', 'stop':'정지'}[mode])

    def close(self):
        if not self.closing:
            self.closing = True
            self.status.set('AI·통신·입출력 종료 중…')

    def tick(self):
        self.controller.poll()
        for _ in range(200):
            try:
                data, _ = self.receiver.recvfrom(65535)
                event = json.loads(data)
                if self.history.accept(event) and event['kind'] == 'eof':
                    self.controller.state.eof = True
                    self.status.set(event['message'])
            except BlockingIOError:
                break
            except (ValueError, KeyError, TypeError):
                continue
        while True:
            try:
                event, message = self.controller.events.get_nowait()
            except queue.Empty:
                break
            if event == 'running':
                message = {'idle':'무음 대기 · 1=WAV / 2=마이크', 'wav':'WAV 시연 · AI 보정/워밍업 후 파형 표시',
                           'live':'실시간 통화 · AI 보정/워밍업 후 파형 표시'}[message]
            self.status.set(('오류: ' if event == 'error' else '') + message)
        while True:
            try:
                self.log.set(self.controller.logs.get_nowait())
            except queue.Empty:
                break
        if self.closing and not self.controller.state.busy:
            if self.controller.children:
                self.controller.request('stop')
            else:
                self.receiver.close()
                self.root.destroy()
                return
        self.draw()
        self.root.after(67, self.tick)

    def panel(self, box, title, color, kind, stream, extra=''):
        c = self.canvas
        x, y, w, h = box
        c.create_rectangle(x, y, x+w, y+h, fill=PANEL, outline='#373a41')
        c.create_text(x+10, y+12, text=title, anchor='nw', fill=color, font=('sans-serif', 11, 'bold'))
        events = [e for e in self.history.streams[kind] if time.monotonic()-e['time'] <= 6 and stream in e.get('streams', {})]
        last = events[-1] if events else None
        if last:
            levels = last['streams'][stream]
            label = f"프레임 RMS {db(levels['rms'])} / Peak {db(levels['peak'])} dBFS"
            if time.monotonic()-last['time'] > 1:
                label = '갱신 없음 · ' + label
        else:
            label = '실제 데이터 대기'
        c.create_text(x+10, y+32, text=label, anchor='nw', fill=MUTED, font=('sans-serif', 8))
        if extra:
            c.create_text(x+w-8, y+12, text=extra, anchor='ne', fill=color, font=('sans-serif', 9))
        left, right, mid, scale = x+8, x+w-8, y+55+(h-70)/2, (h-70)/2
        for fraction in (-1, 0, 1):
            yy = mid+fraction*scale
            c.create_line(left, yy, right, yy, fill='#34373d')
        now = time.monotonic()
        for event in events:
            v = event['streams'][stream]
            length = len(v['lo'])
            for i, (lo, hi) in enumerate(zip(v['lo'], v['hi'])):
                stamp = event['time']-.02+(i+.5)*.02/max(1, length)
                xx = right-(now-stamp)/6*(right-left)
                if xx < left:
                    continue
                c.create_line(xx, mid-max(-1, min(1, hi))*scale,
                              xx, mid-max(-1, min(1, lo))*scale+.5, fill=color)
        c.create_text(left, y+h-5, text='−6초     공통 진폭 축 ±1.0', anchor='sw', fill=MUTED, font=('sans-serif', 8))

    def draw(self):
        c = self.canvas
        c.delete('all')
        w, h = max(980, c.winfo_width()), max(490, c.winfo_height())
        top_h = h*.73
        left_w, other_w = w*.38, (w*.62-24)/2
        row_h = (top_h-36)/3
        c.create_text(left_w+20, 2, text='AI 분리', anchor='nw', fill=FG)
        c.create_text(left_w+other_w+30, 2, text='실제 gain × 공통 감쇠 (limiter 전)', anchor='nw', fill=FG)
        self.panel((2, 22, left_w-12, top_h-24), '원본 혼합음 · 동일 AI 입력 구간', '#dce0e8', 'aligned', 'raw')
        latest = self.history.latest.get('aligned', {})
        gains = latest.get('gains', [])
        for row, (name, label, color, idx) in enumerate([('gun','총소리','#f16464',2),('drone','드론','#e9a23b',1),('speech','음성','#54a6eb',0)]):
            y = 22+row*(row_h+6)
            self.panel((left_w, y, other_w, row_h), label, color, 'aligned', name)
            extra = f"×{gains[idx]:g} · 공통 ×{latest.get('duck', 1):.2f}" if gains else ''
            self.panel((left_w+other_w+8, y, other_w, row_h), label+' 처리 후', color, 'aligned', name+'_after', extra)
        bottom_h = h-top_h-8
        for i, (kind, title, color) in enumerate([('tx','통신 송신 PCM','#62bcd0'),('rx','상대 수신 PCM','#92c986'),('output','최종 출력 PCM · 상대 혼합 포함','#ba9de0')]):
            self.panel((2+i*w/3, top_h+6, w/3-10, bottom_h), title, color, kind, kind)
        cls = self.history.latest.get('classification', {})
        scores = cls.get('classification', {}).get('scores', {})
        text = ' / '.join(f'{label} {100*scores[key]:.1f}%' for key, label in [('gunshot','총소리'),('drone','드론')] if key in scores)
        age = time.monotonic()-cls.get('time', 0)
        if age > 1 and text:
            text += ' (갱신 없음)'
        ms = latest.get('inference_ms')
        self.metrics.set((text or '분류 데이터 대기') + ' · 음성 점수 미제공' +
                         (f' · 분리 추론 {ms:.1f} ms' if ms is not None else '') +
                         f" · 표시 누락 {max((v.get('display_drops', 0) for v in self.history.latest.values()), default=0)}")
