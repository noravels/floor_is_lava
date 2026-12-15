"""Yalnız sanal S3 için herkese açık, yapay UART girdisi."""
from argparse import Namespace
import os
import subprocess
import unittest

import mesh002


@unittest.skipUnless(os.getenv("TEST_RADIO"), "TEST_RADIO=1")
class RadioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        mesh002.boot(Namespace(timeout=30))

    def check_event(self, marker, setting="A auto", extra=""):
        work = mesh002.EXPERIMENT
        # Test değeri gizli değildir. Bu test fiziksel ayar kabul etmez.
        line = r"RUN 1 6 021122334455 74657374 4141414141414141 4242424242424242\r"
        result = subprocess.run([
            mesh002.EMU, "--chip", "esp32s3", "--firmware", work / "emu.bin",
            "--timeout", "3s", "--inject-on", "MESH002_START",
            "--inject", setting + r"\r" + line + extra, "--exit-on", marker,
        ], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=30)
        (work / (self._testMethodName + "-" + setting.replace(" ", "-") + ".log")).write_bytes(result.stdout)
        self.assertIn(marker.encode(), result.stdout, result.stdout[-500:])
        self.assertNotIn(b"4141414141414141", result.stdout)
        self.assertNotIn(b"BBBBBBBB", result.stdout)
        mesh002.check_boot(result.stdout, marker)
        return result.stdout

    def test_run(self):
        self.check_event("MESH002 run=1 boot=")

    def test_wifi(self):
        self.assertRegex(self.check_event("event=esp_wifi_start"), rb"event=esp_wifi_start .*code=0 ")

    def test_mesh(self):
        self.assertRegex(self.check_event("event=esp_mesh_start"), rb"event=esp_mesh_start .*code=0 ")

    def test_fixed(self):
        for profile in ("A auto", "B auto", "C root", "C node"):
            log = self.check_event("event=esp_mesh_start", profile)
            self.assertIn(b"event=esp_mesh_fix_root", log)
            expected = b"1" if profile.startswith("C") else b"0"
            self.assertRegex(log, rb"event=esp_mesh_start .*fixed=" + expected + rb"\s")
            self.assertEqual(b"event=esp_mesh_set_type" in log, profile == "C root")

    def test_events(self):
        self.check_event("event=MESH_EVENT_STARTED")

    def test_samples(self):
        self.assertRegex(self.check_event("event=SAMPLE"), rb"event=SAMPLE .*mode=auto ")

    def test_phase(self):
        self.assertRegex(self.check_event("event=PHASE", extra=r"PHASE 7\r"), rb"event=PHASE .*phase=7 ")

    def test_probing(self):
        self.assertRegex(self.check_event("event=REQUEST "), rb"event=REQUEST .*src=240ac4000001 seq=1 ")

    def test_reject_move(self):
        self.check_event("event=REJECT", extra=r"MOVE 112233445566 4142\r")

    def test_cadence(self):
        import re
        log = self.check_event("seq=2 ")
        samples = [int(v) for v in re.findall(rb" ms=(\d+) .*event=SAMPLE ", log)]
        self.assertGreaterEqual(len(samples), 2)
        self.assertLess(abs(samples[1] - samples[0] - 1000), 100)

    def test_no_wifi_query(self):
        log = self.check_event("event=REQUEST ")
        self.assertRegex(log, rb"event=SAMPLE .*mode=auto .*ssid=\r?\n")

    def test_request_begin(self):
        log = self.check_event("event=REQUEST ")
        self.assertRegex(log, rb"event=REQUEST_BEGIN .*seq=1 ")
        self.assertLess(log.index(b"event=REQUEST_BEGIN "), log.index(b"event=REQUEST "))

    def test_callback_timestamp(self):
        log = self.check_event("event=MESH_EVENT_STARTED")
        self.assertRegex(log, rb"event=MESH_EVENT_STARTED .*logged_ms=\d+")

@unittest.skipUnless(os.getenv("RADIO_LOGS"), "RADIO_LOGS=K04-K06 ham günlük dizini")
class HardwareTests(unittest.TestCase):
    """Başarılı donanım akışında beklenen işaretler, kabul ölçümünü T03b yapar."""
    def trace(self, code, node):
        from pathlib import Path
        return (Path(os.environ["RADIO_LOGS"]) / code / (node + ".log")).read_bytes()

    def test_move(self):
        data = self.trace("K04", "X")
        self.assertRegex(data, rb"event=MESH_EVENT_PARENT_CONNECTED .*layer=3 ")
        for event in (b"MOVE", b"esp_mesh_set_self_organized", b"esp_mesh_set_parent",
                      b"MESH_EVENT_PARENT_CONNECTED", b"CONFIRM"):
            self.assertRegex(data, b"event=" + event + rb" .*code=0 ")

    def test_unreachable(self):
        self.assertIn(recovery(self.trace("K05", "X")), ("unbroken", "restored"))

    def test_loss(self):
        self.assertEqual(recovery(self.trace("K06", "X"), loss=True), "restored")

    def test_probes(self):
        for node in ("X", "P"):
            data = self.trace("K04", node)
            for event in (b"REQUEST", b"REPLY"):
                self.assertRegex(data, b"event=" + event + rb" .*code=0 .*seq=\d+")
        self.assertIn(b"event=REPLY_TX ", self.trace("K04", "R"))


def recovery(trace, loss=False):
    rows = [dict(token.split(b"=", 1) for token in line.split() if b"=" in token)
            for line in trace.splitlines()]
    events = [row.get(b"event") for row in rows]
    if b"MOVE" not in events or b"RETURN" not in events or events.index(b"MOVE") >= events.index(b"RETURN"):
        return
    move = rows[events.index(b"MOVE")]
    old = move.get(b"parent")
    if not old or rows[events.index(b"RETURN")].get(b"peer") != old:
        return
    during = rows[events.index(b"MOVE")+1:events.index(b"RETURN")]
    if loss:
        confirmations = [i for i, r in enumerate(during)
                         if r.get(b"event") == b"CONFIRM" and r.get(b"parent") == move.get(b"peer")]
        if not confirmations or not any(
            r.get(b"event") == b"MESH_EVENT_PARENT_DISCONNECTED" and r.get(b"peer") == move.get(b"peer")
            for r in during[confirmations[0]+1:]
        ):
            return
    after = rows[events.index(b"RETURN")+1:]
    calls = [i for i, r in enumerate(after) if r.get(b"event") == b"esp_mesh_set_parent"]
    if not calls:
        return
    selection = after[calls[0]]
    if selection.get(b"code") != b"0" or selection.get(b"peer") != old:
        return
    later = after[calls[0]+1:]
    restored = [i for i, r in enumerate(later) if r.get(b"event") == b"RESTORED"
                and r.get(b"parent") == old and r.get(b"code") == b"0"]
    if not restored:
        return
    later = later[:restored[0]]
    if any(r.get(b"event") == b"MESH_EVENT_PARENT_CONNECTED" and
           r.get(b"parent") == r.get(b"peer") == old for r in later):
        return "restored"
    relevant = during + after[:calls[0]+1] + later
    if not loss and not any(r.get(b"event") in (
        b"MESH_EVENT_PARENT_DISCONNECTED", b"MESH_EVENT_PARENT_CONNECTED"
    ) for r in relevant):
        return "unbroken"


class RadioBoundary(unittest.TestCase):

    def test_mesh_has_no_wifi_config_reads(self):
        source = (mesh002.SRC / "firmware/src/mesh002/radio.rs").read_text()
        self.assertEqual(source.count("esp_wifi_get_config("), 0)


class RecoveryTests(unittest.TestCase):
    move = b"event=MOVE parent=001122334455 peer=001122334466 code=0\n"
    confirm = b"event=CONFIRM parent=001122334466 code=0\n"
    disconnect = b"event=MESH_EVENT_PARENT_DISCONNECTED peer=001122334466 code=8\n"
    back = b"event=RETURN peer=001122334455 code=0\n"
    select = b"event=esp_mesh_set_parent peer=001122334455 code=0\n"
    connected = b"event=MESH_EVENT_PARENT_CONNECTED parent=001122334455 peer=001122334455 code=0\n"
    restored = b"event=RESTORED parent=001122334455 code=0\n"

    def test_return_alone(self):
        self.assertIsNone(recovery(self.move + self.back))

    def test_unbroken(self):
        self.assertEqual(recovery(self.move + self.back + self.select + self.restored), "unbroken")

    def test_loss(self):
        self.assertEqual(recovery(self.move + self.confirm + self.disconnect + self.back + self.select + self.connected + self.restored, True), "restored")

    def test_order(self):
        self.assertIsNone(recovery(self.move + self.select + self.back + self.restored))

    def test_selection_error(self):
        self.assertIsNone(recovery(self.move + self.back + self.select.replace(b"code=0", b"code=1") + self.restored))


    def test_wrong_bssid(self):
        self.assertIsNone(recovery(self.move + self.back + self.select.replace(b"4455", b"4466") + self.restored))

    def test_loss_order(self):
        self.assertIsNone(recovery(self.move + self.confirm + self.back + self.disconnect + self.select + self.connected + self.restored, True))

    def test_wrong_reconnect(self):
        self.assertIsNone(recovery(self.move + self.confirm + self.disconnect + self.back + self.select + self.connected.replace(b"4455", b"4466") + self.restored, True))

    def test_restored_required(self):
        self.assertIsNone(recovery(self.move + self.back + self.select))

    def test_disconnect_not_unbroken(self):
        self.assertIsNone(recovery(self.move + self.disconnect + self.back + self.select + self.restored))
