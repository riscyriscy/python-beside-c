"""MQTT topics, wildcards and binary payloads against a real broker (paho-mqtt 2.x).

Run: python3 mqtt_topics.py  (needs paho-mqtt 2.x and the mosquitto broker on PATH)
"""

from __future__ import annotations

import inspect
import queue
import shutil
import socket
import struct
import subprocess
import textwrap
import time
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

import paho.mqtt.client as mqtt
from paho.mqtt.enums import CallbackAPIVersion, MQTTProtocolVersion

API = CallbackAPIVersion.VERSION2
Inbox = queue.Queue[tuple[str, bytes]]
FILTERS = ["tlm100/+/temp", "tlm100/TLM100-0007/#", "tlm100/#", "tlm100/+"]
TOPICS = [
    "tlm100/TLM100-0007/temp",
    "tlm100/TLM100-0007/status/fw",
    "tlm100/TLM100-0008/temp",
    "tlm200/TLM200-0001/temp",
    "tlm100",
]
PROTOCOLS = {mqtt.MQTTv31: "MQTTv31", mqtt.MQTTv311: "MQTTv311", mqtt.MQTTv5: "MQTTv5"}
FMT = "<IhH"  # millisecond counter, temperature in 0.01 C, voltage in mV


@contextmanager
def broker() -> Iterator[int]:
    """Run mosquitto on a free port for the duration of the block."""
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = int(s.getsockname()[1])
    exe = shutil.which("mosquitto") or "mosquitto"
    proc = subprocess.Popen([exe, "-p", str(port)], stderr=subprocess.DEVNULL)
    try:
        for _ in range(50):  # wait until the port accepts connections
            try:
                socket.create_connection(("127.0.0.1", port), timeout=0.2).close()
                break
            except OSError:
                time.sleep(0.1)
        yield port
    finally:
        proc.terminate()
        proc.wait(timeout=5)


def listener(port: int, topic_filter: str, inbox: Inbox) -> mqtt.Client:
    def on_message(c: mqtt.Client, ud: Any, m: mqtt.MQTTMessage) -> None:
        inbox.put((m.topic, bytes(m.payload)))

    c = mqtt.Client(API)
    c.on_message = on_message
    c.connect("127.0.0.1", port)
    c.loop_start()
    c.subscribe(topic_filter, qos=1)
    time.sleep(0.3)  # let the SUBACK arrive before anything is published
    return c


def connect_result(port: int, protocol: MQTTProtocolVersion) -> str:
    results: queue.Queue[str] = queue.Queue()
    c = mqtt.Client(API, protocol=protocol)
    c.on_connect = lambda c, ud, flags, rc, props: results.put(str(rc))
    c.connect("127.0.0.1", port)
    c.loop_start()
    result = results.get(timeout=5)
    c.disconnect()
    c.loop_stop()
    return result


def main() -> None:
    default = inspect.signature(mqtt.Client.__init__).parameters["protocol"].default
    print("default protocol:", PROTOCOLS[default])
    payload = struct.pack(FMT, 123456, 2800, 3300)
    with broker() as port:
        for proto in (mqtt.MQTTv311, mqtt.MQTTv5):
            print(f"{PROTOCOLS[proto]}: connect result {connect_result(port, proto)}")
        inboxes = {f: Inbox() for f in FILTERS}
        clients = [listener(port, f, inboxes[f]) for f in FILTERS]
        pub = mqtt.Client(API)
        pub.connect("127.0.0.1", port)
        pub.loop_start()
        for t in TOPICS:
            pub.publish(t, payload, qos=1).wait_for_publish(5)
        time.sleep(0.5)
        print(f"payload: {len(payload)} bytes {payload.hex(' ')}")
        first: bytes = b""
        for f in FILTERS:
            got = []
            while not inboxes[f].empty():
                topic, raw = inboxes[f].get()
                got.append(topic)
                first = raw
            print(textwrap.fill(f"{f:22} {got}", 84, subsequent_indent=" " * 23))
        print("received and unpacked:", struct.unpack(FMT, first))
        try:
            pub.publish("tlm100/+/temp", payload)
        except ValueError as e:
            print("publish to a filter:", e)
        for c in (*clients, pub):
            c.disconnect()
            c.loop_stop()


if __name__ == "__main__":
    main()
