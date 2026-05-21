# SAFETY

Part of Hermes responsibillities and capabillities is to maintain a safety environment while working with pyrotehnic charges. 

This includes safety procedures that are widely known across SKA rocketry organization, so keep in mind, that while creating any device that might fire any pyrotehnic charge, turn valves, servos or control in any way any actuator you need to implement safety procedures in those devices!

Keep in mind that we work not only with pyrotechnics (which causes fire), but also with high pressures!

## 1. Pyrotechnic & Ignition Safety

Pyrotechnic charges are extremely sensitive to stray currents, static electricity, and software glitches.

- **Physical Arming (Shunts):** Every firing circuit must have a physical shunt (a jumper or key) that keeps the igniter leads shorted together until the final countdown.

- **Dual-Switch Logic:** Never use a single transistor to fire a charge. Use a high-side and a low-side switch in series. Both must be commanded "ON" simultaneously by the MCU to complete the circuit.

- **Galvanic Isolation:** Use optocouplers or relays to separate the sensitive logic (MCU) from the high-current firing battery.

- **No-Fire Current Testing:** Ensure that your continuity check circuit (used to see if the igniter is connected) passes a current significantly lower than the igniter's "no-fire" threshold (usually < 50mA).
  
## 2. High-Pressure System Safety

- **High-pressure gases store immense potential energy.** A failure here is equivalent to an explosion.

- **Remote Operation:** No human should be within the exclusion zone once a system is pressurized. All valves must be controllable via Hermes/MQTT.

- **Safety Factors:** All pressure vessels and plumbing must be rated for at least 1.5x to 2x the Maximum Expected Operating Pressure (MEOP).

- **Passive Relief Valves:** Every pressure section must include a mechanical burst disc or a spring-loaded relief valve that triggers automatically without needing software.

- **Leak Testing:** Perform "hydrostatic" tests (using water instead of gas) before the first live run to ensure integrity without the danger of gas expansion.


## 3. Firmware & Logic Safety

- **Software** is often the most common point of failure.

- **Deterministic State Machines:** Use strict state machines. A "Fire" command should only be valid if the system is explicitly in the "ARMED" state.

- **Watchdog Timers (IWDG):** Always enable the hardware watchdog. If the code freezes while a valve is opening, the MCU must reset and return the system to a safe state.

- **Power-On Reset (POR) Behavior:** Ensure that when the device boots up, all GPIO pins are initialized to a Safe State (Valves closed, igniters DISARMED) before any other logic runs.

- **Communication Timeout:** If the device loses MQTT connection to the ground station for more than X seconds, it should automatically enter a "Safe Mode" (e.g., close fuel valves).

## 4. Operational Procedures

- **The "Two-Man" Rule:** No arming or pressurization should occur without verification from at least two team members.

- **Checklists:** Never rely on memory. Use a printed pre-flight/pre-test checklist for every operation.

- **LOTO (Lock-Out Tag-Out):** If someone is working on the rocket, the arming keys must be in their pocket, not in the device.