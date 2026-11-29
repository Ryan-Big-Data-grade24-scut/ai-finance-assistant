"""Serve the built browser UI and FastAPI from the same loopback address."""
from __future__ import annotations

import argparse
import os
import socket
import threading
import webbrowser
from contextlib import contextmanager, nullcontext
from pathlib import Path

import uvicorn
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend import db, libraries
from backend.main import app

WEB_ROUTES = ('/', '/bill', '/star', '/v2', '/v2/assistant', '/import',
              '/ai/settings', '/ai/history', '/tx', '/transactions')


def mount_web(dist: Path) -> None:
    index = dist / 'index.html'
    if not index.is_file() or not (dist / 'assets').is_dir():
        raise RuntimeError('找不到编译后的网页，请从源码运行 npm.cmd run build 或完整解压教师包。')

    def page() -> FileResponse:
        return FileResponse(index)

    app.mount('/assets', StaticFiles(directory=dist / 'assets'), name='web-assets')
    for route in WEB_ROUTES:
        app.add_api_route(route, page, methods=['GET', 'HEAD'], include_in_schema=False)


@contextmanager
def teacher_lock():
    import msvcrt

    with (db.DB_DIR / '.teacher.lock').open('a+b') as lock:
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError as exc:
            raise RuntimeError('教师包已在运行。请使用已打开的窗口，或关闭后重试。') from exc
        yield


class WebServer(uvicorn.Server):
    def __init__(self, port: int, open_browser: bool):
        super().__init__(uvicorn.Config(app, host='127.0.0.1', port=port))
        self.url = f'http://127.0.0.1:{port}'
        self.open_browser = open_browser

    async def startup(self, sockets=None):
        await super().startup(sockets=sockets)
        if self.started:
            print(f'ATLAS: {self.url}', flush=True)
            if self.open_browser:
                threading.Thread(target=webbrowser.open, args=(self.url,), daemon=True).start()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=0, help='Loopback port. 0 selects an available port.')
    parser.add_argument('--no-browser', action='store_true')
    parser.add_argument('--teacher', action='store_true', help='Use the bundled teacher ledgers and AI settings.')
    args = parser.parse_args()
    if not 0 <= args.port <= 65535:
        parser.error('--port must be between 0 and 65535')

    try:
        mount_web(db.BASE_DIR / 'frontend' / 'dist')
        with (teacher_lock() if args.teacher else nullcontext()), socket.socket() as listener:
            if args.teacher:
                os.environ['AI_FINANCE_MASTER_KEY_FILE'] = str(db.DB_DIR / 'teacher.key')
                os.environ['LIBRARY_REGISTRY_DB'] = str(db.DB_DIR / 'libraries.registry.db')
                os.environ['LIBRARY_REGISTRY_AUTHORITATIVE'] = '1'
                os.environ['AGENTCORE_HOME'] = str(db.DB_DIR / 'agentcore')
                libraries.prepare_teacher_libraries(db.DB_DIR / libraries.TEACHER_BLANK_NAME)
            listener.bind(('127.0.0.1', args.port))
            server = WebServer(listener.getsockname()[1], not args.no_browser)
            server.run(sockets=[listener])
            return 0 if server.started else 1
    except (OSError, RuntimeError) as exc:
        print(f'ATLAS 启动失败：{exc}', flush=True)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
