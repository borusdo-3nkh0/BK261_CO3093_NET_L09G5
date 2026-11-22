"""Production file receiving is automatic; verify no manual ACCEPT is needed."""

import hashlib
import io
from pathlib import Path

from bridge_files import FileService, load_p1
from p1.relay import FileRelay
from tests.test_file_bridge import metadata, wait


def test_real_p1_file_is_auto_accepted_and_delivered(tmp_path):
    factory = load_p1(Path(__file__).resolve().parents[1])
    with FileRelay(port=0, secure=True) as relay:
        a = FileService(
            "alice", factory, relay.register_session("alice").to_dict(),
            relay.address, tmp_path, lambda *_: None,
        )
        b = FileService(
            "bob", factory, relay.register_session("bob").to_dict(),
            relay.address, tmp_path, lambda *_: None,
        )
        try:
            assert a.client.auto_accept is True
            assert b.client.auto_accept is True
            a.start()
            b.start()
            content = bytes(range(256)) * 4
            request = metadata()
            request["name"] = "auto-accepted.bin"
            a.upload(request, len(content), io.BytesIO(content))
            wait(lambda: a.records[request["transferId"]]["data"]["status"] == "completed")
            received = next(
                record for record in b.records.values()
                if record["data"]["fileName"] == "auto-accepted.bin"
            )
            wait(lambda: received["data"]["status"] == "completed")
            with b.download(received["data"]["transferId"]) as (stream, _):
                assert hashlib.sha256(stream.read()).digest() == hashlib.sha256(content).digest()
        finally:
            a.close_async()
            b.close_async()
            assert a.closed.wait(5) and b.closed.wait(5)
