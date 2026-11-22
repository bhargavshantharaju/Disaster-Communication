# NEXALERT — HARDWARE BOUNDARY GUIDELINES

Date: 21 November 2026
Applies to: Both Windows development workstation and Raspberry Pi 5

## Overview

This document establishes the hardware boundary for the NexAlert project. All software engineering work must respect these boundaries until physical hardware identification and regulatory compliance verification are complete.

## Core Principle

**No RF transmission is authorised until all of the following are verified:**
1. Exact module model and part number confirmed
2. Operating frequency band confirmed (865–868 MHz Indian SRD)
3. Antenna type, gain, and connector confirmed, with gain against permitted limits
4. Maximum EIRP ≤ 14 dBm average (for non-specific SRD)
5. Duty cycle ≤ 10% per 20-minute window (for non-specific SRD)
6. Equipment type approval obtained or valid exemption confirmed

Until then, all radio-related work must remain in simulation.

## What Is Permitted (Software-Only)

### Simulated Transport
The `SimulatedTransport` class in `backend/app.py` is the canonical simulation mechanism. It must remain available for all testing and development work.

**Permitted simulated operations:**
- `transport.configure(connected=True/False, lose_next_ack=True/False)`
- `transport.process_queue()` — drains `outbound_queue` when connected, marks receipt after command-centre storage
- Verifying delivery status progression: `saved_locally` → `queued` → `relayed` → `received_by_command_centre` → `responder_assigned`
- Testing duplicate suppression via UNIQUE `incident_id` constraints
- Verifying idempotent retries (same `incident_id` yields 200, not 201)
- Verifying that lost ACK leaves status at `relayed` even though command centre has the record

### Backend API
All Flask API routes are permitted for software-only development:
- `GET /`, `GET /dashboard`, `GET /health`, `GET /phone`
- `POST /api/register`, `POST /api/sos`, `POST /api/location`, `POST /api/messages`, `POST /api/contacts`
- `GET /api/alerts`, `GET /api/users`, `GET /api/environmental`
- `POST /api/alerts/<int:alert_id>/resolve`, `POST /api/incidents/<incident_id>/assign`
- `POST /api/transport/simulated`

### Frontend
- `templates/phone.html`, `templates/dashboard.html`
- `static/js/phone.js`, `static/js/dashboard.js`
- All API calls from frontend to backend
- Local asset handling (no real radio)

### Database
- SQLite `database/nexalert.db` — all 11 tables are fair game for software inspection and modification (with backup)
- Schema migrations via `init_db()` are permitted
- Data integrity checks are permitted

### Software Simulation
- Unit tests, integration tests, and test suite execution
- Mock objects and test doubles
- Controlled scenario testing
- Scenario replay and regression testing

## What Is NOT Permitted (Without Verified Hardware)

### Real LoRa Radio Communication
- **NO** claiming real LoRa packet transmission or reception
- **NO** asserting real radio communication has been established
- **NO** presenting simulated results as real hardware operation
- **NO** coupling the backend directly to a particular radio without verified hardware

### GPIO Pin Assignments
- **NO** changing unverified GPIO mappings
- **NO** assuming pin assignments for SX1262 control (NSS/CS, RESET, BUSY, DIO0/DIO1)
- **NO** writing controller firmware with unverified pinouts
- **NO** hardware-dependent code that assumes specific pin assignments

### RF Transmission
- **NO** enabling unverified RF transmission
- **NO** setting transmit power, frequency, or modulation parameters without verified hardware
- **NO** assuming module capabilities (E22 vs RA-08H interchangeability)
- **NO** presenting any radio operation as "tested" or "verified" without hardware

### Hardware-Assumed Code
- **NO** coupling the backend directly to a specific radio hardware
- **NO** inventing radio packet schemas without hardware verification
- **NO** assuming antenna gain, frequency range, or connector types
- **NO** making claims about radio performance without measurement

### Database Assumptions
- **NO** assuming hardware-derived data values in the database
- **NO** persisting "radio-derived" incidents without verified hardware
- **NO** changing schema to accommodate unverified hardware features

## Hardware Boundary Enforcement

### Both Platforms (Windows + Raspberry Pi)

1. **Simulated transport must remain available** at all times
   - The `SimulatedTransport` class must be importable and functional
   - All 10 existing SOS workflow tests must remain passable in simulated mode

2. **No real hardware claims in documentation or code**
   - All code and comments must clearly distinguish between simulated and real hardware
   - Any TODO/FIXME related to hardware must be clearly marked as "pending hardware identification"
   - No documentation should present simulated results as real hardware operation

3. **Database integrity respecting the boundary**
   - No database changes that assume verified hardware
   - No persisting "radio-derived" incidents without verified hardware
   - All incident IDs and statuses must be clearly marked as simulated or real

4. **Both platforms in sync**
   - Windows and Raspberry Pi must maintain identical software boundaries
   - Any software changes on one platform must respect the hardware boundary on both
   - Syncthing synchronization must not cross the hardware boundary into unverified territory

### Windows Development Workstation

1. All existing code is preserved; no new hardware-dependent code without verification
2. The `SimulatedTransport` must remain functional
3. All existing tests must remain passable
4. No new GPIO pin mappings or radio configurations without verification

### Raspberry Pi 5

1. The synchronised codebase from Windows must remain unchanged with respect to hardware boundaries
2. The `SimulatedTransport` must remain functional
3. All existing tests must remain passable
4. No new GPIO pin mappings or radio configurations without verification
5. The Raspberry Pi 5 running the backend must not attempt real RF transmission

## Violations and Consequences

### First Violation
- Warning: Document the violation, identify the root cause, implement corrective action
- Corrective action: Remove unverified hardware assumptions, restore simulated transport capability

### Second Violation
- Escalation: Document the repeat violation, assess risk, implement stronger controls
- Corrective action: Comprehensive review of all hardware-dependent code, additional verification steps

### Third Violation
- Critical: Suspend software development until hardware boundary is re-established
- Corrective action: Full hardware audit, re-verification of all assumptions, documented re-authorization

## Revision History

| Date | Version | Description |
|---|---|---|
| 2026-11-21 | 1.0 | Initial establishment of hardware boundary guidelines |

---
*Hardware Boundary Guidelines — 21 November 2026*
*Both Windows and Raspberry Pi 5 running synchronised NexAlert codebase*
*All software engineering must respect these boundaries until physical hardware identification and regulatory compliance verification are complete*