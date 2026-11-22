# NEXALERT
### Autonomous, Offline-First Emergency Communication and Incident Coordination System

**Developed by BITS2WAVE**

[![Platform](https://img.shields.io/badge/Platform-Raspberry%20Pi%20%7C%20ESP32-red)](#-hardware-architecture)
[![Architecture](https://img.shields.io/badge/Architecture-Offline--First-blue)](#-system-architecture)
[![Communication](https://img.shields.io/badge/Communication-Modular%20Radio%20Transport-purple)](#-communication-architecture)
[![Status](https://img.shields.io/badge/Status-Engineering%20Prototype-orange)](#-development-status)

NexAlert is an offline-first emergency communication and incident coordination platform designed to help citizens report emergencies and enable response teams to coordinate when conventional communication infrastructure is unavailable, degraded or unreliable.

The system is being engineered around a locally hosted Raspberry Pi gateway, citizen-facing mobile web interface, operator dashboard, ESP32-based field nodes and a modular communication architecture intended to support validated long-range radio links.

Its central design principle is simple:

**Emergency reporting and local incident coordination should continue to function even when the internet and conventional communication infrastructure are unavailable.**

---

## 1. The Problem

During natural disasters, coastal emergencies, floods, landslides and other large-scale incidents, communication infrastructure can become unreliable or completely unavailable.

Cellular networks may experience congestion or outages. Internet connectivity may disappear. Emergency responders may lack a unified view of incoming incidents, their locations and their delivery status.

This creates several operational problems:

- Citizens may be unable to communicate emergency information.
- Rescue teams may receive incomplete or delayed incident reports.
- Field teams may become disconnected from the central response point.
- Incident information may be lost when connectivity fails.
- Responders may lack a reliable mechanism to acknowledge and track incoming requests.

NexAlert is being developed to address these problems through a local-first communication and incident-management architecture.

## 2. Project Objectives

The engineering objectives are to:

1. Establish a local emergency communication network independent of public internet connectivity.
2. Allow citizens to submit emergency SOS reports through a mobile browser.
3. Host the application backend and incident database locally.
4. Provide an operator dashboard for incident monitoring and response coordination.
5. Connect distributed ESP32-based field nodes through a validated communication transport.
6. Implement reliable message delivery using acknowledgements, retries and duplicate suppression.
7. Preserve incident and message records during connectivity interruptions and application restarts.
8. Maintain a modular architecture that allows radio hardware to be replaced without redesigning the entire software platform.
9. Minimise unnecessary collection of personal information and location data.

## 3. System Architecture

NexAlert follows a distributed architecture with a central local gateway and field communication nodes.

```text
                  CITIZENS
                      |
              Mobile / Browser
                      |
              Local Wi-Fi Network
                      |
              +---------------+
              | Raspberry Pi  |
              |   5 Gateway   |
              +---------------+
                      |
          +-----------+-----------+
          |           |           |
       Backend     Database    Dashboard
          |        (SQLite)    (Operator)
          |
     Transport Manager
          |
     Radio Interface
          |
       Field Nodes
          |
     +----+----+
     |         |
   ESP32     ESP32
   Node 1    Node 2
     |         |
  Radio     Radio
 Interface  Interface
```

*Conceptual architecture. Final radio topology and controller placement remain subject to hardware validation.*

### A. Central Gateway — Raspberry Pi 5

The Raspberry Pi 5 acts as the local coordination and application gateway.

Its intended responsibilities include:

- Hosting the NexAlert application.
- Providing local Wi-Fi access to citizen devices.
- Serving the citizen emergency portal.
- Hosting the operator dashboard.
- Processing incoming SOS submissions.
- Maintaining local incident and message records.
- Managing communication with field nodes.
- Coordinating message delivery, acknowledgements and retries.
- Exposing node and transport health information.

The gateway is designed to operate without requiring a connection to a public router or cloud service for its core local workflows.

### B. Citizen Interface

Citizens interact with NexAlert through a mobile-friendly browser interface.

The intended workflow is:

1. Connect to the NexAlert local Wi-Fi network.
2. Open the locally hosted emergency portal.
3. Submit an SOS request.
4. Optionally provide an incident category, urgency and description.
5. Explicitly allow location access when submitting an SOS, if location is available.
6. Receive an incident reference and an honest indication of its delivery state.

The interface is intended to support low-bandwidth environments and English and Kannada.

Continuous location tracking is not part of the design.

### C. Operator Dashboard

The operator dashboard provides a central interface for monitoring and coordinating emergency incidents.

Its intended capabilities include:

- Viewing incoming SOS reports.
- Identifying incidents by unique reference.
- Monitoring urgency and incident status.
- Viewing submitted location information.
- Acknowledging incidents.
- Updating incident workflow status.
- Recording response notes.
- Monitoring field-node and communication status.
- Reviewing message delivery history and available delivery attempts.

The dashboard must distinguish between a message being delivered and an operator acknowledging an incident. These are separate operational events.

### D. Distributed Field Nodes

ESP32-based field nodes are intended to provide communication endpoints outside the central gateway.

Their responsibilities include:

- Identifying individual nodes.
- Communicating with the gateway.
- Handling compact emergency messages and control packets.
- Reporting node health and heartbeat information.
- Interfacing with the selected radio hardware.
- Supporting message forwarding where the validated network architecture permits it.

The current prototype hardware allocation includes two working field nodes and one spare ESP32 board.

---

## 4. Communication Architecture

A major engineering decision in NexAlert is to separate the application layer from the physical communication hardware.

The backend should not depend directly on a specific radio chipset.

Instead, a modular transport interface is intended to allow different communication technologies to be integrated through independent adapters.

### Intended message flow

```text
Citizen SOS
    |
    v
Local API
    |
    v
Validate Incident
    |
    v
Persist in SQLite
    |
    v
Create Message ID
    |
    v
Durable Message Queue
    |
    v
Transport Manager
    |
    v
Selected Transport Adapter
    |
    v
Field Node
    |
    v
Acknowledgement (ACK)
    |
    v
Update Delivery State
    |
    v
Operator Dashboard
```

### Reliability mechanisms

The communication design includes:

- Unique message identifiers.
- Message sequence information.
- Acknowledgements referencing the original message.
- Bounded retries and retry backoff.
- Duplicate-message suppression.
- Message expiry and priority handling.
- Durable outbound queues.
- Store-and-forward behaviour when a link becomes unavailable.
- Recovery after application or gateway restarts.
- Explicit delivery states and failure reporting.

A message being stored locally does not automatically mean it has reached a field node. NexAlert is designed to expose these states separately.

### Radio hardware under evaluation

Two different matched radio-module pairs are available for engineering evaluation.

**Option A — EBYTE E22-900M22S**

- Two EBYTE E22-900M22S modules.
- SX126x-family radio hardware.
- SmarElex SX126X HAT carriers.
- SPI-based interface signals exposed on the carrier.

**Option B — AI-Thinker RA-08H**

- Two AI-Thinker RA-08H modules.
- Elecrow Crowtail RA-08H V1.3 carrier boards.
- UART AT-command responsiveness previously observed.
- Installed firmware and raw-LoRa point-to-point capability require further validation.

These are separate radio platforms. Cross-family interoperability must not be assumed.

The final radio selection, topology, antenna configuration and controller placement remain provisional until electrical, firmware and RF testing is completed.

**Regulatory note:** No radio transmission should be performed until the applicable Indian frequency, power/EIRP, duty-cycle and equipment-compliance requirements have been verified. An EU868 firmware configuration must not be assumed suitable for operation in India.

---

## 5. Hardware Architecture

### Current engineering inventory

| Component | Quantity | Engineering status |
|---|---:|---|
| Raspberry Pi 5, 4 GB | 1 | Available; deployment configuration requires verification |
| ESP32 DevKit | 3 working allocation | OLED, GPIO loopback and Wi-Fi baseline previously passed |
| SSD1306 OLED, 128×64 | 3 | Tested with the working ESP32 boards |
| AI-Thinker RA-08H | 2 | UART AT response previously verified; RF unverified |
| EBYTE E22-900M22S | 2 | Modules identified; SPI and RF validation pending |
| SmarElex SX126X HAT | 2 | Carrier hardware identified |
| Elecrow Crowtail RA-08H V1.3 | 2 | Carrier hardware identified |

### ESP32 baseline

Three ESP32 boards previously passed a combined test covering:

- OLED initialisation.
- GPIO loopback.
- Wi-Fi association.

This confirms a basic microcontroller and peripheral baseline. It does not demonstrate radio communication, field reliability or full NexAlert integration.

### Hardware engineering priorities

- Verify the E22 carrier power path and voltage levels.
- Confirm SX126x reset and SPI communication.
- Verify BUSY and DIO1 signals.
- Inspect RA-08H firmware and configuration.
- Validate matched-pair RF communication after regulatory checks.
- Establish the Pi-to-controller interface.
- Measure current consumption and power stability.
- Document antenna configuration and measured link performance.

---

## 6. Software Architecture

NexAlert is designed around a locally hosted application stack.

| Layer | Responsibility |
|---|---|
| Citizen frontend | Mobile emergency reporting interface |
| Operator frontend | Incident monitoring and coordination |
| Backend | API, validation, incident processing and transport management |
| Database | Local persistence using SQLite |
| Transport layer | Hardware-independent communication interface |
| Field firmware | ESP32 node identity, communication and telemetry |
| Deployment | Local gateway configuration and application startup |

### Backend responsibilities

The backend is responsible for:

- Validating emergency submissions.
- Generating unique incident identifiers.
- Persisting incidents and message records.
- Managing incident status transitions.
- Coordinating transport adapters.
- Tracking message delivery attempts.
- Processing acknowledgements.
- Handling duplicate messages.
- Maintaining node and transport status.

### Database design

The intended logical data model includes:

- **Incident:** Emergency report, urgency, timestamp, location consent and incident status.
- **Device:** Field-node identity, firmware information, last-seen timestamp and health.
- **Message:** Message identifier, source, destination, payload, priority and delivery state.
- **DeliveryAttempt:** Transmission attempt, acknowledgement time and failure reason.
- **Transport:** Radio family, interface, configuration and health.
- **AuditEvent:** Actor, action, affected entity and event timestamp.

SQLite provides local persistence without requiring an external database server.

### API surface

The software engineering specification defines the following minimum API surface, subject to alignment with the actual implemented routes:

| Endpoint | Purpose |
|---|---|
| `GET /api/health` | Application, database and transport health |
| `GET /api/incidents` | Retrieve incidents |
| `POST /api/incidents` | Create an incident |
| `GET /api/incidents/{id}` | Retrieve incident details |
| `POST /api/incidents/{id}/acknowledge` | Operator acknowledgement |
| `PATCH /api/incidents/{id}/status` | Update incident workflow status |
| `GET /api/devices` | Retrieve field-node information |
| `GET /api/messages/{id}` | Inspect message delivery state |

The repository's actual API implementation is authoritative; this table describes the intended interface rather than guaranteeing every endpoint is currently implemented.

---

## 7. Offline-First Design

Offline operation is a core architectural requirement, not an optional feature.

The system is intended to keep its essential local workflows operational without public internet access.

This includes:

- Local citizen access.
- Local SOS submission.
- Local application processing.
- Local database persistence.
- Operator dashboard access.
- Local incident history.
- Communication queue management.

External maps, cloud APIs, content delivery networks and external font services should not be dependencies for core operation.

Offline map coverage, captive-portal behaviour and full gateway network resilience require deployment-level verification.

---

## 8. Security and Privacy

NexAlert is being designed with emergency-data privacy and operational security in mind.

Key requirements include:

- Role-based operator access.
- Separation of citizen and operator permissions.
- Input validation and request-size limits.
- Stable message identifiers and duplicate protection.
- Structured audit events.
- No continuous citizen location tracking.
- Location collection only during an explicit SOS or user action.
- Temporary pseudonymous disaster identities.
- Protection of sensitive incident information.
- No hard-coded development Wi-Fi credentials or committed secrets.

Family messaging and end-to-end encryption are longer-term requirements and must not be represented as completed functionality without a validated implementation.

---

## 9. Development Status

NexAlert is an engineering prototype under active development.

The distinction between an implemented software component, a simulated communication path and physically validated hardware is essential.

| Capability | Current evidence / status |
|---|---|
| Raspberry Pi 5 gateway | Hardware available; current deployment requires verification |
| ESP32 baseline | Three boards passed basic OLED/GPIO/Wi-Fi tests |
| Citizen SOS workflow | Defined; full lifecycle requires validation |
| Operator dashboard | Prototype history exists; current functionality requires audit |
| SQLite persistence | Present in the software architecture; current behaviour requires verification |
| Local Wi-Fi access point | Target architecture; captive-portal operation not confirmed |
| E22 SPI communication | Pending hardware validation |
| RA-08H UART | AT-command responsiveness previously observed |
| Physical radio packet exchange | Not yet verified |
| ACK and retry behaviour | Design requirement; end-to-end validation pending |
| Store-and-forward | Design requirement; physical path not validated |
| Offline maps | Implementation and geographic coverage require further verification |
| WebRTC voice | Future IP-based capability; not carried over LoRa |
| 48-hour standalone runtime | Target, not measured |
| Approximately 100 simultaneous citizens | Design target, not benchmarked |

### Performance targets

The following are engineering targets, not measured achievements:

- Approximately 100 simultaneous citizen clients per identical gateway.
- Two simultaneous IP/WebRTC voice calls where an IP path exists.
- 48-hour standalone runtime.
- Offline map coverage for the selected deployment area.

Each target requires repeatable testing and documented results.

---

## 10. Engineering Roadmap

The project follows a staged engineering process.

| Stage | Objective |
|---|---|
| M0 | Repository audit, architecture baseline and test inventory |
| M1 | Repeatable ESP32 baseline validation |
| M2 | E22 carrier electrical and SPI validation |
| M3 | Matched radio-pair communication and ACK testing |
| M4 | Raspberry Pi gateway integration |
| M5 | Complete citizen SOS-to-operator incident lifecycle |
| M6 | Retry, duplicate suppression, queue recovery and resilience |
| M7 | Reproducible offline field demonstration |

### Minimum end-to-end demonstration

The minimum acceptance demonstration should establish:

1. Start the local NexAlert gateway.
2. Connect a citizen device to the local network.
3. Open the emergency portal.
4. Submit an SOS.
5. Verify durable incident storage.
6. Verify the incident appears on the operator dashboard.
7. Inspect its transport and delivery state.
8. Deliver the message through a simulated or physically validated transport.
9. Verify acknowledgement behaviour where supported.
10. Restart the application and verify persistence.

Simulated radio delivery must always be labelled as simulated. Physical-radio claims require actual two-way packet and acknowledgement evidence.

---

## 11. Repository Structure

The submission repository is organised around the following major areas:

```text
BITS2WAVE/
│
├── backend/
│   ├── app.py
│   ├── static/
│   ├── templates/
│   └── transports/
│
├── firmware/
│   └── esp32_wifi_node/
│
├── docs/
│   ├── architecture/
│   ├── deployment/
│   ├── hardware/
│   ├── project/
│   ├── protocols/
│   ├── reference/
│   ├── security/
│   ├── software/
│   └── testing/
│
├── scripts/
│   ├── linux/
│   └── deployment and verification scripts
│
├── tests/
│
├── requirements.txt
├── run_windows.bat
├── README.md
└── LICENSE
```

The repository also contains engineering reference documents, deployment instructions, hardware guidance, validation records and supporting implementation documentation.

---

## 12. Getting Started

### Requirements

- Python 3.10 or later.
- Git.
- Linux or Windows development environment.
- Raspberry Pi OS for gateway deployment.
- Required Python packages from `requirements.txt`.

### Clone the repository

```bash
git clone --branch bits2wave-submission \
https://github.com/bhargavshantharaju/bits2wave.git

cd bits2wave
```

### Set up a Python environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

On Windows:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

### Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Run the project

For the Linux deployment workflow, inspect and execute the repository's setup and run scripts according to the instructions in the deployment documentation:

```bash
chmod +x scripts/*.sh
./scripts/run.sh
```

For Windows, the repository includes:

```bat
run_windows.bat
```

Review the deployment instructions before configuring network interfaces or running access-point scripts. Network configuration scripts can modify host networking.

### Run tests

```bash
python -m pytest -v
```

Use the actual test results from the current checkout as the authoritative verification record.

---

## 13. Documentation

The repository includes engineering documentation covering:

- Project overview and system requirements.
- System, deployment and network architecture.
- Hardware inventory and ESP32 pinout.
- Radio module evaluation and RF compliance.
- Power and hardware validation.
- Backend, frontend and database design.
- API and firmware interfaces.
- Message protocol, acknowledgements and store-and-forward.
- Security and privacy.
- Deployment and offline network configuration.
- Testing plans and implementation status.

The three principal engineering reference reports are located under `docs/reference/`:

1. `NexAlert_01_Complete_Project_Report.docx`
2. `NexAlert_02_Hardware_Engineering_Report.docx`
3. `NexAlert_03_Software_Engineering_Report.docx`

---

## 14. Engineering Principles

The project follows several non-negotiable principles:

1. **Offline-first:** Core emergency workflows must not depend on public internet connectivity.
2. **Modularity:** Application software must remain independent of radio chipset selection.
3. **Reliability:** Messages must have stable identities, delivery states and recovery mechanisms.
4. **Privacy:** Citizen location must not be continuously tracked.
5. **Hardware accountability:** Electrical and RF compatibility must be established through testing.
6. **Regulatory compliance:** Radio operation must follow applicable regional requirements.
7. **Evidence-based development:** Simulated, partially implemented and physically verified capabilities must be distinguished.
8. **Maintainability:** Hardware, firmware, backend and frontend components must have documented interfaces.

---

## 15. Project Information

**Project:** NexAlert — Autonomous Emergency Communication and Incident Coordination System

**Team:** BITS2WAVE

**Repository:** [github.com/bhargavshantharaju/bits2wave](https://github.com/bhargavshantharaju/bits2wave)

**Submission branch:** `bits2wave-submission`

**Domain:** Embedded Systems · IoT · Disaster Management · Emergency Communications · Distributed Systems

**Primary platform:** Raspberry Pi 5 and ESP32

**Development focus:** Offline-first emergency reporting, local incident coordination and modular long-range communication.

---

## 16. Vision

NexAlert aims to develop into a deployable emergency communication infrastructure that can operate in environments where conventional connectivity cannot be relied upon.

The long-term vision is to enable resilient, distributed communication between citizens, field nodes and emergency response teams through locally coordinated gateways and independently validated communication links.

**The objective is not simply to send an SOS message. It is to preserve the entire emergency information lifecycle—from citizen reporting to reliable delivery, operator acknowledgement and response coordination—even when conventional infrastructure fails.**

---

*BITS2WAVE — Engineering resilience when communication infrastructure fails.*
