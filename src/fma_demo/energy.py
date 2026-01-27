"""Linux energy measurement using pyRAPL.

Intel RAPL (Running Average Power Limit) provides direct joule-level CPU energy
measurements on Linux systems with appropriate kernel support.

This module wraps pyRAPL to measure energy consumption of specific code blocks.
"""

from __future__ import annotations
from typing import Callable, Any

try:
    import pyRAPL
    PYRAPL_AVAILABLE = True
except ImportError:
    PYRAPL_AVAILABLE = False


def measure(func: Callable, events: list, label: str = "measurement") -> dict[str, Any] | None:
    """Measure energy consumption of a function using pyRAPL.
    
    Args:
        func: Function to measure (should accept events as argument)
        events: Input events to pass to function
        label: Label for this measurement
        
    Returns:
        Dictionary with energy measurements in joules, or None if pyRAPL unavailable
    """
    if not PYRAPL_AVAILABLE:
        return None
        
    try:
        # Setup pyRAPL measurement
        pyRAPL.setup()
        
        # Create measurement context
        measure_obj = pyRAPL.Measurement(label)
        
        # Start measurement
        measure_obj.begin()
        
        # Run the function
        result = func(events)
        
        # End measurement
        measure_obj.end()
        
        # Get results
        # pyRAPL returns energy in microjoules, convert to joules
        energy_uj = measure_obj.result.pkg[0]  # Package energy for CPU 0
        energy_j = energy_uj / 1_000_000.0
        
        return {
            "label": label,
            "energy_joules": energy_j,
            "energy_uj": energy_uj,
            "result": result
        }
        
    except Exception as e:
        print(f"[energy] pyRAPL measurement failed for {label}: {e}")
        return None


def is_available() -> bool:
    """Check if pyRAPL energy measurement is available on this system."""
    if not PYRAPL_AVAILABLE:
        return False
        
    try:
        pyRAPL.setup()
        return True
    except Exception:
        return False
