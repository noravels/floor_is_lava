"""002 deneyleri için ESP32-S3 paketleme ve emülasyon."""
import argparse
import csv
import hashlib
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import time
import re
from dataclasses import dataclass
from itertools import product

SRC = Path(__file__).resolve().parents[1]
EMU = Path.home() / ".local/opt/esp-emu-1.5.0/esp-emu-1.5.0-aarch64-apple-darwin/esp-emu"
IDF_PART = SRC / ".embuild/espressif/esp-idf/v5.5.5/components/partition_table/gen_esp32part.py"
BASE = SRC / "target/mesh002/esp-emu/001"
FLASH = ["--flash_mode", "dio", "--flash_freq", "80m", "--flash_size", "2MB"]
TOOL = [sys.executable, "-m", "esptool", "--chip", "esp32s3"]


def fits(size, capacity):
    return size <= capacity


def execute(args, **kwargs):
    print(shlex.join(map(str, args)), flush=True)
    subprocess.run(args, check=True, **kwargs)


def build_image(work, table, output, *, baseline_overflow=False):
    decoded = output.with_suffix(".csv")
    execute([sys.executable, IDF_PART, table, decoded])
    with decoded.open() as stream:
        factory, = [row for row in csv.reader(stream) if row[1:3] == ["app", "factory"]]
    capacity = int(factory[4][:-1]) * {"K": 1024, "M": 1024**2}[factory[4][-1]]
    app = work / "app.bin"
    size = app.stat().st_size
    print(f"{output.name} app={size} factory={capacity}")
    overflow = not fits(size, capacity)
    if int(factory[3], 0) != 0x10000 or overflow != baseline_overflow:
        raise ValueError("Beklenmeyen factory ofseti veya uygulama boyutu")
    execute([*TOOL, "merge_bin", "-o", output, *FLASH,
             "0", work / "bootloader.bin", "0x8000", table, "0x10000", app])


def check_boot(data, marker):
    if sum(line.startswith(b"rst:") for line in data.splitlines()) > 1:
        raise RuntimeError("ESP-EMU reset")
    if marker.encode() not in data:
        raise TimeoutError(f"Süre aşımı, {marker} görülmedi")


def run_emu(image, log, marker, timeout):
    with log.open("wb") as stream:
        execute([EMU, "--chip", "esp32s3", "--firmware", image,
                 "--timeout", f"{timeout}s", "--exit-on", marker],
                stdout=stream, stderr=subprocess.STDOUT)
    check_boot(log.read_bytes(), marker)
    print(f"{log.name} exit=0 marker={marker}")


def baseline():
    work = Path(os.getenv("MESH002_OUT", BASE))
    sums = SRC.parent / "docs/evidence/002/esp-emu/001/SHA256SUMS"
    for line in sums.read_text().splitlines():
        digest, name = line.split()
        path = BASE / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"001 özeti uyuşmuyor: {name}")
        if work != BASE:
            shutil.copy(path, work)
    execute([*TOOL, "elf2image", *FLASH, "-o", work / "app.bin", work / "firmware"])
    expanded = work / "expanded.bin"
    execute([sys.executable, IDF_PART, SRC / "tools/mesh002-emu.csv", expanded])
    for name, table, marker in (
        ("original", work / "partition-table.bin", "1097360 doesn't fit in partition length 1048576"),
        ("emu", expanded, "Returned from app_main()"),
    ):
        image = work / f"{name}.bin"
        build_image(work, table, image, baseline_overflow=name == "original")
        run_emu(image, image.with_suffix(".log"), marker, 30)


EXPERIMENT = BASE.parent / "002"


def boot(args):
    work = EXPERIMENT
    work.mkdir(parents=True, exist_ok=True)
    debug = SRC / "target/xtensa-esp32s3-espidf/debug"
    shutil.copy(debug / "bootloader.bin", work)
    execute([*TOOL, "elf2image", *FLASH, "-o", work / "app.bin", debug / "firmware"])
    table = work / "expanded.bin"
    execute([sys.executable, IDF_PART, SRC / "tools/mesh002-emu.csv", table])
    image = work / "emu.bin"
    build_image(work, table, image)
    run_emu(image, work / "boot.log", "MESH002_START", args.timeout)


def inspect_emu(args):
    execute([EMU, "--version"])
    execute([EMU, "--help"])


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(required=True)
    commands.add_parser("baseline").set_defaults(action=lambda args: baseline())
    commands.add_parser("inspect").set_defaults(action=inspect_emu)
    startup = commands.add_parser("boot")
    startup.add_argument("--timeout", type=int, default=30)
    startup.set_defaults(action=boot)
    args = parser.parse_args()
    args.action(args)


def stamp(line):
    return time.monotonic_ns() // 1_000_000, line


@dataclass
class Record:
    at: int
    fields: dict[str, str]


def parse_line(at, line):
    if line.startswith("MESH002 "):
        fields = dict(item.split("=", 1) for item in line.split()[1:])
        expected = ("run boot ms sta ap event role root parent layer mode code "
                    "phase src seq peer fixed logged_ms ssid").split()
        if set(fields) != set(expected) or len(line.split()) != len(expected) + 1:
            raise ValueError(f"{at} ms: eksik veya yinelenen alan")
        for key in ("sta", "ap", "root", "parent", "src", "peer"):
            if fields[key] and not re.fullmatch("[0-9a-fA-F]{12}", fields[key]):
                raise ValueError(f"{at} ms: {key}")
            fields[key] = fields[key].lower()
        for key in ("run", "boot", "phase", "seq"):
            if key == "seq" and not fields[key]:
                continue
            if not fields[key].isascii() or not fields[key].isdigit() or int(fields[key]) >= 2**32:
                raise ValueError(f"{at} ms: {key}")
        return Record(at, fields)


@dataclass
class Traffic:
    valid: dict[int, tuple[int, int]]
    late: int = 0
    duplicate: int = 0
    first_error: Record | None = None


def match_probes(records, run, phase, root, source):
    """Mac alım sırasında iki uç kaydını eşleştir. valid[seq] = (başlama, yanıt)."""
    result = Traffic({})
    begins = {}
    received = set()
    replied = set()
    seen = set()
    sent = set()
    for row in records:
        f = row.fields
        if f["run"] != str(run) or f["phase"] != str(phase):
            continue
        if f["src"] != source or not f["seq"]:
            continue
        at_root = f["event"] in ("REQUEST_RX", "REPLY_TX")
        if (f["sta"], f["peer"]) != ((root, source) if at_root else (source, root)):
            continue
        seq = int(f["seq"])
        if f["code"] != "0":
            result.first_error = result.first_error or row
            continue
        if f["event"] == "REQUEST_BEGIN":
            begins.setdefault(seq, row.at)
        elif f["event"] == "REQUEST" and seq in begins:
            sent.add(seq)
        elif f["event"] == "REQUEST_RX":
            received.add(seq)
        elif f["event"] == "REPLY_TX" and seq in received:
            replied.add(seq)
        elif f["event"] == "REPLY" and seq in sent:
            if seq in seen:
                result.duplicate += 1
                continue
            seen.add(seq)
            if row.at < begins[seq]:
                result.first_error = result.first_error or row
                continue
            if row.at - begins[seq] > 2000:
                result.late += 1
                continue
            result.valid[seq] = (begins[seq], row.at)
    result.valid = {seq: pair for seq, pair in result.valid.items() if seq in replied}
    return result


@dataclass
class Window:
    confirmed: int | None = None
    first_error: Record | None = None


def g03(records, run, phase, root, parents, *, start, limit=120000, anchored=False):
    """Tek evrede beklenen STA → parent STA eşlemesini sına.

    K06 P kapalı ve K09 için tek uç, diğer durumlarda iki uç verilir.
    Girdiler Mac alım sırasında, start ve limit milisaniye cinsinden.
    Pencere kanıtı yoksa confirmed None olur. İlk sapma ayrıca saklanır.
    """
    if not 1 <= len(parents) <= 2 or root in parents:
        return Window()
    rows = [r for r in records if start <= r.at <= start + limit
            and r.fields["run"] == str(run) and r.fields["sta"] in {root, *parents}]
    aps = {r.fields["sta"]: r.fields["ap"] for r in rows}
    identities = [*aps, *aps.values()]
    if not identities or "" in identities or len(set(identities)) != len(identities):
        return Window()
    boots = {}
    first_error = None
    stable = []
    first_confirmed = None

    def close_segment():
        nonlocal first_confirmed
        if first_confirmed is None:
            first_confirmed = _stable_window(stable, run, phase, root, parents).confirmed
        stable.clear()

    for row in rows:
        f = row.fields
        if boots.setdefault(f["sta"], f["boot"]) != f["boot"]:
            return Window(None, row)
        if f["event"] == "ROOT_ERROR":
            return Window(None, row)
        changed = f["event"] == "MESH_EVENT_ROOT_ADDRESS" and f["peer"] != root
        if f["phase"] != str(phase) and not changed:
            continue
        wrong_sample = f["event"] == "SAMPLE" and (
            (f["sta"] == root and f["layer"] != "1")
            or f["root"] != root or f["role"] != ("root" if f["sta"] == root else "node")
        )
        if changed or wrong_sample:
            close_segment()
            if anchored or first_confirmed is not None:
                return Window(None, row)
            first_error = first_error or row
            continue
        if f["event"] in ("MESH_EVENT_PARENT_DISCONNECTED", "MESH_EVENT_NO_PARENT_FOUND"):
            first_error = first_error or row
            close_segment()
            continue
        if f["event"] in ("SAMPLE", "MESH_EVENT_PARENT_CONNECTED", "MESH_EVENT_LAYER_CHANGE") and f["sta"] in parents:
            parent = parents[f["sta"]]
            if f["parent"] != aps.get(parent) or f["layer"] != ("2" if parent == root else "3"):
                first_error = first_error or row
                close_segment()
                continue
        if f["code"] != "0":
            first_error = first_error or row
        stable.append(row)
    close_segment()
    return Window(first_confirmed, first_error)


def _covers(times, first, end):
    # Yakın iki seri satırını iki saniyelik örnek saymamak için yarım dönem tolerans.
    inside = sorted(t for t in times if first - 1000 < t <= end)
    return (len(inside) >= 10 and end - inside[-1] < 1500
            and all(500 < b - a < 1500 for a, b in zip(inside, inside[1:])))


def _stable_window(rows, run, phase, root, parents):
    windows = []
    for source in parents:
        batches = []
        traffic = match_probes(rows, run, phase, root, source)
        for seq in traffic.valid:
            batch = [traffic.valid.get((seq + i) % 2**32) for i in range(10)]
            if all(batch):
                batches.append((batch[0][0], max(end for _, end in batch)))
        windows.append(batches)
    samples = {sta: set() for sta in {root, *parents}}
    for row in rows:
        if row.fields["event"] == "SAMPLE":
            samples[row.fields["sta"]].add(row.at)
    finish = None
    for pair in product(*windows):
        first = min(t for t, _ in pair)
        if max(t for t, _ in pair) - first >= 1000:
            continue
        end = max(t for _, t in pair)
        if all(_covers(times, first, end) for times in samples.values()):
            finish = end if finish is None else min(finish, end)
    return Window(finish)


if __name__ == "__main__":
    main()
