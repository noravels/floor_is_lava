import os
import subprocess
from argparse import Namespace
import unittest
from unittest.mock import patch

import mesh002


class PartitionTests(unittest.TestCase):
    def test_exact(self):
        self.assertTrue(mesh002.fits(1048576, 1048576))

    def test_overflow(self):
        self.assertFalse(mesh002.fits(1048577, 1048576))


class BootLogTests(unittest.TestCase):
    def test_reset_before_start(self):
        with self.assertRaisesRegex(RuntimeError, "reset"):
            mesh002.check_boot(b"rst:0x1\nrst:0xc\nMESH002_START\n", "MESH002_START")

    def test_timeout(self):
        with self.assertRaises(TimeoutError):
            mesh002.check_boot(b"rst:0x1\nCalling app_main()\n", "MESH002_START")


@unittest.skipUnless(os.getenv("TEST_002"), "TEST_002=1")
class BootTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        mesh002.boot(Namespace(timeout=30))

    def test_start(self):
        log = mesh002.EXPERIMENT / "boot.log"
        self.assertIn(b"MESH002_START", log.read_bytes())

    def test_uart_config(self):
        for setting in ("A auto", "B auto", "C root", "C node"):
            with self.subTest(setting=setting):
                self.check_uart(setting, "MESH002_CONFIG " + setting)

    def check_uart(self, setting, marker):
        work = mesh002.EXPERIMENT
        result = subprocess.run([
            mesh002.EMU, "--chip", "esp32s3", "--firmware", work / "emu.bin",
            "--timeout", "5s", "--inject-on", "MESH002_START", "--inject", setting + r"\r",
            "--exit-on", marker,
        ], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=True)
        (work / ("uart-" + setting.replace(" ", "-") + ".log")).write_bytes(result.stdout)
        mesh002.check_boot(result.stdout, marker)
        self.assertNotIn(b"DO_NOT_ECHO", result.stdout)

    def test_uart_invalid(self):
        for setting in ("A root", "C auto", "C node DO_NOT_ECHO"):
            with self.subTest(setting=setting):
                self.check_uart(setting, "MESH002_INVALID")


class TraceTests(unittest.TestCase):
    def test_stamp(self):
        with patch("time.monotonic_ns", return_value=1234567890):
            self.assertEqual(mesh002.stamp("raw\r\n"), (1234, "raw\r\n"))

    def test_parse(self):
        record = mesh002.parse_line(987, self.line())
        self.assertIsNotNone(record)
        self.assertEqual((record.at, record.fields["ms"], record.fields["parent"]),
                         (987, "321", ""))
        self.assertIsNone(mesh002.parse_line(1, "MESH002_START"))

    def line(self):
        return ("MESH002 run=1 boot=7 ms=321 sta=240ac4000001 ap=240ac4000002 "
                "event=SAMPLE role=root root=240ac4000001 parent= layer=1 mode=auto "
                "code=0 phase=0 src= seq= peer= fixed=0 logged_ms=322 ssid=")

    def test_broken(self):
        for line in (self.line()[:-6], self.line() + " role=node",
                     self.line().replace("sta=240ac4000001", "sta=abc"),
                     self.line().replace("seq=", "seq=4294967296")):
            with self.assertRaises(ValueError):
                mesh002.parse_line(1, line)

    R, P, X = "240ac4000001", "240ac4000003", "240ac4000005"
    AP = {R: "240ac4000002", P: "240ac4000004", X: "240ac4000006"}

    def row(self, at, sta, event="SAMPLE", **updates):
        record = mesh002.parse_line(at, self.line())
        if sta != self.R:
            record.fields.update(role="node", layer="2", parent=self.AP[self.R])
        record.fields.update(sta=sta, ap=self.AP[sta], event=event, **updates)
        return record

    def probe(self, src, seq=1, start=0, delay=50):
        rows = []
        for event in ("REQUEST_BEGIN", "REQUEST", "REQUEST_RX", "REPLY_TX", "REPLY"):
            root = event in ("REQUEST_RX", "REPLY_TX")
            at = start + (delay if event == "REPLY" else len(rows))
            rows.append(self.row(at, self.R if root else src, event,
                                 src=src, seq=str(seq), peer=src if root else self.R))
        return rows

    def match(self, rows):
        return mesh002.match_probes(rows, 1, 0, self.R, self.X)

    def test_2000(self):
        self.assertEqual(self.match(self.probe(self.X, delay=2000)).valid, {1: (0, 2000)})

    def test_2001(self):
        traffic = self.match(self.probe(self.X, delay=2001))
        self.assertEqual((traffic.valid, traffic.late), ({}, 1))

    def test_duplicate(self):
        rows = self.probe(self.X)
        traffic = self.match(rows + [mesh002.Record(2200, rows[-1].fields)])
        self.assertEqual((traffic.valid, traffic.late, traffic.duplicate), ({1: (0, 50)}, 0, 1))

    def test_repeat_begin(self):
        rows = self.probe(self.X, delay=2001)
        rows.insert(-1, mesh002.Record(100, rows[0].fields))
        self.assertFalse(self.match(rows).valid)

    def test_phase(self):
        rows = self.probe(self.X)
        rows[-1].fields["phase"] = "1"
        self.assertFalse(self.match(rows).valid)

    def test_run(self):
        rows = self.probe(self.X)
        rows[-1].fields["run"] = "2"
        self.assertFalse(self.match(rows).valid)

    def test_peer(self):
        for key in ("peer", "sta"):
            rows = self.probe(self.X)
            rows[-1].fields[key] = self.P
            self.assertFalse(self.match(rows).valid)

    def test_missing_request(self):
        rows = self.probe(self.X)
        del rows[1]
        self.assertFalse(self.match(rows).valid)

    def test_send_error(self):
        rows = self.probe(self.X)
        rows[1].fields["code"] = "16395"
        rows[3].fields["code"] = "-1"
        traffic = self.match(rows)
        self.assertEqual((traffic.valid, traffic.first_error), ({}, rows[1]))

    def test_root_trace(self):
        for missing in (2, 3):
            rows = self.probe(self.X)
            del rows[missing]
            self.assertFalse(self.match(rows).valid)

    def trace(self, count=10, offset=0):
        rows = []
        for n in range(count):
            at = n * 1000 + offset
            rows.extend(self.row(at, sta) for sta in self.AP)
            for src in (self.P, self.X):
                rows.extend(self.probe(src, n + 1, at))
        return sorted(rows, key=lambda r: r.at)

    def window(self, rows, **kwargs):
        parents = kwargs.pop("parents", {self.X: self.R, self.P: self.R})
        return mesh002.g03(rows, 1, 0, self.R, parents, start=0, **kwargs)

    def test_ten(self):
        self.assertEqual(self.window(self.trace()).confirmed, 9050)

    def test_nine(self):
        rows = self.trace()
        rows.pop()
        self.assertIsNone(self.window(rows).confirmed)

    def test_consecutive(self):
        rows = [r for r in self.trace(11) if r.fields["seq"] != "5"]
        self.assertIsNone(self.window(rows).confirmed)

    def test_deadline(self):
        for limit in (60000, 120000):
            self.assertEqual(self.window(self.trace(offset=limit-9050), limit=limit).confirmed,
                             limit)
            self.assertIsNone(self.window(self.trace(offset=limit-9049), limit=limit).confirmed)

    def test_missing_sample(self):
        rows = self.trace()
        del rows[13]
        self.assertIsNone(self.window(rows).confirmed)

    def test_second_root(self):
        rows = self.trace()
        rows[14].fields["role"] = "root"
        self.assertEqual(self.window(rows, anchored=True), mesh002.Window(None, rows[14]))

    def test_changed_root(self):
        rows = self.trace()
        rows[14].fields["root"] = self.P
        self.assertEqual(self.window(rows, anchored=True), mesh002.Window(None, rows[14]))

    def test_reset(self):
        rows = self.trace()
        rows[17].fields["boot"] = "8"
        self.assertEqual(self.window(rows), mesh002.Window(None, rows[17]))

    def test_parent(self):
        rows = self.trace()
        rows[14].fields["parent"] = self.R
        self.assertEqual(self.window(rows), mesh002.Window(None, rows[14]))

    def test_chain(self):
        rows = self.trace()
        parents = {self.P: self.R, self.X: self.P}
        for row in rows:
            if row.fields["sta"] == self.X:
                row.fields.update(parent=self.AP[self.P], layer="3")
        self.assertEqual(self.window(rows, parents=parents).confirmed, 9050)
        rows[15].fields["layer"] = "2"
        self.assertIsNone(self.window(rows, parents=parents).confirmed)

    def test_separate(self):
        rows = [r for r in self.trace(20) if not r.fields["src"]
                or r.fields["src"] == (self.P if r.at < 10000 else self.X)]
        self.assertIsNone(self.window(rows).confirmed)

    def test_samples_outside(self):
        rows = [r for r in self.trace(20) if (r.fields["event"] == "SAMPLE") == (r.at >= 10000)]
        self.assertIsNone(self.window(rows).confirmed)

    def test_recovered(self):
        rows = self.trace(11)
        rows[1].fields["parent"] = ""
        self.assertEqual(self.window(rows, anchored=True).confirmed, 10050)

    def test_election(self):
        rows = self.trace(11)
        rows[1].fields.update(role="root", root=self.P)
        self.assertEqual(self.window(rows).confirmed, 10050)

    def test_root_layer(self):
        rows = self.trace()
        rows[0].fields["layer"] = "2"
        self.assertIsNone(self.window(rows).confirmed)

    def test_root_event(self):
        rows = self.trace()
        rows.append(self.row(9100, self.X, "ROOT_ERROR", phase="1"))
        self.assertIsNone(self.window(rows).confirmed)

    def test_root_after_g03(self):
        rows = self.trace(21)
        rows[13*10].fields["root"] = self.P
        self.assertIsNone(self.window(rows).confirmed)

    def test_disconnect(self):
        rows = self.trace()
        rows.insert(65, self.row(4999, self.X, "MESH_EVENT_PARENT_DISCONNECTED"))
        self.assertIsNone(self.window(rows).confirmed)

    def test_first_sdk_error(self):
        rows = self.trace()
        rows[5].fields["code"] = "16395"
        self.assertEqual(self.window(rows), mesh002.Window(None, rows[5]))

    def test_identity(self):
        rows = self.trace()
        for row in rows:
            if row.fields["sta"] == self.P:
                row.fields["ap"] = self.AP[self.X]
        self.assertIsNone(self.window(rows).confirmed)

    def test_sample_hole(self):
        rows = self.trace()
        rows[13*4].at = 3001
        rows.sort(key=lambda row: row.at)
        self.assertIsNone(self.window(rows).confirmed)

    def test_negative_duration(self):
        rows = self.probe(self.X)
        rows[-1].at = -1
        self.assertFalse(self.match(rows).valid)

    def test_one_node(self):
        rows = self.trace()
        only_x = [r for r in rows if self.P not in (r.fields["sta"], r.fields["src"])]
        self.assertEqual(self.window(only_x, parents={self.X: self.R}).confirmed, 9050)
        self.assertIsNone(self.window(only_x).confirmed)
        self.assertIsNone(self.window(rows, parents={self.R: self.R}).confirmed)
        self.assertIsNone(self.window(rows, parents={}).confirmed)

    def test_missing_tail_sample(self):
        rows = self.trace()
        for row in rows:
            if row.fields["seq"] == "10" and row.fields["event"] == "REPLY":
                row.at = 11000
        self.assertIsNone(self.window(rows).confirmed)
        rows.extend(self.row(10000, sta) for sta in self.AP)
        rows.sort(key=lambda row: row.at)
        self.assertEqual(self.window(rows).confirmed, 11000)

    def test_root_after_disconnect(self):
        rows = self.trace(22)
        changed = rows[13 * 10]
        changed.fields["root"] = self.P
        rows.insert(13 * 10, self.row(9500, self.X, "MESH_EVENT_PARENT_DISCONNECTED"))
        self.assertEqual(self.window(rows), mesh002.Window(None, changed))

    def test_root_address_between_samples(self):
        rows = self.trace(12)
        changed = self.row(9500, self.X, "MESH_EVENT_ROOT_ADDRESS", peer=self.P)
        rows.insert(13 * 10, changed)
        self.assertEqual(self.window(rows), mesh002.Window(None, changed))
        changed.at = 500
        rows.sort(key=lambda row: row.at)
        self.assertEqual(self.window(rows).confirmed, 10050)


class InspectTests(unittest.TestCase):
    def test_inspect(self):
        with patch("sys.argv", ["mesh002.py", "inspect"]), patch("subprocess.run") as run:
            mesh002.main()
        self.assertEqual([call.args[0] for call in run.call_args_list],
                         [[mesh002.EMU, "--version"], [mesh002.EMU, "--help"]])
