# ☀️ SolarShield AI
### AI-assisted solar-panel monitoring and predictive-maintenance project

**Team:** ZentIQ  
**Event:** Fusion Hardware Hackathon  
**Theme:** Renewable Energy and Power  
**Problem statement:** Dusty solar panel loses output  
**Institution in project report:** KPR Institute of Engineering and Technology

---

## 1. Project overview

SolarShield AI is a student project exploring affordable monitoring of solar-panel operating conditions and the early identification of possible performance losses associated with dust or surface obstructions.

The project concept combines an ESP32-based IoT prototype, a Python Flask application, data analysis, and a machine-learning workflow. The intended dashboard can present panel readings and support maintenance decisions.

> **Implementation status:** The ESP32 firmware currently included in this repository is an **LDR-only prototype**. It measures an analog light reading and sends telemetry over Wi-Fi. The currently shared firmware does **not** measure panel voltage, current, or electrical power because an INA219 sensor is not implemented in this firmware. The broader voltage/current and predictive-maintenance functions described in the proposal and presentation should be treated as proposed or under development unless separately demonstrated by working source code and test results.

## 2. Problem statement

Dust, dirt, and surface obstacles can reduce the light reaching a solar panel and may contribute to lower energy generation. Small-scale users need an affordable way to observe operating conditions and identify when a panel may require inspection or cleaning.

## 3. Project objectives

- Monitor environmental conditions around a solar-panel prototype.
- Collect and transmit sensor readings using an ESP32 and Wi-Fi.
- Develop a web-based interface for viewing system information.
- Explore comparing expected and observed performance using data analysis and machine learning.
- Support timely inspection and cleaning recommendations as the project develops.
- Keep the prototype affordable; the submitted proposal sets a target hardware budget of ₹1,000.

## 4. Current hardware prototype

The shared firmware documents the following hardware configuration:

| Component | Current role |
|---|---|
| ESP32 development board | Reads the sensor and communicates over Wi-Fi |
| LDR light sensor | Provides an analog light-intensity reading |
| Breadboard and jumper wires | Prototype connections |
| Mini solar panel | Demonstration setup shown in the prototype photographs |

### LDR wiring used by the firmware

| LDR module pin | ESP32 connection |
|---|---|
| VCC | 3.3V |
| GND | GND |
| AO | GPIO 34 |

The LDR reading is a 12-bit ADC value (0–4095), not a calibrated lux measurement.

**Hardware scope clarification:** The project presentation/report lists an INA219 module as part of the proposed design. However, the shared firmware explicitly states that INA219 is not used and sends voltage/current/power fields as zero with availability flags set to false. Do not describe those electrical measurements as implemented based on this firmware alone.

## 5. Current firmware features

- Configures the ESP32 analog input on GPIO 34.
- Takes eight LDR samples and averages them.
- Samples approximately every three seconds.
- Connects to Wi-Fi.
- Sends a JSON telemetry payload using HTTP POST.
- Prints the sensor reading and HTTP response to the Serial Monitor.

### Telemetry fields

The firmware sends `device_id`, `panel_id`, `light_intensity`, `voltage`, `current`, `power`, `voltage_available`, `current_available`, `sensor_status`, `mode`, `firmware_version`, and `uptime_ms`.

For the current LDR-only firmware, voltage, current, and power are transmitted as zero; `voltage_available` and `current_available` are false; and `sensor_status` is `LDR_ONLY`.

## 6. Software stack represented by the shared files

- **Firmware:** C/C++ using the ESP32 Arduino framework
- **Connectivity:** ESP32 Wi-Fi and HTTP
- **Backend entry point:** Python and Flask (`app.py`)
- **Numerical/data/ML dependencies:** NumPy, pandas, scikit-learn, and joblib
- **Database:** SQLite is referenced by the application configuration and bootstrap code
- **Deployment configuration:** Render blueprint (`render.yaml`) with Gunicorn

The Flask entry point imports modules from `ai/` and `backend/`, and registers a backend API blueprint. Those supporting Python modules were not among the files shared for this package. The folders are included as placeholders to show the expected project layout; they are **not complete source implementations**. Consequently, the Flask application cannot be considered independently runnable from this repository until the missing modules and any required frontend assets are added.

## 7. System workflow

1. The LDR senses the surrounding light level.
2. The ESP32 samples and averages the analog reading.
3. The ESP32 connects to the configured Wi-Fi network.
4. The firmware sends telemetry to the configured Flask endpoint (`POST /api/readings`).
5. The planned backend/dashboard workflow can store, analyze, and display incoming readings.
6. Expected-versus-observed power analysis and predictive maintenance are future/in-progress capabilities until the corresponding sensor and backend implementations are supplied and validated.

See `Circuit_Diagram/solarshield_system_flowchart.png` for the project workflow diagram.

## 8. Repository structure

```text
SolarShield-AI/
├── ESP32_Code/
│   └── SolarShield_AI_3.0.ino
├── Project_Images/
│   ├── esp32_ldr_prototype.webp
│   ├── prototype_hardware.jpg
│   └── prototype_dashboard.jpg
├── Circuit_Diagram/
│   └── solarshield_system_flowchart.png
├── Documentation/
│   ├── SolarShield_AI_Project_Report.docx
│   └── SolarShield_AI_Hackathon_Presentation.pptx
├── Demo/
│   └── SolarShield_AI_Demo.mp4
├── ai/                 # Required supporting source not included in shared files
├── backend/            # Required supporting source not included in shared files
├── templates/          # Add frontend templates if applicable
├── static/             # Add frontend assets if applicable
├── app.py
├── config.py
├── requirements.txt
├── render.yaml
├── run_solarshield.bat
└── README.md
```

## 9. Run the ESP32 firmware

1. Install the Arduino IDE and ESP32 board support package.
2. Open `ESP32_Code/SolarShield_AI_3.0.ino`.
3. Replace `YOUR_WIFI_SSID` and `YOUR_WIFI_PASSWORD` with local values.
4. Replace `YOUR_SERVER_IP` in `SERVER_URL` with the address of the computer hosting the Flask API.
5. Connect the LDR module to 3.3V, GND, and GPIO 34 as shown above.
6. Select the correct ESP32 board and serial port, then upload the sketch.
7. Open Serial Monitor at **115200 baud**.

Do not commit real Wi-Fi credentials, private IP addresses, API keys, or other secrets.

## 10. Run the Python application (after completing the missing modules)

The uploaded Python entry point expects the following modules to exist:

- `ai/generate_dataset.py`
- `ai/predict.py`
- `ai/train_model.py`
- `backend/database.py`
- `backend/routes.py`
- `backend/sensor_processor.py`

After adding the actual project source files, create a virtual environment and install dependencies:

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements.txt
python app.py
```

The Windows helper `run_solarshield.bat` can also be used after the complete backend source has been added. The expected local address is `http://127.0.0.1:5000` (subject to the configured port).

## 11. Deployment

`render.yaml` describes a Python web service launched with Gunicorn. Deployment will require all imported `ai/` and `backend/` modules to be present, plus any templates/static files and data assets required by the application. The configuration notes that a free hosted instance may use an ephemeral filesystem, so SQLite data may not persist across restarts or redeployments.

## 12. Documentation and media

- `Documentation/` contains the submitted project report and hackathon presentation.
- `Project_Images/` contains prototype and dashboard photographs.
- `Circuit_Diagram/` contains the project flowchart supplied with the project materials.
- `Demo/` contains the supplied demonstration video.

The presentation/report describe the broader proposed system. Refer to the implementation-status note above when distinguishing planned functions from the currently shared firmware.

## 13. Future development

- Integrate and validate voltage/current sensing if required by the final hardware design.
- Complete the Flask API, database, sensor-processing, and ML modules.
- Validate model predictions using real hardware measurements and documented test data.
- Add dashboard charts, alerts, and maintenance recommendations backed by tested logic.
- Consider persistent cloud storage and multi-panel support.

## 14. Team

**Team name:** ZentIQ  
**Hackathon:** Fusion Hardware Hackathon  
**Theme:** Renewable Energy and Power

Add the final member names, guide/mentor name, and any official team identifiers before making the repository public if required by the event.

## 15. Acknowledgement and references

This repository organizes the project materials shared for the Fusion Hardware Hackathon. The submitted report lists the following technical references:

- [Espressif ESP32 documentation](https://docs.espressif.com/projects/esp-idf/en/latest/esp32/)
- [Texas Instruments INA219 product documentation](https://www.ti.com/product/INA219)
- [SunFounder ESP32 photoresistor/LDR tutorial](https://docs.sunfounder.com/projects/esp32-starter-kit/en/latest/micropython/basic_projects/py_photoresistor.html)
- [Scikit-learn documentation](https://scikit-learn.org/stable/)
- [Flask documentation](https://flask.palletsprojects.com/)
- [Arduino documentation](https://docs.arduino.cc/)

---

**Repository note:** This package contains the files shared so far, organized for GitHub. It does not invent missing backend/AI source code. Add the actual `ai/`, `backend/`, and frontend source folders before claiming that the complete web application is runnable or deploying it.
