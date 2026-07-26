# CPU Scheduling Simulator

A professional, modular Python desktop application that simulates and visualizes classic CPU scheduling algorithms in real time. It features an interactive, dynamic step-by-step simulation visualizer and a performance comparison matrix with graphical charts.

## Folder Structure

The project follows a standard, clean Python package design:

```text
e:\OS\
│
├── run.py                 # Main entry point to launch the GUI app
├── requirements.txt       # Project dependencies (matplotlib, numpy)
├── README.md              # User guide and architectural overview
│
├── cpu_scheduler/         # Main package
│   ├── __init__.py        # Clean package exposure
│   ├── models.py          # Data models (Process, SystemState)
│   ├── algorithms.py      # Core algorithms with step-by-step state logging
│   │
│   └── gui/               # GUI sub-package
│       ├── __init__.py    # GUI package exposure
│       ├── theme.py       # Styling and layout theme colors
│       ├── app.py         # Main dashboard layout and routing
│       ├── widgets.py     # Custom inputs, cards, tooltips
│       ├── gantt.py       # Dynamic Timeline Canvas
│       ├── comparison.py  # Matrix grid and Matplotlib charts
│       └── simulator.py   # State visualizer (Ready Queue, Job Queue, CPU & controls)
│
└── tests/                 # Test directory
    ├── __init__.py
    └── test_algorithms.py # Automated test suite for scheduling algorithms
```

---

## Features

1. **Algorithms Supported**:
   - First Come First Served (FCFS)
   - Shortest Job First (SJF) - Preemptive (SRTF) & Non-Preemptive
   - Priority Scheduling - Preemptive & Non-Preemptive (with toggleable priority direction)
   - Round Robin (RR) (with adjustable Time Quantum)

2. **Dynamic Step-by-Step Simulation Player**:
   - Run the simulation to prepare a step-by-step state timeline.
   - Use the playback controls (Play, Pause, Step Next, Step Back, Stop/Reset, Speed Slider) to watch the simulator run at your own pace.
   - Inspect the **CPU Active state**, **Ready Queue (FIFO)**, and **Job Queue (Unarrived)** dynamically updating at each clock cycle.
   - Watch the Gantt Chart grow cell-by-cell in real-time.

3. **Comparison Matrix**:
   - Run all algorithms side-by-side on your process set.
   - Compare Average Waiting Time, Average Turnaround Time, and Average Response Time in a clean grid.
   - Render a grouped bar chart using Matplotlib for graphical visualization.

---

## Getting Started

### Prerequisites

The project runs on Python 3 and requires `matplotlib` and `numpy`. Install dependencies using:

```bash
pip install -r requirements.txt
```

### Launching the Simulator

To start the simulator, run the root launcher script:

```bash
python run.py
```

### Running Tests

To run the automated algorithm verification suite, execute the following from the root directory:

```bash
python -m unittest discover -s tests
```
