<!-- Profile README draft. The repo must be named <username> exactly and be public.
     Keep it to one screen. Rules: references/profile-readme-teardown.md, Pass 2b in SKILL.md.
     The banner and the diagram are generated, not typed:
       python3 scripts/profile_assets.py --config assets/profile.json --out assets
       python3 scripts/profile_autotrack.py --user <user> --readme README.md --config assets/profile.json
     Then pin six repos — UI only, no API — and upload a 1280x640 social preview. -->

<div align="center">

<img src="assets/hero.svg" width="100%" alt="Tarakesh M K P — embedded systems and TinyML">

**Embedded systems and TinyML.** Firmware, on-device models, and the analysis that checks whether
they work — ESP32 sensing devices, built end to end.

[LinkedIn](https://www.linkedin.com/in/tarakeshmkp/) · [Live dashboard](https://tarakesh17.github.io/stock-helper/) · [All repositories](https://github.com/Tarakesh17?tab=repositories)

Open to embedded and firmware internships · Chennai, India

</div>

---

## Selected work

<!-- Three, no more. One line of what + why, then the numbers on their own line.
     A project without a working link is deleted, not softened. -->

- **[esp32-motor-fault-tinyml](https://github.com/Tarakesh17/esp32-motor-fault-tinyml)** — learns each
  motor's own vibration baseline on the ESP32, then alarms when the spectrum drifts. No cloud, no
  labelled fault dataset.  
  `300 Hz sampling` · `213 ms decision window` · `failure modes measured and published`
- **[wifi-csi-har](https://github.com/Tarakesh17/wifi-csi-har)** — device-free activity recognition
  from Wi-Fi channel state on an ESP32-S3, with an evaluation that leaks nothing across sessions.  
  `24-session dataset` · `leak-free split` · `browser replay dashboard`
- **[mini-aeb-warning-node](https://github.com/Tarakesh17/mini-aeb-warning-node)** — the perception
  half of an automatic emergency braking node: ultrasonic ranging, time-to-collision decisions and
  camera evidence on a Raspberry Pi.  
  `10 Hz perception` · `100 ms TTC decisions` · `narrated demo`

## More projects

<!-- Auto-tracked by .github/workflows/profile-autotrack.yml from repo descriptions.
     Do not edit between the markers — fix the repo description instead.
     `skip` in assets/profile.json keeps the three above out of this list. -->

<!-- RECENT_PROJECTS:START -->
<!-- RECENT_PROJECTS:END -->

## How the work fits together

<img src="assets/system.svg" width="640" alt="Sense, decide, prove — the loop behind every project">

## Skills

- **Firmware** — C · C++ · ESP-IDF · PlatformIO · FreeRTOS
- **Sensing and control** — I2C · SPI · UART · ADC · PID · FFT · windowed filtering
- **On-device ML** — feature windows · logistic regression · random forest · TinyML deployment
- **Analysis and tooling** — Python · NumPy · scikit-learn · OpenCV · Pillow · Git · GitHub Actions
- **Hardware** — ESP32 / ESP32-C6 / ESP32-S3 · Raspberry Pi · ADXL345 · MPU6050 · HC-SR04 · SSD1306

## Education

**Electronics and Communication Engineering** — Chennai Institute of Technology, class of 2029.

---

Chennai, India · [LinkedIn](https://www.linkedin.com/in/tarakeshmkp/) · projects MIT-licensed unless
their README says otherwise.
