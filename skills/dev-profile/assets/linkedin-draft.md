<!-- LinkedIn draft, built from the live profile on 11 Dec 2026.
     Replace <…> only with facts you can defend. Limits: headline 220, About 2,600. -->

## Headline (pick one, ≤220; first 65 chars matter most)

**A — recruiter search**
`ER&D Trainee @ Brakes India | ECE '29 @ CIT Chennai | ESP32 · TinyML · Embedded C · Python`

**B — engineering network**
`Embedded systems & TinyML | ER&D Trainee @ Brakes India | ESP32-C6 firmware, Python tooling | ECE @ CIT '29`

A is better for search. Current headline is `Trainee at Brakes India` (23 chars, zero keywords).

## About

> ER&D Trainee at Brakes India and an ECE undergraduate at Chennai Institute of Technology,
> building embedded systems that measure something real — then publishing the evidence.
>
> At CIT Build Club I shipped four public repos in a semester. A Morse telegraph on ESP32-C6 with
> dual DOT/DASH keys, live A-Z/0-9 decode on OLED and a two-way Telegram wire service (605 lines of
> firmware); and a self-balancing robot running an MPU6050 DMP at 100 Hz with cascaded balance and
> yaw PID. Both are on GitHub with wiring, config and test notes.
>
> With three teammates I built C³-ROVER for the IEEE Robotics Innovation Hackathon 2026 Grand
> Finale: a 4-wheel rover that docks off-grid using ESP-NOW instead of Wi-Fi or a cloud server.
> It held a stable link at ~18 m through two plasterboard walls, docked inside a 15 cm window with
> BLE zone detection plus dual VL53L0X ToF sensors, and ran ~50 minutes on a 2S 18650 pack — on a
> ₹3.5k bill of materials.
>
> My current focus is on-device fault detection: an ESP32 + ADXL345 that learns each motor's own
> vibration baseline and alarms on sustained drift, with no cloud and no labelled fault dataset.
>
> Stack: C/C++, ESP-IDF, PlatformIO, FreeRTOS on the device; Python, NumPy, OpenCV and scikit-learn
> on the host; FFT and classical signal processing in between.
>
> Looking for embedded / firmware internships where the hardware is real and the timeline is short.
>
> GitHub: https://github.com/Tarakesh17 · Email: <you@example.com>

~1,500 chars. Blocks 5 and 6 can be cut if you prefer shorter.

## Featured (3–6, strongest first)

1. `esp32-motor-fault-tinyml` — link, let the preview card render
2. C³-ROVER — **upload the demo video natively**, 9:16, captions, <60 s
3. `esp32-c6-self-balancing-robot` — link
4. Résumé PDF — keep, but not first
5. `stock-helper` live Pages dashboard — link

Today: one item (Résumé). No repo, no video.

## Experience

**ER&D Trainee** — Brakes India · Internship · Nov 2026 – Present · Padi, Chennai · On-site
<!-- TODO: 3 bullets, Action → method → result. Ask your supervisor what is shareable.
     Example shape: "Built <thing> in <tool>; cut <metric> from X to Y."
     Until there are real bullets, this entry is the most visible gap on the profile. -->

**Build Club Member (BCL-CIT-0042)** — Build Club, CIT · Part-time · Aug 2026 – Present
- Shipped two live repos in one semester: an ESP32-C6 Morse station (dual keys, OLED decode,
  700 Hz sidetone, Telegram wire service with offline fallback) and a self-balancing robot
  (MPU6050 DMP at 100 Hz, balance + yaw PID, auto-calibration, fall recovery).
- Debugged the failures that documentation skips: single-key timing, ArduinoJson 7 migration,
  button polarity variance, 5 GHz-only association, DMP init, clone IMU quirks, 5 V brownouts,
  motor deadband, PID oscillation.
- Took the team from zero to four public repositories with wiring and configuration docs.

**Student** — Chennai Institute of Technology · Sep 2025 – Present
Remove this entry. Education already covers it; a degree listed as a job adds nothing.

## Skills (order matters — first three show on the card)

1. Embedded Systems
2. ESP32 Microcontrollers
3. C++
4. Microcontrollers
5. Python
6. Internet of Things (IoT)
7. Robotics
8. Printed Circuit Board (PCB) Design
9. Proportional-Integral-Derivative (PID)
10. FreeRTOS
11. Signal Processing
12. Git

Remove: `Vibe Coding`, `AI Prompting`, and `Introduction to Programming Using Python C and C++`
(a course title, not a skill). That last one is currently occupying a slot.

## Education

Chennai Institute of Technology — B.E. Electronics and Communication Engineering, 2025–2029.
Add the CGPA only if it is strong. Certifications: keep real ones, drop course completions
that duplicate the degree.

## Before saving

- [ ] Headline replaced (A or B)
- [ ] About pasted, first 300 chars checked in the mobile preview
- [ ] Current role has real bullets or the entry stays empty on purpose
- [ ] "Student" experience entry removed
- [ ] Three bad skills removed, FreeRTOS / Signal Processing / Git added
- [ ] Featured: repo + native video + résumé, all links open
- [ ] Photo and name match GitHub (`Tarakesh M K P`)
- [ ] Custom URL `linkedin.com/in/tarakeshmkp` checked in a private window
- [ ] `python3 scripts/linkedin_audit.py <profile.txt>` returns no FAIL
