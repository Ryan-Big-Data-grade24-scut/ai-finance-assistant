"""Make a Windows x64 teacher ZIP from built frontend files and a local ledger snapshot."""
from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import sqlite3
import sys
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from cryptography.fernet import Fernet, InvalidToken

from backend import db
from backend.ai.security import master_key_path
from backend.libraries import TEACHER_BLANK_NAME

ROOT = Path(__file__).resolve().parents[1]
RUNTIME_MD5 = 'fe8ef205f2e9c3ba44d0cf9954e1abd3'
AI_COLUMNS = ('id', 'provider', 'base_url', 'model', 'encrypted_api_key',
              'auto_apply_rules', 'allow_external_processing', 'confidence_threshold', 'updated_at')

LAUNCHER = r'''@echo off
setlocal
"%~dp0runtime\python.exe" -X utf8 -B -m backend.serve_web --teacher %*
set "result=%errorlevel%"
if not "%result%"=="0" pause
exit /b %result%
'''

QUICK_START = '''ATLAS 教师测试包 · Windows x64

1. 将整个 ZIP 解压到普通文件夹，例如桌面。双击 Start-ATLAS.cmd。
2. 等待浏览器自动打开。在首页选择「演示账本」或「空白导入账本」。
3. 演示账本用于查看报告、星图和 ATLAS。空白账本用于导入测试。
   点「导入账单 → 如何导出并导入账单」下载一份样例，预览后确认导入。
4. 使用完后，在启动窗口按 Ctrl+C，或关闭启动窗口。

浏览器没有自动打开时，请复制窗口中显示的 http://127.0.0.1 地址。
AI 可用性取决于模型服务连通和额度。可在「AI 设置」测试已保存的连接。
此包包含本地账本副本。若带有 AI 配置，也包含解密所需文件，请通过课程私有渠道传递。
完整的源码启动、编译和排错说明见 README.md。
'''


def read_only(path: Path):
    return sqlite3.connect(path.resolve().as_uri() + '?mode=ro', uri=True)


def active_ledger() -> Path:
    registry = db.DB_DIR / 'libraries.registry.db'
    if registry.is_file():
        with closing(read_only(registry)) as conn:
            row = conn.execute(
                "SELECT l.path FROM libraries l JOIN library_meta m ON m.value = l.id "
                "WHERE m.key = 'active_library_id' AND l.deleted_at IS NULL",
            ).fetchone()
        if row:
            return Path(row[0])
    return db.DB_PATH


def copy_ledgers(source: Path, target: Path, include_ai: bool) -> int:
    demo_path = target / 'bills.db'
    blank_path = target / TEACHER_BLANK_NAME
    with closing(read_only(source)) as original, closing(sqlite3.connect(demo_path)) as demo:
        original.backup(demo)
        demo.row_factory = sqlite3.Row
        count = demo.execute('SELECT count(*) FROM transactions_raw').fetchone()[0]
        if not count:
            raise ValueError('演示账本没有流水，请用 --demo-db 指定需要打包的账本。')
        row = demo.execute(f"SELECT {', '.join(AI_COLUMNS)} FROM ai_provider_config WHERE id = 1").fetchone()
        settings = dict(row) if row else None
        if include_ai:
            if not settings or not settings['encrypted_api_key']:
                raise ValueError('演示账本没有已保存的 API Key。')
            source_key = master_key_path().read_bytes().strip()
            try:
                secret = Fernet(source_key).decrypt(settings['encrypted_api_key'].encode('ascii'))
            except InvalidToken as exc:
                raise ValueError('当前机器无法解密这份账本的 API Key。') from exc
            bundle_key = Fernet.generate_key()
            settings['encrypted_api_key'] = Fernet(bundle_key).encrypt(secret).decode('ascii')
            (target / 'teacher.key').write_bytes(bundle_key)
        elif settings:
            settings.update(encrypted_api_key=None, allow_external_processing=0)
        if settings:
            with demo:
                demo.execute(
                    'UPDATE ai_provider_config SET encrypted_api_key = ?, allow_external_processing = ? WHERE id = 1',
                    (settings['encrypted_api_key'], settings['allow_external_processing']),
                )
        demo.execute('PRAGMA journal_mode=DELETE')
        demo.execute('VACUUM')

    db.init_db(blank_path)
    with closing(sqlite3.connect(blank_path)) as blank:
        if settings:
            parameters = ', '.join('?' for _ in AI_COLUMNS)
            with blank:
                blank.execute(
                    f"INSERT INTO ai_provider_config ({', '.join(AI_COLUMNS)}) VALUES ({parameters})",
                    tuple(settings[key] for key in AI_COLUMNS),
                )
        blank.execute('PRAGMA journal_mode=DELETE')
    return count


def copy_app(destination: Path) -> None:
    dist = ROOT / 'frontend' / 'dist'
    if not (dist / 'index.html').is_file() or not (dist / 'assets').is_dir():
        raise ValueError('请先在 frontend 运行 npm.cmd run build。')
    shutil.copytree(dist, destination / 'frontend' / 'dist')
    for directory in ('backend', '.claude', 'db'):
        for file in (ROOT / directory).rglob('*'):
            if file.is_file() and file.suffix in {'.py', '.md', '.sql'}:
                target = destination / file.relative_to(ROOT)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(file, target)


def copy_runtime(archive_path: Path, runtime: Path) -> None:
    with archive_path.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'md5').hexdigest()
    if digest != RUNTIME_MD5:
        raise ValueError('需要 Python 官网的 3.12.10 Windows x64 embeddable ZIP。')
    with ZipFile(archive_path) as archive:
        archive.extractall(runtime)
    installed = Path(sys.prefix) / 'Lib' / 'site-packages'
    if sys.version_info[:2] != (3, 12) or sys.prefix == sys.base_prefix:
        raise ValueError('请从已安装依赖的 Python 3.12 项目 .venv 构建。')
    shutil.copytree(installed, runtime / 'Lib' / 'site-packages',
                    ignore=shutil.ignore_patterns('__pycache__', '*.pyc', '*.pyo'))
    (runtime / 'python312._pth').write_text(
        'python312.zip\n.\nLib/site-packages\n../app\nimport site\n', encoding='ascii',
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--runtime-zip', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--demo-db', type=Path, help='Default: the active source ledger.')
    parser.add_argument('--include-ai-settings', action='store_true')
    args = parser.parse_args()
    output = args.output.resolve()
    if output.suffix.lower() != '.zip' or output.exists():
        parser.error('--output must be a new .zip file')
    output.parent.mkdir(parents=True, exist_ok=True)
    try:
        with TemporaryDirectory(prefix='atlas-teacher-', dir=output.parent) as temporary:
            stage = Path(temporary)
            package = stage / 'ATLAS-Teacher'
            app = package / 'app'
            copy_app(app)
            copy_runtime(args.runtime_zip, package / 'runtime')
            count = copy_ledgers(args.demo_db or active_ledger(), app / 'db', args.include_ai_settings)
            (package / 'Start-ATLAS.cmd').write_text(LAUNCHER, encoding='ascii', newline='\r\n')
            (package / '开始使用.txt').write_text(QUICK_START, encoding='utf-8-sig', newline='\r\n')
            shutil.copy2(ROOT / 'README.md', package / 'README.md')
            for directory in ('docs', 'synthetic-data'):
                for file in (ROOT / directory).rglob('*.md'):
                    target = package / file.relative_to(ROOT)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(file, target)
            generated = shutil.make_archive(str(stage / 'payload'), 'zip', stage, package.name)
            os.rename(generated, output)
    except (OSError, ValueError, sqlite3.Error) as exc:
        parser.exit(1, f'打包失败：{exc}\n')
    print(f'打包完成，演示账本 {count} 笔，空白账本 0 笔。\n{output}')


if __name__ == '__main__':
    main()
