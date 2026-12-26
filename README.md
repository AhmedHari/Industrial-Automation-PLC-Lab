# Industrial Automation / PLC Scan Lab

A purely software-based desktop sorting station model for learning PLC input images, deterministic scan cycles, edge detection, sequence control, fault latching and HMI indicators. The output bits are **virtual indicators**; no GPIO, PLC, motor, relay or industrial equipment is connected.

```mermaid
stateDiagram-v2
  [*] --> IDLE
  IDLE --> RUNNING: start edge and clear sensors
  RUNNING --> SORTING: part arrives
  SORTING --> RUNNING: part exits/count
  SORTING --> FAULT: software timeout
  RUNNING --> FAULT: simulated guard open
  IDLE --> FAULT: simulated guard open
  SORTING --> FAULT: simulated guard open
  FAULT --> IDLE: acknowledge when conditions clear
  RUNNING --> IDLE: stop
  SORTING --> IDLE: stop
```

## Run

```bash
python3 -m unittest -v
python3 controller.py
```

Python 3.10+, standard library. The result includes each scan's input image, state, virtual output bits, alarm and good/reject counters. The fictional station accepts one good and one rejected part, detects a modeled jam, acknowledges the fault without automatically starting, and then enters a simulated guard-open fault. See `IO-LIST.csv`, `demo-trace.json`, `evidence.txt`.

## Acceptance checks

- No motion indicator at startup.
- New start edge only; stop overrides a held start.
- Classification latched while part is in sorting state.
- Part counted once on exit edge.
- Timeout causes latched fault, outputs disabled.
- Fault acknowledgement does not automatically restart.

The timeout is measured in virtual scans, not wall-clock time. Real PLC scan timing, input/output hardware and actuation would need to be measured separately.

## Independent assignment

Create a truth table for start, stop and simulated guard state. Extend the simulator with a stuck photoeye diagnostic and a test, then explain the effect of input debounce and scan duration. Prepare an HMI mock showing state, alarms, counts and reset guidance. This is an offline exercise; do not map the model to real actuators.

## Limits and safety

This Python simulation is not IEC 61131-3 executable ladder logic, a real PLC/SCADA deployment, a machine safety controller, or a certified safety function. Software models cannot replace independently designed, validated safety-rated controls, risk assessments or qualified engineering. The project has no physical installation or field validation. AI-assisted code; repeat the independent assignment to demonstrate your own competence.
