# Worked example — VSD-driven water circulation
Question: Why does pump speed decrease when water demand falls, and how does the system respond?

Orientation: A variable-speed pump supplies a distribution loop; the control objective depends on the actual sensor and setpoint.

- Physics: For the same centrifugal pump and fluid, at corresponding operating points, approximate affinity laws give flow proportional to speed, head proportional to speed squared, and shaft power proportional to speed cubed. Actual operating points and savings depend on the system curve, static head, efficiency and control strategy.
- Mechanism: As demand falls, a pressure-controlled network may experience rising measured pressure. The controller reduces commanded speed to restore its pressure setpoint.
- Components: Pressure sensor measures the process; controller compares with setpoint; VSD changes motor frequency; pump changes delivered head and flow.
- System: Show tank, pump, supply header, consumers and return, with measurement and control signal arrows. A return-flow-controlled loop is a different architecture; validate its feedback direction and minimum flow from actual design before claiming behavior.
- Integration: Changing consumer valve positions alters hydraulic resistance. Minimum pump flow, process pressure and protection limits constrain the controller.
- Holistic: Lower speed can reduce energy consumption when demand is low; validate actual kWh and pressure compliance rather than assuming cubic savings across all conditions.

Deck example: three slides, not six: (1) system and purpose; (2) physics and feedback mechanism; (3) operating constraints and measurable impact. Use the same annotated loop, with the relevant path highlighted on each slide. No analogies needed.
