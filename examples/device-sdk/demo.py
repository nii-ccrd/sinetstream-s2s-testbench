"""Offline, accelerated exercise of the real SDK with the Sport's own fixtures."""
import base64
import hashlib
import json
from pathlib import Path
import sys
import tempfile

HERE = Path(__file__).resolve().parent
PROFILE = HERE.parents[1] / "s4s/tracker/v2"
BOOT = "000000000000000000000088"
CUT = 600 * 101                         # 10 minutes, 100 IMU + 1 GPS each second
END = CUT + 120 * 101


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def load_kit(kit, clean):
    # Import only the three verified files, never code or bytecode beside them.
    lock = read(HERE / "sdk.lock.json")
    for name in ("s2s_device.py", "motion_batch.py", "motion_queue.py"):
        data = (kit / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != lock["sha256"][name]:
            raise ValueError("Device SDK SHA-256 mismatch: " + name)
        (clean / name).write_bytes(data)
    sys.dont_write_bytecode = True
    sys.path[:0] = [str(clean), str(HERE)]


def packets(topic, body, experimental):
    """Model only the receiver, including the isolated bench's T2 envelope."""
    if not experimental:
        yield topic, json.loads(body)
        return
    from motion_batch import senml
    assert topic == "s2s/bench/t2-v1/" + TOPIC
    envelope = json.loads(body)
    assert envelope["codec"] == "T2"
    data = base64.b64decode(envelope["data"], validate=True)
    count = 0
    while data:
        size = int.from_bytes(data[:2], "little")
        assert 0 < size <= len(data) - 2
        yield senml(data[2:2+size])
        data = data[2+size:]
        count += 1
    assert 1 <= count <= 4


class Receiver:
    def __init__(self, experimental):
        self.experimental = experimental
        self.saved = {}
        self.lost = None
        self.retried = False

    def publish(self, topic, body, qos):
        assert qos == 1
        if self.lost is not None:
            assert self.lost == (topic, body)
            self.retried = True
        for name, pack in packets(topic.decode(), body, self.experimental):
            assert name == TOPIC
            assert pack[0]["n"] == "meta/boot_id" and pack[0]["vs"] == BOOT
            assert pack[1] == IMU["payload"][1]
            indexes = [i for i, row in enumerate(pack) if row["n"] == "meta/seq"]
            assert 1 <= len(indexes) <= 20
            for i, end in zip(indexes, indexes[1:] + [len(pack)]):
                row = pack[i]
                seq = row["v"]
                utc, _, fields = sample(seq)
                assert row["bt"] * 1000 + round(row["t"] * 1000) == utc
                assert pack[i+1:end] == [dict(f, t=row["t"]) for f in fields]
                key = (name, BOOT, seq)
                assert (key in self.saved) == (self.lost is not None)
                self.saved[key] = utc
        if not self.retried:
            self.lost = (topic, body)
            raise OSError("simulated lost PUBACK after save")
        self.lost = None

    def disconnect(self):
        pass


IMU, FIX, NO_FIX = [read(PROFILE / "examples" / (name + ".json"))
                    for name in ("imu", "fix", "no-fix")]
TOPIC = IMU["topic"]
START = IMU["payload"][0]["bt"] * 1000


def sample(seq):
    second, index = divmod(seq, 101)
    if index < 100:
        fields = IMU["payload"][3:]
        return START + second * 1000 + index * 10, tuple(f["v"] for f in fields), fields
    # GPS has its own UTC, including when the receiver has no fix.
    fields = (FIX if second % 2 else NO_FIX)["payload"][3:]
    coords = tuple(round(f["v"] * 10**7) for f in fields[1:])
    return START + second * 1000 + 995, coords, fields


def exercise(root, experimental):
    from newest import open_tracker
    rx = Receiver(experimental)
    online = False
    rec, worker = open_tracker(root, TOPIC, BOOT, lambda: online, lambda: rx,
                               experimental_t2=experimental)
    store = rec.store

    def tick():
        rec.poll()
        worker.step()  # Deterministic test only. The board runs worker.run separately.

    def acquire(start, end):
        for n in range(start, end):
            utc, values, _ = sample(n)
            rec.record(utc, values)
            if n % 5 == 4:
                tick()

    acquire(0, CUT)
    assert not rx.saved and store.status()["pending_files"] > 0
    online = True
    tick()  # Pin this cut before recording new samples.
    acquire(CUT, END)
    assert rec.recording and rec.acquired == END and rx.retried
    delivered = [key[2] for key in rx.saved]
    # Only a prefix of the delivery is needed for the last 30 s.
    assert set(range(CUT - 3030, CUT)) <= set(delivered[:4000])
    assert min(delivered[:4000]) > 0
    rec.stop()
    for _ in range(END):
        if not store.pending():
            break
        tick()
    worker.close()
    status = store.status()
    assert not store.pending() and status["confirmed"] == END
    assert all(not status[k] for k in ("dropped", "unsaved", "damaged", "io_errors", "write_errors"))
    assert status["send_errors"] == 1
    # Check the whole generation, including records sent after rec.stop().
    order = [key[2] for key in rx.saved]
    assert sorted(order[:CUT]) == list(range(CUT))
    assert sorted(order[CUT:]) == list(range(CUT, END))
    print("T2" if experimental else "SenML", "first seq", delivered[0],
          "recent 3030 OK, PUBACK retry OK, confirmed", status["confirmed"], "pending 0")


if __name__ == "__main__":
    if len(sys.argv) != 2 or not __debug__:
        sys.exit("Run python3 -I demo.py /path/to/verified-kit (without -O)")
    with tempfile.TemporaryDirectory() as clean:
        load_kit(Path(sys.argv[1]), Path(clean))
        for experimental in (False, True):
            with tempfile.TemporaryDirectory() as root:
                exercise(root, experimental)
