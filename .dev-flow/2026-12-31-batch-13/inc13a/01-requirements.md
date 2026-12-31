# Requirements, taskboard, increment inc13a

## User stories

**US-6301.** As a Linux operator, I want the repository pre-commit privacy hook to be executable and resolve python3 automatically, so that commits on Linux run the privacy gate without requiring a bare python binary.

**US-6302.** As a Linux operator, I want opening local task images raw to fall back to the default browser file URI handler off Windows, so that viewing raw local images works on Linux without crashing while keeping every safety check intact.

**US-6303.** As a Linux operator, I want board lock acquisition on an unwritable POSIX directory to raise the permission error immediately, so that filesystem permission defects are not masked by a two-second busy-board timeout.

**US-6304.** As a Linux operator, I want board peek and load entry points to reject POSIX FIFOs and other non-regular entries before opening them, so that startup home loading and board opening never block indefinitely.

## Requirements

| Id | Requirement | Pass threshold | Negative control |
|---|---|---|---|
| LLR-6301.1 | The system shall track the repository pre-commit privacy hook with executable file permissions for POSIX hosts. [US-6301] | = 1 | a mutant that clears the executable mode bit on the hook |
| LLR-6301.2 | When the repository pre-commit privacy hook runs on a host with python3 available on PATH, the system shall dispatch the privacy check through python3 with fallback to python. [US-6301] | 2/2 | a mutant that invokes bare python without checking for python3 |
| LLR-6302.1 | When a validated existing local image is opened raw on a platform lacking a native file-opener API, the system shall open the resolved file URI through the default browser handler. [US-6302] | 2/2 | a mutant that calls the Windows file opener unconditionally off Windows |
| LLR-6302.2 | If a local image path contains null bytes, a UNC prefix, a file URI scheme, a disallowed extension, or points to a missing or non-regular target, then the system shall skip opening the path without raising an error. [US-6302] | 6/6 | a mutant that removes the null-byte and safety refusal checks before opening |
| LLR-6303.1 | If acquiring a board lock file on a POSIX platform encounters a permission denial, then the system shall raise the permission error immediately instead of retrying until the wait deadline expires. [US-6303] | <= 0.5 | a mutant that swallows PermissionError on POSIX and retries until timeout |
| LLR-6303.2 | While acquiring a board lock file on Windows, the system shall continue retrying transient permission errors from concurrent lock removal until lock acquisition succeeds or the wait deadline expires. [US-6303] | >= 1 | a mutant that re-raises PermissionError on Windows instead of retrying |
| LLR-6304.1 | If a board file path is a POSIX FIFO, directory, socket, device, or symlink to a non-regular file, then the system shall return an empty unreadable board from a peek read without opening the path. [US-6304] | <= 0.5 | a mutant that drops the regular-file check before reading in peek reads |
| LLR-6304.2 | If a board file path is a POSIX FIFO, directory, socket, device, or symlink to a non-regular file, then the system shall return an empty unreadable board during board loading without opening the path or creating a quarantine backup. [US-6304] | <= 0.5 | a mutant that drops the regular-file check before reading in board loading |
| LLR-6304.3 | If quarantine backup creation receives a path that is not an existing regular file with non-zero byte length, then the system shall return no backup path without copying or opening the target. [US-6304] | 2/2 | a mutant that drops the regular-file guard before copying a corrupt file |

## Slice

| Function | File | Requirements |
|---|---|---|
| pre-commit | .githooks/pre-commit | LLR-6301.1, LLR-6301.2 |
| TaskboardApp._open_local_image | taskboard/app.py | LLR-6302.1, LLR-6302.2 |
| file_lock | taskboard/boards.py | LLR-6303.1, LLR-6303.2 |
| peek_board | taskboard/boards.py | LLR-6304.1 |
| Board.load | taskboard/models.py | LLR-6304.2 |
| _quarantine_corrupt_file | taskboard/models.py | LLR-6304.3 |
