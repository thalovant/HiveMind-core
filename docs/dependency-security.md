# Dependency Security

This checkout requires Python 3.11 or later and `filelock>=4.5.1,<5`.
Python 3.10 cannot install the patched dependency. If you use 3.10,
create a fresh virtual environment with Python 3.11 or later and reinstall
the project there. Existing releases retain their original requirements.

This fork requires `combo-lock>=0.3.2,<0.4` to allow the patched FileLock
range. See the [FileLock advisory](https://github.com/advisories/GHSA-386w-3w6q-9c53).

## Legacy API Boundary

This fork still reads `Client.crypto_key`. The real runtime requirement is now
`hivemind-plugin-manager>=0.8.0a1,<0.9`, explicitly rejecting the 0.9 API that
removed that field. Consumers requiring manager 0.9 or newer need a coordinated
Core/client API migration rather than a resolver override. Runtime source is
unchanged; the maintained consumer's separate graph is not modified here.

The test and integration extras use `hivescope>=0.6.6a1,<0.7`: 0.7 introduces
the newer Core connection constructor. A test-only adapter in
[e2e conftest](../tests/e2e/conftest.py) forwards the shim's existing per-test
identity password, matching the modern bus-client property. It neither invents
credentials nor changes handshake/Noise success. The replay test now captures
the real binary WebSocket frame because current clients send through
`NoiseTransport.send_message`, not the former `encrypt_frame` interception.
Verbatim replay must still reset the session and must not deliver twice.

## Earlier verification on Python 3.10 (historical)

- Python 3.10 full `tests/`: 226 passed, three existing skips, one existing
  non-strict XPASS (`test_fifo_order_relay_chain`), no failures. No skip or xfail
  marker was added or changed.
- The six real protocol-matrix tests passed, including wrong-password rejection,
  tampered-negotiation rejection and replay teardown/no duplicate delivery.
- The separately installed `test,integration` extra passed the real OVOS query
  test (one passed); the ordinary test extra does not install that optional stack.
- [Regression tests](../tests/test_dependency_security.py) check the installed
  dependency, legacy manager boundary and real classic-lock contention/release.
- [Harness regressions](../tests/e2e/test_harness_compat.py) verify credential
  forwarding without caching or fabrication and the actual extra metadata.
- Fresh wheel-from-sdist build passed; metadata confirms exact filelock==3.20.3,
  manager >=0.8.0a1,<0.9, test-only harness bounds and no direct-URL dependency.
- [ClientDatabase](../hivemind_core/database.py) remains unchanged.

A passing library test does not approve a production rollout. The consuming
application's normal build and vulnerability gates remain required.

