# Worked examples

The same ladder on two unrelated subjects. Copy the reasoning, not the headings.

## A service question: the support queue

**Question:** Tickets rose only slightly, so why did waiting time jump?

**Orientation:** A support team is a queue. Work arrives unevenly, and each ticket takes a different time to resolve. Waiting depends on spare capacity, not on volume alone.

- **Fundamentals:** In the simplest one-server queue with random arrivals and random handling times, average waiting time is proportional to u ÷ (1 − u), where u is the share of time the server is busy. At 80% busy that factor is 4; at 90% it is 9. Real teams differ, but waiting still climbs steeply as spare capacity runs out.
- **Mechanism:** When agents are nearly always busy, a burst of tickets has no idle time to absorb it. The backlog carries over and delays everything behind it.
- **Parts:** Arrivals set the load, agents and handling time set the capacity, and priority rules decide who waits.
- **System:** Long waits prompt customers to send follow-ups, which add load. That feedback can keep the queue long after the first burst has passed.
- **Connections:** A product release, a confusing invoice or a new hire's training time all shift arrivals or capacity.
- **Whole:** A small cut in avoidable tickets can reduce waiting more than its size suggests. Check it with arrival and resolution timestamps, and rule out the alternative that tickets simply became harder.

**As a deliverable:** a one-page memo or two slides: the curve, labeled as a simple model, then the feedback loop with the point where intervention is cheapest.

## An engineering question: VSD-driven water circulation

**Question:** Why does pump speed decrease when water demand falls, and how does the system respond?

**Orientation:** A pump with a variable-speed drive (VSD) supplies a distribution loop. The control objective depends on the actual sensor and setpoint.

- **Fundamentals:** For the same centrifugal pump and fluid, at corresponding operating points, the approximate affinity laws give flow proportional to speed, head proportional to speed squared and shaft power proportional to speed cubed. Actual operating points and savings depend on the system curve, static head, efficiency and control strategy.
- **Mechanism:** As demand falls, a pressure-controlled network may see its measured pressure rise. The controller reduces the commanded speed to restore the pressure setpoint.
- **Parts:** The pressure sensor measures the process, the controller compares it with the setpoint, the VSD changes motor frequency, and the pump changes delivered head and flow.
- **System:** Show tank, pump, supply header, consumers and return, with measurement and control signal arrows. A return-flow-controlled loop is a different architecture; validate its feedback direction and minimum flow against the actual design before claiming behavior.
- **Connections:** Changing consumer valve positions alters hydraulic resistance. Minimum pump flow, process pressure and protection limits constrain the controller.
- **Whole:** Lower speed can reduce energy consumption when demand is low. Validate actual kWh and pressure compliance rather than assuming cubic savings in all conditions.

**As a deck:** three slides, not six. (1) System and purpose. (2) Physics and feedback mechanism. (3) Operating constraints and measurable impact. All three use the same annotated loop with the relevant path highlighted. No analogy is needed.
