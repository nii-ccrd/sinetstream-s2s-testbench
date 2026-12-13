"""testbench/tracker/v2 policy shared by the device and the offline example."""
import os
from s2s_device import MotionStore, Recorder, SectorCache, UploadWorker


def mount_sd(card):
    """UiFlow2: mount the already initialized, single-owner 512-byte block device."""
    cache = SectorCache(card, sectors=64)
    os.mount(os.VfsFat(cache), "/sd")
    return cache


def open_tracker(root, topic, boot_id, is_connected, connect, *, experimental_t2=False):
    """One stable directory per S2S/Device/Profile. Keep it across restarts."""
    if not topic.startswith("s4s/v1/testbench/tracker/v2/"):
        raise ValueError("use the registered testbench/tracker/v2 topic")
    store = MotionStore(root, topic, boot_id, replay_order="newest_first",
                        experimental_t2=experimental_t2)
    # Re-association permits upload. Acquisition stays on, including during replay.
    recorder = Recorder(store, upload_trigger=is_connected)
    return recorder, UploadWorker(store, connect)
