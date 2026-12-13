# GPU Doctor 2.0

A Python dashboard for read-only NVIDIA GPU telemetry and local system monitoring. Built with Streamlit, NVIDIA NVML and psutil.

## Features
- Live GPU temperature, utilization, VRAM, power, optional fan speed and clock readings
- Local CPU and RAM utilization
- Separate time-series charts and bounded 600-sample history
- Configurable temperature and memory warnings, sustained heat and temperature-rise signals
- CSV telemetry and JSON session summaries
- Simulated GPU mode for systems without NVIDIA hardware (CPU/RAM remain real)
- Unit tests and GitHub Actions workflow

## Quick start
Python 3.12 recommended. For live mode install a compatible NVIDIA driver.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
Select Live NVIDIA in the sidebar. Unsupported sensor readings display as unavailable.

## Architecture
`gpu_doctor.py` collects GPU readings; `analysis_engine.py` implements independent rules and summaries; `app.py` handles visualization and session history. NVML is initialized and shut down for each live sample. No hardware settings are modified.

## Tests
```sh
python -m unittest discover -s tests -v
```

## Limitations
This is a monitoring tool, not a hardware health certification or benchmark. Rules are heuristic and use available samples, not fixed elapsed time. No stress testing, AMD/Intel GPU support, or C++ module is included. Live mode measures the machine running Streamlit, not a remote browser's hardware. Version 1 was observed running on an RTX 4050 Laptop GPU; version 2 requires live verification. Unit tests do not exercise actual hardware.
