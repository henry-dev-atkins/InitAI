"""Project-wide advisory lock shared by both workflow runners."""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import stat
import time


LOCK_TIMEOUT_SECONDS = 30.0
LOCK_RETRY_SECONDS = 0.1


class ProjectLockError(RuntimeError):
    """Report a project-lock failure with its phase and operating-system cause."""

    def __init__(
        self,
        code: str,
        phase: str,
        path: str,
        operation: str,
        cause: OSError | None = None,
        retryable: bool = False,
        timeout_seconds: float | None = None,
    ) -> None:
        """Store stable lock diagnostics for command-line and runner callers."""
        self.code = code
        self.phase = phase
        self.path = path
        self.operation = operation
        self.cause = cause
        self.retryable = retryable
        self.timeout_seconds = timeout_seconds
        self.errno = getattr(cause, "errno", None)
        self.winerror = getattr(cause, "winerror", None)
        super().__init__(self._message())

    def _message(self) -> str:
        """Return a concise diagnostic without exposing unrelated process state."""
        detail = f"{self.operation} failed for {self.path}"
        if self.cause is not None:
            detail += f": {self.cause}"
        if self.timeout_seconds is not None:
            detail += f" after {self.timeout_seconds:g}s"
        return f"{self.code} ({self.phase}): {detail}"


def _safe(path):
    for component in (path, *path.parents):
        if component.is_symlink():
            raise ValueError(f'Linked control path: {component}')
        try:
            if getattr(component.lstat(), 'st_file_attributes', 0) & getattr(stat, 'FILE_ATTRIBUTE_REPARSE_POINT', 1024):
                raise ValueError(f'Linked control path: {component}')
        except FileNotFoundError:
            pass


def _relative(root: Path, path: Path) -> str:
    """Return a repository-relative path for stable user-facing diagnostics."""
    return path.resolve().relative_to(root.resolve()).as_posix()


def _acquire(handle) -> None:
    """Attempt one non-blocking operating-system lock acquisition."""
    handle.seek(0)
    if os.name == 'nt':
        import msvcrt
        msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
    else:
        import fcntl
        fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)


def _release(handle) -> None:
    """Release one previously acquired operating-system lock."""
    handle.seek(0)
    if os.name == 'nt':
        import msvcrt
        msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
    else:
        import fcntl
        fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


@contextmanager
def project_lock(root):
    """Serialise workflow state transactions with bounded lock acquisition."""
    root = Path(root).resolve()
    sessions = Path(root) / '.codex/ai_space/sessions'
    lock = sessions / '.project.lock'
    _safe(lock)
    relative = _relative(root, lock)
    try:
        sessions.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise ProjectLockError(
            'lock_directory_unavailable', 'directory', relative, 'create sessions directory', exc
        ) from exc

    try:
        handle = lock.open('a+b')
    except OSError as exc:
        raise ProjectLockError(
            'lock_file_inaccessible', 'open', relative, 'open lock file', exc
        ) from exc

    acquired = False
    try:
        handle.seek(0, os.SEEK_END)
        if handle.tell() == 0:
            handle.write(b'\0')
            handle.flush()
            os.fsync(handle.fileno())

        deadline = time.monotonic() + LOCK_TIMEOUT_SECONDS
        while True:
            try:
                _acquire(handle)
                acquired = True
                break
            except OSError as exc:
                if time.monotonic() >= deadline:
                    raise ProjectLockError(
                        'lock_busy',
                        'acquire',
                        relative,
                        'acquire operating-system lock',
                        exc,
                        retryable=True,
                        timeout_seconds=LOCK_TIMEOUT_SECONDS,
                    ) from exc
                time.sleep(LOCK_RETRY_SECONDS)
        body_error = None
        try:
            yield
        except BaseException as exc:
            body_error = exc
            raise
        finally:
            if acquired:
                try:
                    _release(handle)
                except OSError as exc:
                    release_error = ProjectLockError(
                        'lock_release_failed',
                        'release',
                        relative,
                        'release operating-system lock',
                        exc,
                    )
                    if body_error is not None:
                        body_error.add_note(str(release_error))
                    else:
                        raise release_error from exc
    finally:
        handle.close()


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
