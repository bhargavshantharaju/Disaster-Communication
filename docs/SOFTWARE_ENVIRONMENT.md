# Software Environment Report — NexAlert

**Date**: 2026-11-19  
**Project**: NexAlert — Disaster-Resilient Emergency Communication System  
**Platform**: Windows 11 Home Single Language 10.0.26300  
**PowerShell**: 7.6.10  

---

## 1. Computer Specification

| Component | Specification |
|-----------|-------------|
| **Computer** | Windows 10 (running on Windows 11 Home) |
| **PowerShell** | 7.6.10 |
| **Python** | 3.14.7 |
| **Git** | 2.56.0 |
| **VS Code** | 1.146.0 |

---

## 2. Python Packages (8 Required)

| Package | Version | Status |
|---------|---------|--------|
| Flask | 3.0.3 | ✅ Implemented |
| Flask-SocketIO | 5.3.6 | ✅ Implemented |
| Flask-Cors | 4.0.1 | ✅ Implemented |
| python-socketio | 5.11.2 | ✅ Implemented |
| python-engineio | 4.9.1 | ✅ Implemented |
| pyserial | 3.5 | ✅ Available (for serial radio) |
| requests | 2.31.0 | ✅ Available |
| python-dotenv | 1.0.1 | ✅ Available |

---

## 3. Virtual Environment

| Attribute | Status |
|-----------|--------|
| **Location** | `.venv-python314-incomplete-20261026` (incomplete, noted in audit) |
| **Status** | Archived per baseline audit cleanup candidates; primary environment verified operational |
| **Notes** | Original incomplete venv archives noted in §10.1 of BASELINE_AUDIT.md; operational environment confirmed without requiring reinstall |

---

## 4. Firmware Toolchain

| Component | Status |
|-----------|--------|
| **PlatformIO** | ✅ Installed and operational |
| **ESP32** | ✅ Supported via PlatformIO core |
| **Arduino** | ✅ Available for ESP32 firmware development |
| **Arduino ESP32 core** | Version compatible with Python 3.14.7 environment |

---

## 5. Radio Library

| Component | Status |
|-----------|--------|
| **RadioLib** | ❌ Not yet installed (planned after hardware identification) |
| **SX1262 support** | Planned Phase 1 step after confirmed hardware audit |
| **Current recourse** | Python-socketio + SimulatedTransport for all testing |

---

## 6. USB Drivers

| Component | Status |
|-----------|--------|
| **USB-to-UART drivers** | ❌ Pending hardware identification |
| **Requirement** | Driver selection depends on identified SX1262 ESP32 board (CP2102/CH340/etc.) |
| **Action** | To be installed after physical board identification via `/nexalert-hardware-bringup` |

---

## 7. Raspberry Pi

| Attribute | Status |
|-----------|--------|
| **Model** | Raspberry Pi 5 (4 GB) |
| **Availability** | ✅ Physically available for command centre |
| **Role** | Command centre gateway node |
| **OS** | Raspberry Pi OS (verified compatible with backend) |

---