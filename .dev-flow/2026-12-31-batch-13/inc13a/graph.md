# Code-Wire prototype, inc13a

Differences from base for inc13a (US-6301 through US-6304), incorporating E3 design and security review findings F-1 through F-8.

## Nodes

pre_commit_hook
req: LLR-6301.1, LLR-6301.2
in: (none)
out: int exit_code
func: CHANGED: tracked at mode 0755; resolves top=$(git rev-parse --show-toplevel) || exit 1; selects python3 only when command -v python3 and python3 -c "" succeed (avoiding Windows Store stubs), else falls back to python; execs "$py" "$top/tools/precommit_privacy.py"
examples: (TC-8101) git index mode `100755` and POSIX executable bit -> clean staged file exits `0`, leaked staged title exits non-zero, broken `python3` stub falls back to `python`
module: .githooks/pre-commit

TaskboardApp.open_all_images_raw
req: LLR-6302.1, LLR-6302.2
in: Task task
out: None
func: CHANGED: skips non-str refs before calling valid_url; opens valid http/https URLs via webbrowser.open and delegates local refs to self._open_local_image
examples: (TC-8104) `task.images = [123, ok.png]` -> skips `123` without AttributeError and opens `ok.png`
module: taskboard/app.py

TaskboardApp._open_local_image
req: LLR-6302.1, LLR-6302.2
in: str ref
out: None
func: CHANGED: rejects non-str, empty, null bytes, lstrip mixed-slash UNC `//`, lstrip `file:` scheme, and raw disallowed suffix; resolves `Path(ref).resolve()` inside try/except (OSError, ValueError, RuntimeError, webbrowser.Error) and re-verifies non-UNC, `resolved.suffix.lower() in IMAGE_EXTS`, and `stat.S_ISREG(resolved.stat().st_mode)` before calling `os.startfile(ref)` when present or `webbrowser.open(resolved.as_uri())` off Windows
examples: (TC-8103) existing `ok.png` off Windows -> `webbrowser.open` called with `ok.png` resolved `file://` URI; symlink `evil.png -> payload.svg`, `a\x00.png`, `\/host/share/a.png`, `file:/a.png`, `x.svg`, missing `gone.png`, directory, and `webbrowser.Error` -> no unsafe open and no exception
module: taskboard/app.py

TaskboardApp._pinfo_open_images_raw
req: LLR-6302.1, LLR-6302.2
in: (none)
out: None
func: CHANGED: opens valid http/https image URLs via webbrowser.open and delegates every local image ref to self._open_local_image(ref) instead of duplicating inline checks
examples: (TC-8104) project image symlink `evil.png -> payload.svg` or null-byte ref -> refused without raising; valid local `.png` -> opened via `_open_local_image`
module: taskboard/app.py

file_lock
req: LLR-6303.1, LLR-6303.2
in: str|Path path; str? label = None
out: Iterator
func: CHANGED: catches FileExistsError for retry on all platforms; catches PermissionError and re-raises immediately when os.name != "nt" while retrying until LOCK_WAIT on Windows
examples: (TC-8105) unwritable mode `0555` directory on POSIX -> raises `PermissionError` in `<= 0.5` s; transient `PermissionError` on simulated `nt` -> acquires lock; persistent `PermissionError` on simulated `nt` -> raises busy `OSError`
module: taskboard/boards.py

file_state
req: LLR-6304.4
in: str|Path path
out: str
func: CHANGED: rejects null bytes upfront; checks p.exists() first (preserving Path.exists monkeypatches); when absent calls p.stat() so FileNotFoundError yields "file unreadable" if p.is_symlink() else "file missing" and ELOOP/OSError yields "file unreadable"; when present returns "" if p.is_file() else "file unreadable"
examples: (TC-8110) POSIX FIFO `fifo.json`, directory, or dangling symlink -> `"file unreadable"`; missing non-symlink -> `"file missing"`; regular file -> `""`
module: taskboard/boards.py

peek_board
req: LLR-6304.1
in: str|Path path
out: Board
func: CHANGED: stats path first; missing non-symlink returns unsaved empty Board; non-regular entry, dangling symlink, symlink loop, null byte, or stat/read/parse error returns empty Board with file_unreadable=True without writing; valid dict builds Board once via Board._from_raw(raw, p) instead of calling Board.load(p)
examples: (TC-8107) POSIX FIFO `fifo.json`, directory, dangling symlink, or symlink loop -> returns empty Board with `load_report["file_unreadable"] == True` in `<= 0.5` s without opening or calling `Board.load`
module: taskboard/boards.py

Board._from_raw
req: LLR-6304.1, LLR-6304.2
in: dict raw; Path path
out: Board
func: NEW: builds Board from an already-parsed and cleaned JSON dict with per-item rescue and populates `_load_report` without touching disk
examples: (TC-8107) dict `{"projects": [], "tasks": []}` -> returns `Board` with `load_report["file_unreadable"] == False` and zero disk reads
module: taskboard/models.py

Board.load
req: LLR-6304.2
in: str|Path path
out: Board
func: CHANGED: stats path first; missing non-symlink seeds sample data as before; non-regular entry (FIFO, directory, socket, device, symlink to non-regular), dangling symlink, symlink loop, null byte, or stat OSError returns empty Board with file_unreadable=True and backup=None without opening or quarantining; corrupt regular file quarantines as before; valid dict delegates to cls._from_raw(raw, path)
examples: (TC-8108) POSIX FIFO `fifo.json`, directory, dangling symlink, or symlink loop -> returns empty Board with `load_report["file_unreadable"] == True` and `load_report["backup"] is None` in `<= 0.5` s without opening or seeding
module: taskboard/models.py

TaskboardApp._warn_if_rescued
req: LLR-6304.2
in: (none)
out: None
func: CHANGED: when load_report.get("file_unreadable") is True and backup is None, notifies that the board file was unreadable and no backup copy was created instead of claiming a .corrupt sidecar exists
examples: (TC-8108) `load_report={"file_unreadable": True, "backup": None}` -> error notice mentions unreadable without claiming `"a copy was kept at"`
module: taskboard/app.py

_quarantine_corrupt_file
req: LLR-6304.3
in: Path path
out: Path?
func: CHANGED: pre-stats path (catching OSError and ValueError) requiring stat.S_ISREG and st_size > 0; opens source with os.open(O_RDONLY | O_NONBLOCK | O_BINARY), re-checks stat.S_ISREG(os.fstat(fd).st_mode), and transfers fd ownership cleanly to os.fdopen with single-close finally guard; creates backup via exclusive open(backup, "xb") tracking created=True so backup.unlink only removes a newly created partial file on write error
examples: (TC-8109) POSIX FIFO, directory, or pre-existing backup symlink -> returns `None` and writes nothing; corrupt regular file -> writes `.corrupt` backup bytes identically
module: taskboard/models.py

TaskboardApp.tags_in_use
req: LLR-6304.4
in: Board open_board
out: list
func: CHANGED: skips any other active board whose path is not a regular file (stat.S_ISREG check catching OSError and ValueError) before calling Path(e.path).read_text
examples: (TC-8111) active board pointing to POSIX FIFO -> skipped in `<= 0.5` s without blocking while regular boards' tags still count
module: taskboard/app.py

TaskboardApp.action_details
req: LLR-6304.4
in: (none)
out: None
func: CHANGED: checks `state = file_state(entry.path)` before `_read_board_path(entry.path)` in lens jump; refuses `"file missing"` with `"{name}: file missing"` and any other non-empty state with `"{name}: file unreadable"` without calling `_read_board_path`
examples: (TC-8112) lens jump to board whose file became a FIFO -> warns `"{name}: file unreadable"` and keeps lens without calling `_read_board_path`
module: taskboard/app.py

_read_board_path
req: LLR-6304.4
in: str|Path path
out: Board
func: CHANGED: verifies `stat.S_ISREG(p.stat().st_mode)` (raising OSError on non-regular files and letting FileNotFoundError propagate on missing non-symlinks, raising OSError on dangling symlinks) before calling `p.read_text(encoding="utf-8")`
examples: (TC-8113) POSIX FIFO `fifo.json`, directory, or dangling symlink -> raises `OSError` in `<= 0.5` s without opening the path
module: taskboard/lens.py
