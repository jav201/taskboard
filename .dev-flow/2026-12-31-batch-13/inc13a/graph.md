# Code-Wire prototype, inc13a

Differences from base for inc13a (US-6301 through US-6304): executable python3 pre-commit hook, portable local image open, POSIX file lock fast-fail, and regular-file guards on peek_board, Board.load, and _quarantine_corrupt_file.

## Nodes

pre_commit_hook
req: LLR-6301.1, LLR-6301.2
in: (none)
out: int exit_code
func: CHANGED: tracked at mode 0755; checks command -v python3 and execs python3 tools/precommit_privacy.py, falling back to exec python when python3 is absent
examples: (TC-8101) git index mode `100755` and executable bit set on POSIX -> exit `0` on clean staged file with `PATH=/usr/bin:/bin` and exit non-zero on leaked staged title
module: .githooks/pre-commit

TaskboardApp._open_local_image
req: LLR-6302.1, LLR-6302.2
in: str ref
out: None
func: CHANGED: rejects null bytes, UNC prefixes, file:// URIs, disallowed extensions, and missing or non-regular targets without raising; calls os.startfile(ref) when present, otherwise opens Path(ref).resolve().as_uri() via webbrowser.open; swallows OSError and ValueError
examples: (TC-8103) existing `ok.png` off Windows -> calls `webbrowser.open` with `ok.png` resolved `file://` URI; `a\x00.png`, `\\\\host\\share\\a.png`, `file:///a.png`, `x.svg`, missing `gone.png`, directory -> no opener call and no exception
module: taskboard/app.py

file_lock
req: LLR-6303.1, LLR-6303.2
in: Path path; str? label = None
out: Iterator
func: CHANGED: separates FileExistsError (contention retry on every OS) from PermissionError (re-raised immediately when os.name != "nt"; retried until LOCK_WAIT only on Windows)
examples: (TC-8105) unwritable mode `0555` directory on POSIX -> raises `PermissionError` in `<= 0.5` s; transient `PermissionError` on simulated `nt` -> retries until acquisition or deadline
module: taskboard/boards.py

peek_board
req: LLR-6304.1
in: Path path
out: Board
func: CHANGED: stats path before opening; missing non-symlink returns unsaved empty Board; non-regular entry (FIFO, directory, socket, device, symlink to non-regular, dangling symlink) or stat OSError returns empty Board with file_unreadable=True without opening path
examples: (TC-8107) POSIX FIFO `fifo.json`, directory, or symlink to FIFO -> returns empty Board with `load_report["file_unreadable"] == True` in `<= 0.5` s without blocking
module: taskboard/boards.py

Board.load
req: LLR-6304.2
in: str path
out: Board
func: CHANGED: stats path before reading; missing non-symlink seeds sample data as before; non-regular entry (FIFO, directory, socket, device, symlink to non-regular, dangling symlink) or stat OSError returns empty Board with file_unreadable=True and backup=None without opening or quarantining
examples: (TC-8108) POSIX FIFO `fifo.json`, directory, or symlink to FIFO -> returns empty Board with `load_report["file_unreadable"] == True` and `load_report["backup"] is None` in `<= 0.5` s without blocking
module: taskboard/models.py

_quarantine_corrupt_file
req: LLR-6304.3
in: Path path
out: Path?
func: CHANGED: stats path and returns None unless stat.S_ISREG(st.st_mode) and st.st_size > 0 before copying to .corrupt sidecar
examples: (TC-8109) POSIX FIFO or directory -> returns `None` and writes no `.corrupt` sidecar; non-empty corrupt regular file -> copies to `.corrupt` backup path
module: taskboard/models.py
