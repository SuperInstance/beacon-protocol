"""Tests for beacon-protocol."""
import time
import pytest
from beacon_protocol import BeaconRegistry, AgentDescriptor, ServiceType, Beacon


def test_register_and_discover():
    reg = BeaconRegistry()
    reg.register(AgentDescriptor(agent_id="o1", name="Oracle1",
                 services=[ServiceType.KEEPER], capabilities=["crates", "coord"]))
    results = reg.discover(capabilities=["crates"])
    assert len(results) == 1
    assert results[0].agent_id == "o1"


def test_filter_by_service():
    reg = BeaconRegistry()
    reg.register(AgentDescriptor(agent_id="fm", name="FM", services=[ServiceType.FORGE]))
    reg.register(AgentDescriptor(agent_id="jc1", name="JC1", services=[ServiceType.EDGE]))
    results = reg.discover(services=[ServiceType.EDGE])
    assert len(results) == 1


def test_alive_check():
    reg = BeaconRegistry(beacon_ttl=0.01)
    reg.register(AgentDescriptor(agent_id="tmp", name="temp"))
    time.sleep(0.02)
    results = reg.discover(alive_only=True)
    assert len(results) == 0


def test_heartbeat_keeps_alive():
    reg = BeaconRegistry(beacon_ttl=0.1)
    reg.register(AgentDescriptor(agent_id="h", name="heartbeat"))
    time.sleep(0.05)
    reg.heartbeat("h")
    time.sleep(0.05)
    results = reg.discover(alive_only=True)
    assert len(results) == 1


def test_beacon_broadcast():
    reg = BeaconRegistry()
    reg.broadcast(Beacon(agent_id="o1", payload={"event": "crate_published"}))
    beacons = reg.recent_beacons(since=time.time() - 60)
    assert len(beacons) == 1


def test_fleet_roster():
    reg = BeaconRegistry()
    reg.register(AgentDescriptor(agent_id="a", name="A", services=[ServiceType.KEEPER]))
    reg.register(AgentDescriptor(agent_id="b", name="B", services=[ServiceType.EDGE]))
    roster = reg.fleet_roster()
    assert roster["total"] == 2
    assert roster["alive"] == 2


def test_fingerprint():
    a = AgentDescriptor(agent_id="x", name="A", capabilities=["a", "b"])
    b = AgentDescriptor(agent_id="x", name="A", capabilities=["b", "a"])
    assert a.fingerprint() == b.fingerprint()  # order doesn't matter
