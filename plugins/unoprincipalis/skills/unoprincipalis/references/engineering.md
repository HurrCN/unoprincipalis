# Engineering and industrial subjects

Extra rules for machines, industrial processes, controls and automation, on top of the general framework.

## Reasoning

- Trace material, energy, information and control flows across the system boundary. Explain sensing, decisions, actuation and feedback.
- Distinguish normal operation, transients and failure modes when the difference matters.
- Connect behavior to performance, quality, reliability, safety, energy or cost, only where the causal link is real.
- State which design an explanation applies to. A different sensor location or control architecture can reverse the behavior.
- Never invent equipment internals, dimensions, wiring, control or safety logic, or manufacturer details. An engineer may act on them.

## Diagrams

- **Process:** show material and energy flow, instrumentation and feedback. Use P&ID notation only when verified.
- **Control:** keep the signal path separate from the process path, and show sensor, logic, actuator and setpoint.
- **Automation:** show PLC, HMI, SCADA, MES, signal direction, protocols, VLANs and trust boundaries only as far as they are relevant and verified. Separate logical and physical views when needed.
- **Cutaways and exploded views:** use verified references for actual internals; otherwise label the drawing as a generic principle diagram. Do not invent internal geometry or part counts. Never present a concept image as a certified drawing.

## Images

Prefer supplied drawings, photos and CAD, then verified manufacturer (OEM) references. Check model identity, relevant geometry and interfaces. In renders, favor physically plausible stainless steel and painted metal, with correct pipe and cable routing. Avoid sci-fi equipment.

## Checks

Verify physical connections, flow and signal directions, equations, units and component names against supplied or credible sources.
