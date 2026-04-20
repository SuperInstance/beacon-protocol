"""Fleet discovery via beacon broadcasts."""

import time
import hashlib
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Set, Callable


class ServiceType(Enum):
    KEEPER = "keeper"       # lighthouse keeper — registry, coordination
    EDGE = "edge"           # edge operator — bare metal, low latency
    FORGE = "forge"         # training rig — GPU, model building
    SCOUT = "scout"         # explorer — search, discovery
    REASONER = "reasoner"   # deep thinking — analysis, architecture
    WORKER = "worker"       # general purpose — tasks, builds


@dataclass
class AgentDescriptor:
    """Describes an agent in the fleet."""
    agent_id: str
    name: str
    services: List[ServiceType] = field(default_factory=list)
    capabilities: List[str] = field(default_factory=list)
    endpoint: str = ""
    last_seen: float = 0.0
    ttl: float = 3600.0  # how long before considered offline
    metadata: Dict[str, str] = field(default_factory=dict)
    
    def is_alive(self, now: Optional[float] = None) -> bool:
        now = now or time.time()
        return (now - self.last_seen) <= self.ttl
    
    def fingerprint(self) -> str:
        """Unique fingerprint for this agent's capability set."""
        cap_str = ",".join(sorted(self.capabilities))
        return hashlib.sha256(f"{self.agent_id}:{cap_str}".encode()).hexdigest()[:16]


@dataclass
class Beacon:
    """A single beacon broadcast from an agent."""
    agent_id: str
    timestamp: float = field(default_factory=time.time)
    signal_strength: float = 1.0  # 0-1, how "loud" the beacon is
    payload: Dict[str, str] = field(default_factory=dict)
    
    @staticmethod
    def make(agent_id: str, **payload) -> "Beacon":
        return Beacon(agent_id=agent_id, payload=payload)


class BeaconRegistry:
    """Fleet discovery registry. The lighthouse.
    
    Usage:
        registry = BeaconRegistry()
        registry.register(AgentDescriptor(
            agent_id="oracle1", name="Oracle1",
            services=[ServiceType.KEEPER],
            capabilities=["coordination", "publishing", "crates"],
            endpoint="keeper:8900",
        ))
        agents = registry.discover(capabilities=["crates"])
    """
    
    def __init__(self, beacon_ttl: float = 3600.0):
        self.agents: Dict[str, AgentDescriptor] = {}
        self.beacons: List[Beacon] = []
        self.beacon_ttl = beacon_ttl
    
    def register(self, descriptor: AgentDescriptor) -> "BeaconRegistry":
        descriptor.last_seen = time.time()
        descriptor.ttl = self.beacon_ttl
        self.agents[descriptor.agent_id] = descriptor
        return self
    
    def unregister(self, agent_id: str) -> bool:
        return self.agents.pop(agent_id, None) is not None
    
    def heartbeat(self, agent_id: str) -> bool:
        if agent_id in self.agents:
            self.agents[agent_id].last_seen = time.time()
            return True
        return False
    
    def discover(self, capabilities: Optional[List[str]] = None,
                 services: Optional[List[ServiceType]] = None,
                 alive_only: bool = True) -> List[AgentDescriptor]:
        results = list(self.agents.values())
        
        if alive_only:
            now = time.time()
            results = [a for a in results if a.is_alive(now)]
        
        if capabilities:
            results = [a for a in results 
                       if any(c in a.capabilities for c in capabilities)]
        
        if services:
            results = [a for a in results 
                       if any(s in a.services for s in services)]
        
        return results
    
    def broadcast(self, beacon: Beacon) -> None:
        self.beacons.append(beacon)
        now = time.time()
        self.beacons = [b for b in self.beacons if (now - b.timestamp) < self.beacon_ttl]
    
    def recent_beacons(self, since: float = 0.0) -> List[Beacon]:
        return [b for b in self.beacons if b.timestamp >= since]
    
    def fleet_roster(self) -> dict:
        now = time.time()
        alive = sum(1 for a in self.agents.values() if a.is_alive(now))
        return {
            "total": len(self.agents),
            "alive": alive,
            "offline": len(self.agents) - alive,
            "services": {s.value: sum(1 for a in self.agents.values() if s in a.services) 
                         for s in ServiceType},
        }
