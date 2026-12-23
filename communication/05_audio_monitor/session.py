"""Only own child process groups; never stop an unrelated duplex session."""
import json
import os
from pathlib import Path
import queue
import socket
import subprocess
import threading
import time
import uuid

ROOT = Path(__file__).resolve().parent


class ModeState:
    def __init__(self):
        self.mode = None
        self.busy = False
        self.eof = False

    def request(self, mode):
        if mode not in ('idle', 'wav', 'live', 'stop'):
            raise ValueError('unknown mode')
        if self.busy or (mode == self.mode and not self.eof):
            return False
        self.busy, self.eof = True, False
        return True

    def finish(self, mode):
        self.mode, self.busy = mode, False


def audio_available(mode):
    result = subprocess.run(['pw-dump'], capture_output=True, text=True, timeout=5, check=True)
    nodes = [x.get('info', {}).get('props', {}) for x in json.loads(result.stdout)]
    sinks = [p for p in nodes if p.get('media.class') == 'Audio/Sink' and
             p.get('node.name') != 'auto_null' and 'Dummy' not in p.get('node.description', '')]
    sources = [p for p in nodes if p.get('media.class') == 'Audio/Source']
    if not sinks:
        raise RuntimeError('실제 스피커가 없습니다. USB 이어폰/스피커를 연결하세요.')
    if mode == 'live' and not sources:
        raise RuntimeError('마이크가 없습니다. USB 마이크를 연결하세요.')


class SessionController:
    def __init__(self, profile, port):
        self.profile = Path(profile)
        self.port = port
        self.state = ModeState()
        self.children = {}
        self.events = queue.Queue()
        self.logs = queue.Queue(maxsize=100)
        self.session = ''
        self.thread = None
        self.owned_paths = []

    def request(self, mode, wav=None):
        if not self.state.request(mode):
            return False
        self.session = uuid.uuid4().hex
        self.thread = threading.Thread(target=self._change, args=(mode, wav, self.session), daemon=True)
        self.thread.start()
        return True

    def _stop(self):
        from bootstrap import mono_directory
        mono_directory()
        from run_ai_communication import stop_process
        for name in ('ai', 'communication', 'device'):
            stop_process(self.children.get(name), interrupt=(name == 'ai'))
        self.children.clear()
        for path in self.owned_paths:
            path.unlink(missing_ok=True)
        self.owned_paths.clear()

    def _log(self, pipe):
        for line in pipe:
            try:
                self.logs.put_nowait(line.rstrip()[-500:])
            except queue.Full:
                pass
        pipe.close()

    def _change(self, mode, wav, session):
        try:
            self._stop()
            if mode == 'stop':
                self.events.put(('stopped', '정지'))
                return
            audio_available(mode)
            if mode == 'wav':
                from sources import WavSource
                with WavSource(wav):
                    pass
            from bootstrap import mono_directory
            mono = mono_directory()
            from run_mono_ai_communication import load_profile, validate_paths, build_commands, wait_for_socket
            settings = load_profile(self.profile)
            validate_paths(settings)
            config = json.loads(settings.network_config.read_text())
            # Preflight does not reserve the port; actual bind still catches races.
            for host, port in [(config['local_ip'], config['listen_port']),
                               ('127.0.0.1', settings.bridge_port), ('127.0.0.1', settings.downlink_port)]:
                with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
                    probe.bind((host, port))
            path = settings.socket_path.with_name('safira-monitor-' + session[:12] + '.sock')
            ready_path = path.with_suffix('.ready')
            self.owned_paths = [path, ready_path]
            settings = settings._replace(socket_path=path)
            commands = build_commands(settings, mono)
            commands['device'][1] = str(ROOT/'input_device.py')
            commands['device'] += ['--mode', mode]
            if mode == 'wav':
                commands['device'] += ['--wav', str(wav)]
            commands['ai'][1] = str(ROOT/'ai_observer.py')
            env = dict(os.environ, SAFIRA_MONO_DIR=str(mono), SAFIRA_MONITOR_PORT=str(self.port),
                       SAFIRA_MONITOR_READY=str(ready_path),
                       SAFIRA_MONITOR_SESSION=session, PYTHONUNBUFFERED='1', PYTHONDONTWRITEBYTECODE='1')
            for name in ('device', 'communication', 'ai'):
                p = subprocess.Popen(commands[name], cwd=ROOT, env=env, start_new_session=True,
                                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
                self.children[name] = p
                threading.Thread(target=self._log, args=(p.stdout,), daemon=True).start()
                if name == 'device' and not wait_for_socket(path, p):
                    raise RuntimeError('입출력 연결부 시작 실패. 아래 로그를 확인하세요.')
            self.events.put(('running', mode))
        except Exception as exc:
            self._stop()
            mode = 'stop'
            self.events.put(('error', str(exc)))
        finally:
            self.state.finish(mode)

    def poll(self):
        if not self.state.busy:
            failed = [(n, p.returncode) for n, p in self.children.items() if p.poll() is not None]
            if failed:
                self.events.put(('error', '프로세스 종료: ' + str(failed)))
                self.request('stop')
