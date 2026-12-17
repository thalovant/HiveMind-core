# FAQ

## Which Python version should I use?

This checkout requires Python 3.11 or later and `filelock>=4.5.1,<5`.
Python 3.10 cannot install the patched dependency. If you use 3.10,
create a fresh virtual environment with Python 3.11 or later and reinstall
the project there. Existing releases retain their original requirements.

This fork requires `combo-lock>=0.3.2,<0.4` to allow the patched FileLock
range. See the [FileLock advisory](https://github.com/advisories/GHSA-386w-3w6q-9c53).

## Does this alter runtime behavior?

[ClientDatabase](hivemind_core/database.py) and the authentication/protocol code
are unchanged. The installer now explicitly requires the manager's 0.8 API:
this legacy fork still reads `Client.crypto_key`, which manager 0.9 removed.
Consumers requiring manager 0.9 or newer need a coordinated API migration;
they must not force an incompatible installation of this legacy fork.

## Why is the test harness bounded below 0.7?

Hivescope 0.7 changes its connection constructor to the newer Core API. The
compatible 0.6 line predates the bus client's `password` property. A test-only
adapter forwards the existing isolated identity credential, matching the newer
harness's implementation. It does not supply a password, set a handshake-success
flag or alter encryption. Replay tests capture the real binary WebSocket frame
instead of an obsolete internal encryption callback.

