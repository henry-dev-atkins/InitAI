"""Project-wide advisory lock shared by both workflow runners."""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import stat


def _safe(path):
    for component in (path, *path.parents):
        if component.is_symlink():
            raise ValueError(f'Linked control path: {component}')
        try:
            if getattr(component.lstat(), 'st_file_attributes', 0) & getattr(stat, 'FILE_ATTRIBUTE_REPARSE_POINT', 1024):
                raise ValueError(f'Linked control path: {component}')
        except FileNotFoundError:
            pass


@contextmanager
def project_lock(root):
    sessions = Path(root) / '.codex/ai_space/sessions'
    lock = sessions / '.project.lock'
    _safe(lock)
    sessions.mkdir(parents=True, exist_ok=True)
    with lock.open('a+b') as handle:
        if handle.tell() == 0:
            handle.write(b'\0')
            handle.flush()
        handle.seek(0)
        if os.name == 'nt':
            import msvcrt
            msvcrt.locking(handle.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            handle.seek(0)
            if os.name == 'nt':
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def convergence_claims(root, exclude=None):
    sessions = Path(root) / '.codex/ai_space/sessions'
    claims = []
    for folder in (p.parent for p in sessions.rglob("state.json") if p.parent != sessions) if sessions.exists() else ():
        if folder.name.startswith('.') or not folder.is_dir():
            continue
        path = folder / 'state.json'
        if not path.exists():
            continue
        _safe(path)
        if exclude is not None and folder.resolve() == exclude.resolve():
            continue
        state = json.loads(path.read_text(encoding='utf-8'))
        if 'claims' in state:
            claims.extend(state['claims'].values())
    return claims


def graph_claims(root):
    path = Path(root) / '.codex/ai_space/sessions/state.json'
    _safe(path)
    if not path.exists():
        return []
    state = json.loads(path.read_text(encoding='utf-8'))
    return [v for r in state['runs'].values() for v in r['nodes'].values() if v['status']=='claimed']
