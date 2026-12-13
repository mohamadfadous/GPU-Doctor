"""Read-only NVIDIA telemetry and configurable warning rules."""
from dataclasses import dataclass, asdict
import random

@dataclass
class Sample:
    name: str
    temperature: float | None
    utilization: float | None
    used_mb: float | None
    total_mb: float | None
    watts: float | None
    fan: float | None = None
    clock: float | None = None
    driver: str | None = None


def warnings(s, threshold=85):
    result = []
    if s.temperature is not None and s.temperature >= threshold:
        result.append(f'Temperature at or above configured threshold ({threshold} °C).')
    if s.used_mb is not None and s.total_mb and s.used_mb / s.total_mb >= .95:
        result.append('VRAM utilization is at least 95%.')
    return result


def demo():
    return Sample('SIMULATED GPU', random.randint(55, 88), random.randint(20, 99), random.randint(2000, 7900), 8192, random.randint(60, 150))


def read_gpu(index=0):
    import pynvml as n
    n.nvmlInit()
    try:
        h = n.nvmlDeviceGetHandleByIndex(index)
        def optional(fn):
            try: return fn()
            except n.NVMLError: return None
        name = n.nvmlDeviceGetName(h)
        if isinstance(name, bytes): name = name.decode()
        mem = optional(lambda: n.nvmlDeviceGetMemoryInfo(h))
        power = optional(lambda: n.nvmlDeviceGetPowerUsage(h))
        return Sample(name, optional(lambda: n.nvmlDeviceGetTemperature(h, n.NVML_TEMPERATURE_GPU)), optional(lambda: n.nvmlDeviceGetUtilizationRates(h).gpu), mem.used/1048576 if mem else None, mem.total/1048576 if mem else None, power/1000 if power is not None else None, optional(lambda: n.nvmlDeviceGetFanSpeed(h)), optional(lambda: n.nvmlDeviceGetClockInfo(h, n.NVML_CLOCK_GRAPHICS)), optional(lambda: n.nvmlSystemGetDriverVersion()))
    finally:
        n.nvmlShutdown()
