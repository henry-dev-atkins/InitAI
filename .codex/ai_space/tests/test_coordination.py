import errno
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / ".codex/ai_space/engine"))

from coordination import ProjectLockError, project_lock


class TestProjectLock(unittest.TestCase):
    def test_open_failure_reports_lock_file_inaccessible(self) -> None:
        """An OS error while opening the lock identifies the open phase."""
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            lock = root / ".codex/ai_space/sessions/.project.lock"
            lock.parent.mkdir(parents=True)

            with mock.patch.object(Path, "open", side_effect=PermissionError(errno.EACCES, "denied")):
                with self.assertRaises(ProjectLockError) as raised:
                    with project_lock(root):
                        pass

        self.assertEqual(raised.exception.code, "lock_file_inaccessible")
        self.assertEqual(raised.exception.phase, "open")
        self.assertEqual(raised.exception.path, ".codex/ai_space/sessions/.project.lock")
        self.assertFalse(raised.exception.retryable)

    def test_directory_failure_reports_lock_directory_unavailable(self) -> None:
        """An OS error while creating the sessions directory identifies that phase."""
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)

            with mock.patch.object(Path, "mkdir", side_effect=PermissionError(errno.EACCES, "denied")):
                with self.assertRaises(ProjectLockError) as raised:
                    with project_lock(root):
                        pass

        self.assertEqual(raised.exception.code, "lock_directory_unavailable")
        self.assertEqual(raised.exception.phase, "directory")
        self.assertFalse(raised.exception.retryable)

    def test_busy_lock_reports_lock_busy_after_timeout(self) -> None:
        """Repeated non-blocking acquisition failures become a bounded contention error."""
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            lock = root / ".codex/ai_space/sessions/.project.lock"
            lock.parent.mkdir(parents=True)
            lock.write_bytes(b"\0")

            with mock.patch("coordination._acquire", side_effect=BlockingIOError(errno.EACCES, "busy")):
                with mock.patch("coordination.LOCK_TIMEOUT_SECONDS", 0):
                    with self.assertRaises(ProjectLockError) as raised:
                        with project_lock(root):
                            pass

        self.assertEqual(raised.exception.code, "lock_busy")
        self.assertEqual(raised.exception.phase, "acquire")
        self.assertTrue(raised.exception.retryable)

    def test_lock_releases_after_transaction_failure(self) -> None:
        """A failed transaction does not leave the process holding the lock."""
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            with self.assertRaisesRegex(RuntimeError, "transaction failed"):
                with project_lock(root):
                    raise RuntimeError("transaction failed")

            with project_lock(root):
                pass

    def test_release_failure_preserves_transaction_failure(self) -> None:
        """Cleanup diagnostics do not hide the original transaction exception."""
        with tempfile.TemporaryDirectory() as temporary:
            with mock.patch("coordination._release", side_effect=PermissionError("release denied")):
                with self.assertRaisesRegex(RuntimeError, "transaction failed") as raised:
                    with project_lock(Path(temporary)):
                        raise RuntimeError("transaction failed")

        self.assertTrue(any("lock_release_failed" in note for note in raised.exception.__notes__))

    def test_separate_processes_cannot_enter_together(self) -> None:
        """A real child process holding the lock blocks the parent transaction."""
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            script = "\n".join(
                (
                    "import sys",
                    "sys.path.insert(0, sys.argv[2])",
                    "from coordination import project_lock",
                    "with project_lock(sys.argv[1]):",
                    "    print('ready', flush=True)",
                    "    sys.stdin.readline()",
                )
            )
            child = subprocess.Popen(
                [sys.executable, "-c", script, str(root), str(ROOT / ".codex/ai_space/engine")],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
            )
            try:
                self.assertEqual(child.stdout.readline().strip(), "ready")
                with mock.patch("coordination.LOCK_TIMEOUT_SECONDS", 0.05):
                    with mock.patch("coordination.LOCK_RETRY_SECONDS", 0.01):
                        with self.assertRaises(ProjectLockError) as raised:
                            with project_lock(root):
                                pass
                self.assertEqual(raised.exception.code, "lock_busy")
            finally:
                if child.poll() is None:
                    child.stdin.write("release\n")
                    child.stdin.flush()
                    child.wait(timeout=5)
                stderr = child.stderr.read()
                child.stdin.close()
                child.stdout.close()
                child.stderr.close()
                self.assertEqual(child.returncode, 0, stderr)


if __name__ == "__main__":
    unittest.main()
