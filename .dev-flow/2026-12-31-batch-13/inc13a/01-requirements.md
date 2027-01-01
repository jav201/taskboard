# Requirements, taskboard, increment inc13a

## User stories

**US-6301.** As a Linux operator, I want the repository pre-commit privacy hook to be executable and resolve a working python3 interpreter automatically, so that commits on Linux and Windows Git Bash run the privacy gate reliably without requiring a bare python binary.

**US-6302.** As a Linux operator, I want opening local task and project images raw to validate the resolved target and fall back to the default browser file URI handler off Windows, so that viewing raw local images works on Linux without crashing or following unsafe symlinks.

**US-6303.** As a Linux operator, I want board lock acquisition on an unwritable POSIX directory to raise the permission error immediately, so that filesystem permission defects are not masked by a two-second busy-board timeout.

**US-6304.** As a Linux operator, I want board state checks, peek reads, board loading, tag scans, lens reads, and corrupt-file quarantine to reject POSIX FIFOs, dangling symlinks, and other non-regular entries before opening them, so that startup and board operations never block indefinitely or write through dangling symlinks.

## Requirements

| Id | Requirement | Pass threshold | Negative control |
|---|---|---|---|
| LLR-6301.1 | The system shall track the repository pre-commit privacy hook with executable file permissions for POSIX hosts. [US-6301] | = 1 | a mutant that clears the executable mode bit on the hook |
| LLR-6301.2 | When the repository pre-commit privacy hook runs, the system shall resolve the repository top level failing closed on error, probe python3 for execution, and dispatch the privacy check through python3 with fallback to python. [US-6301] | 3/3 | a mutant that invokes bare python without probing python3 |
| LLR-6302.1 | When a validated existing local image is opened raw on a platform lacking a native file-opener API, the system shall open the resolved file URI through the default browser handler. [US-6302] | 2/2 | a mutant that calls the Windows file opener unconditionally off Windows |
| LLR-6302.2 | If a local image path is not a non-empty string, contains null bytes, carries a UNC or mixed-slash network prefix, carries a file URI scheme, has a disallowed extension, or resolves through symlinks to a missing, non-regular, UNC, or disallowed-extension target, then the system shall skip opening the path across both task and project image openers without raising an error. [US-6302] | 8/8 | a mutant that skips resolved-target extension and regular-file validation before opening |
| LLR-6303.1 | If acquiring a board lock file on a POSIX platform encounters a permission denial, then the system shall raise the permission error immediately instead of retrying until the wait deadline expires. [US-6303] | <= 0.5 s | a mutant that swallows PermissionError on POSIX and retries until timeout |
| LLR-6303.2 | While acquiring a board lock file on Windows, the system shall continue retrying transient permission errors from concurrent lock removal until lock acquisition succeeds or the wait deadline expires with a busy error. [US-6303] | 2/2 | a mutant that re-raises PermissionError on Windows instead of retrying |
| LLR-6304.1 | If a board file path is a POSIX FIFO, directory, socket, device, dangling symlink, symlink loop, symlink to a non-regular file, or path with null bytes, then the system shall return an empty unreadable board from a single-read peek without opening or writing the path. [US-6304] | <= 0.5 s | a mutant that skips the regular-file and symlink checks in peek reads or delegates back to board loading |
| LLR-6304.2 | If a board file path is a POSIX FIFO, directory, socket, device, dangling symlink, symlink loop, symlink to a non-regular file, or path with null bytes, then the system shall return an empty unreadable board during board loading without opening the path or creating a quarantine backup, and notify without claiming a sidecar copy exists. [US-6304] | <= 0.5 s | a mutant that skips the regular-file check in board loading or seeds through a dangling symlink |
| LLR-6304.3 | If quarantine backup creation receives a path that is not an existing regular file with non-zero byte length or a backup destination that already exists, then the system shall return no backup path without blocking on non-regular targets or overwriting or following a backup symlink. [US-6304] | 3/3 | a mutant that drops the non-blocking regular-file or exclusive-create guard before writing a corrupt backup |
| LLR-6304.4 | If a registered board file path is a POSIX FIFO, directory, socket, device, dangling symlink, symlink loop, symlink to a non-regular file, or path with null bytes, then the system shall report it as unreadable in file state checks and skip or reject it in tag scans and lens reads without opening it. [US-6304] | 4/4 | a mutant that treats a FIFO as openable in file state checks or reads non-regular paths in tag scans and lens reads |

## Slice

| Function | File | Requirements |
|---|---|---|
| pre-commit | .githooks/pre-commit | LLR-6301.1, LLR-6301.2 |
| TaskboardApp.open_all_images_raw | taskboard/app.py | LLR-6302.1, LLR-6302.2 |
| TaskboardApp._open_local_image | taskboard/app.py | LLR-6302.1, LLR-6302.2 |
| TaskboardApp._pinfo_open_images_raw | taskboard/app.py | LLR-6302.1, LLR-6302.2 |
| TaskboardApp._warn_if_rescued | taskboard/app.py | LLR-6304.2 |
| TaskboardApp.tags_in_use | taskboard/app.py | LLR-6304.4 |
| TaskboardApp.action_details | taskboard/app.py | LLR-6304.4 |
| file_lock | taskboard/boards.py | LLR-6303.1, LLR-6303.2 |
| file_state | taskboard/boards.py | LLR-6304.4 |
| peek_board | taskboard/boards.py | LLR-6304.1 |
| Board.load | taskboard/models.py | LLR-6304.2 |
| Board._from_raw | taskboard/models.py | LLR-6304.1, LLR-6304.2 |
| _quarantine_corrupt_file | taskboard/models.py | LLR-6304.3 |
| _read_board_path | taskboard/lens.py | LLR-6304.4 |
