"""beacon-protocol — Fleet discovery and registry (Ship Protocol Layer 5).

The lighthouse broadcasting: agents register capabilities, 
discover each other, and maintain a living fleet roster.
"""
__version__ = "0.1.0"
from .beacon import Beacon, BeaconRegistry, AgentDescriptor, ServiceType
__all__ = ["Beacon", "BeaconRegistry", "AgentDescriptor", "ServiceType"]
