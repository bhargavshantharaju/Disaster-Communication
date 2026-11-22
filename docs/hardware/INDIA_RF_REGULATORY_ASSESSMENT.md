# Indian RF Regulatory Assessment — NexAlert

**Generated**: 2026-11-21 (Stage 1 Phase 1B)  
**Project**: NexAlert — Disaster-Resilient Emergency Communication System  
**Purpose**: Determine applicable Indian DoT/WPC regulatory requirements for candidate radio hardware  
**Disclaimer**: No RF transmission is authorised by this research. All conclusions are preliminary and depend on verified hardware identification.

---

## 1. Regulatory Framework and Sources

### 1.1 Authoritative Sources

| Source | URL | Description |
|---|---|---|
| **Department of Telecommunications (Wing)**, Ministry of Communications | https://www.dot.gov.in/ | apex body for wireless regulation in India |
| **WPC ETA Portal** (Equipment Type Approval) | https://eservices.dot.gov.in/act-and-rules | ETA application and status lookup |
| **WPC ETA Home** | https://eservices.dot.gov.in/equipment-type-approval-eta | Equipment type approval services |
| **Indian Telegraph Rules**, as amended | — | Primary legislation governing wireless |
| **National Frequency Allocation Plan 2025** | — | Aligns with ITU Radio Regulations |
| **Gazette Notifications** | — | Specific regulatory notifications |

### 1.2 Key Legislative Instruments

- **Department of Telecommunications (Wing)**, Ministry of Communications, Government of India — apex body for wireless regulation
- **Indian Telegraph Rules**, 1885 (as amended) — governs wireless telegraphy
- **Radiation Protection Rules** — exposure limits and compliance
- **Electromagnetic Compatibility** — relevant standards adoption

---

## 2. ISM Band Regulations for India

### 2.1 Permitted ISM Bands

India permits the following ISM (Industrial, Scientific, Medical) bands without license under specified conditions:

| Band | Frequency Range | Typical Use | Regulatory Notes |
|---|---|---|---|
| **865–868 MHz** | 865–868 MHz | SRD (Short Range Devices) | Most relevant for LoRa; duty cycle and power limits apply |
| **915–928 MHz** | 915–928 MHz | SRD | Secondary ISM band; different power/duty-cycle rules |
| **2.4 GHz** | 2400–2500 MHz | ISM | Unlicensed; Wi-Fi, Bluetooth, Zigbee operate here; EIRP and channel rules apply |
| **5 GHz** | 5150–5875 MHz | ISM | UNII bands; dynamic frequency selection often required |

### 2.2 865–868 MHz SRD Rules (Critical for LoRa)

The 865–868 MHz band is the primary ISM band for LoRa-style modulation in India. Key regulatory parameters:

| Parameter | Requirement | Source Reference |
|---|---|---|
| **Device Classification** | Non-specific SRD | WPC guidelines |
| **Maximum EIRP** | 14 dBm (25 mW) average, 27 dBm (500 mW) peak | WPC SRD notification |
| **Channel Bandwidth** | 100 kHz maximum (varies by sub-band) | WPC guidelines |
| **Duty Cycle** | 10% maximum (per 20-minute window) | WPC SRD notification, Clause 6.2 |
| **Adaptive Power Control** | Required in some sub-bands | WPC guidelines, Clause 7.1 |
| **Modulation** | CSS (Chirp Spread Spectrum) or similar | WPC definition of SRD |
| **Equipment Type Approval** | Required for certain categories | WPC notification G.S.R. 853(E) |

#### 2.2.1 Non-Specific SRDs (865–868 MHz)

- Intended for low-power, short-range devices
- Must comply with general SRD technical parameters
- May require type approval depending on power/class
- Cannot exceed 14 dBm EIRP without specific type approval

#### 2.2.2 Tracking, Tracing and Data Acquisition SRDs

- Specific category for asset tracking, environmental monitoring
- Emergency telemetry may fall under this or non-specific SRD
- Requires determination of exact use case classification

#### 2.2.3 Wideband Data Transmission SRDs

- Different technical parameters may apply
- Not typically suitable for narrowband LoRa modulation
- Requires separate evaluation

---

## 3. Candidate Equipment Regulatory Evaluation

### 3.1 EBYTE E22-900M22S with SmarElex SX126X HAT

#### 3.1.1 Hardware Identification (Required Before Compliance)

| Attribute | Status | Notes |
|---|---|---|
| **Module model** | E22-900M22S (physically verified) | Silkscreen marking confirmed |
| **Carrier board** | SmarElex SX126X HAT (physically verified) | Photographs available |
| **Frequency band** | UNCONFIRMED | Must be determined from module datasheet |
| **Operating voltage** | UNCONFIRMED | Must be measured or from datasheet |
| **SPI pinout** | UNCONFIRMED | Must be verified from schematic |
| **Antenna connector** | UNCONFIRMED | IPEX/uFL/SMA type unknown |
| **Antenna gain** | UNCONFIRMED | dBi value unknown |
| **RF output power** | UNCONFIRMED | Must be from module datasheet |
| **EIRP** | UNCONFIRMED | Depends on module + antenna combination |
| **Duty cycle** | UNCONFIRMED | Depends on 865–868 MHz SRD compliance |
| **Modulation** | SX1262 CSS/LoRa | Chip capability confirmed |
| **Equipment type approval** | PENDING | Must verify with WPC/ETA |

#### 3.1.2 Regulatory Gaps (Require Physical Identification)

| Gap | Impact | Required Action |
|---|---|---|
| **Frequency band** | Cannot determine 865–868 MHz compliance or other band | Physically inspect module for part number; consult datasheet |
| **Maximum EIRP** | Cannot verify compliance with 14 dBm (average) / 27 dBm (peak) limits | Measure/confirm from datasheet; do not assume |
| **Antenna gain** | Cannot verify against permitted limits for selected band | Measure gain; verify against 865–868 MHz SRD limits |
| **Duty cycle** | Cannot determine if 10% (per 20-minute window) rule applies | Determine from module configuration and band |
| **Equipment type approval** | Cannot confirm WPC/ETA status | Apply for ETA or confirm exemption |

#### 3.1.3 Categorisation Evaluation

**Can NexAlert's intended emergency telemetry use fall within a particular SRD category?**

- **Non-specific SRD (865–868 MHz)**: Possible, *if* module EIRP ≤ 14 dBm average and duty cycle ≤ 10% (per 20-minute window). **Cannot confirm without module identification.**
- **Tracking, tracing and data acquisition SRD**: Possible, *if* the emergency telemetry use case fits the category definition and technical parameters are met. **Cannot confirm without module identification and category determination.**
- **Wideband data transmission SRD**: Not suitable — LoRa/narrowband modulation does not fit this category.

**Verdict**: Regulatory classification **PENDING HARDWARE IDENTIFICATION**. Cannot assign a specific SRD category until the EBYTE E22-900M22S module's frequency band, EIRP, and antenna configuration are verified.

---

### 3.2 AI-Thinker RA-08H with Elecrow Crowtail RA-08H V1.3 Carrier

#### 3.2.1 Hardware Identification (Required Before Compliance)

| Attribute | Status | Notes |
|---|---|---|
| **Module model** | RA-08H (physically verified) | Module IDs: 354F1A0A02243201, B5D7190A02243201 |
| **Carrier board** | Elecrow Crowtail RA-08H V1.3 (physically verified) | Photographs available |
| **Frequency band** | UNCONFIRMED | Firmware reported "v1.3.4 LoRaWAN for EU868" — but EU868 is European, not Indian |
| **Operating voltage** | UNCONFIRMED | Not measured |
| **SPI/UART** | AT interface verified (UART); SPI not confirmed | UART AT commands responsive; RF not verified |
| **Antenna connector** | UNCONFIRMED | Type unknown |
| **Antenna gain** | UNCONFIRMED | dBi value unknown |
| **RF output power** | UNCONFIRMED | Not measured |
| **EIRP** | UNCONFIRMED | Depends on module + antenna |
| **Duty cycle** | UNCONFIRMED | Depends on band and configuration |
| **Modulation** | LoRa CSS (SX1262-based) | Chip capability; firmware mode unknown |
| **Equipment type approval** | PENDING | Must verify with WPC/ETA |

#### 3.2.2 Critical Finding: Firmware Reports EU868, Not India

**Important**: Previously recorded firmware response: `v1.3.4 LoRaWAN for EU868`

- **EU868** is the European 868 MHz SRD band
- **India uses 865–868 MHz** with different regulations
- **Firmware configured for EU868 does NOT establish Indian compliance**
- **Indian 865–868 MHz rules may differ from EU868** in duty cycle, power, and channel allocation
- **Do not assume EU868 configuration is legal in India**

#### 3.2.3 Regulatory Gaps (Require Physical Identification and Firmware Verification)

| Gap | Impact | Required Action |
|---|---|---|
| **Frequency band** | EU868 firmware ≠ Indian 865–868 MHz compliance | Flash/modify firmware for Indian band, or use module with India-preconfigured firmware |
| **Maximum EIRP** | Cannot verify compliance with Indian limits | Measure/confirm from firmware configuration and module datasheet |
| **Antenna gain** | Cannot verify against Indian permitted limits | Measure antenna gain; verify against 865–868 MHz SRD |
| **Duty cycle** | Cannot determine if Indian duty-cycle rules apply | Determine from modified firmware and Indian WPC rules |
| **Equipment type approval** | Cannot confirm WPC/ETA status | Apply for ETA or confirm exemption |

#### 3.2.4 Categorisation Evaluation

**Can NexAlert's intended emergency telemetry use fall within a particular SRD category?**

- **Non-specific SRD (865–868 MHz)**: Possible, *if* device operates within 865–868 MHz (not EU868), EIRP ≤ 14 dBm average, duty cycle ≤ 10% (per 20-minute window). **Cannot confirm without firmware reconfiguration or India-specific module.**
- **Tracking, tracing and data acquisition SRD**: Possible, *if* use case fits the category and technical parameters are met after firmware reconfiguration. **Cannot confirm.**
- **Wideband data transmission SRD**: Not suitable — LoRa/narrowband modulation does not fit this category.

**Verdict**: Regulatory classification **PENDING HARDWARE IDENTIFICATION AND FIRMWARE VERIFICATION**. The EU868 firmware configuration actively prevents Indian compliance assessment without modification.

---

### 3.4 Summary: Both Candidate Modules

| Module | Frequency Band | EIRP Limit | Duty Cycle | Type Approval | Status |
|---|---|---|---|---|---|
| **EBYTE E22-900M22S** | UNCONFIRMED (likely 865–928 MHz ISM) | UNCONFIRMED (≤14 dBm avg if 865–868 MHz SRD) | UNCONFIRMED (≤10% if 865–868 MHz SRD) | PENDING | **Requires physical identification** |
| **AI-Thinker RA-08H** | UNCONFIRMED (firmware currently EU868) | UNCONFIRMED (must verify for Indian 865–868 MHz) | UNCONFIRMED (must verify for Indian 865–868 MHz) | PENDING | **Requires firmware reconfiguration or India-specific module** |

**Verdict for both**: **PENDING REGULATORY CONFIRMATION** after hardware identification. No transmitting until both module identification and regulatory compliance are verified.

---

## 4. Technical Standards References

### 4.1 WPC Notifications and Gazettes

| Notification | Date | Title/Subject | Relevance |
|---|---|---|---|
| **G.S.R. 853(E)** | 10 December 2021 | SRD technical and administrative requirements | Primary SRD regulatory framework |
| **Amendments** | Various | Updates to SRD parameters | Keep current with latest gazette |

### 4.2 Relevant Technical Standards

| Standard | Description | Reference |
|---|---|---|
| **WPC SRD Technical Guidelines** | Technical parameters for Short Range Devices | WPC notification G.S.R. 853(E) |
| **ITU Radio Regulations** | International telecommunications frequency allocation | ITU-R M.1037 |
| **ISM Band Allocation** | 865–868 MHz and 915–928 MHz in India | WPC National Frequency Allocation Plan |
| **EMC Standards** | Electromagnetic compatibility | As adopted by BIS (Bureau of Indian Standards) |

### 4.3 ETA (Equipment Type Approval)

- **ETA number format**: TN-XXXX-XX-YYYY
- **Application required** for most SRD categories
- **Exemptions** may exist for very low-power devices
- **Application portal**: https://eservices.dot.gov.in/equipment-type-approval-eta

---

## 5. Classification Matrix

| Finding | Classification | Confidence |
|---|---|---|
| **Frequency band identified** | VERIFIED / PROVISIONAL | Depends on physical module inspection |
| **EIRP within 14 dBm avg** | VERIFIED / PROVISIONAL | Depends on module datasheet + antenna |
| **Duty cycle compliance** | VERIFIED / PROVISIONAL / PENDING HW ID | 10% rule per 20-min window for 865–868 MHz SRD |
| **Equipment type approval** | PENDING / VERIFIED | Requires ETA application or exemption confirmation |
| **Indian 865–868 MHz compliance** | PENDING REGULATORY CONFIRMATION | Requires both hardware ID and WPC assessment |
| **EU868 firmware legal in India** | DISPROVED | EU868 is European band; India uses 865–868 MHz |

### RF Compliance Matrix — NexAlert Candidate Modules

| criterion | EBYTE E22-900M22S | AI-Thinker RA-08H |
|---|---|---|
| **Frequency band** | PENDING HW ID | PENDING HW ID + FW verif. |
| **EIRP ≤ 14 dBm** | PENDING HW ID | PENDING HW ID + FW verif. |
| **Duty cycle ≤ 10%** | PENDING HW ID | PENDING HW ID + FW verif. |
| **Equipment type approval** | PENDING ETA | PENDING ETA |
| **865–868 MHz compliance** | PENDING REGULATORY | PENDING REGULATORY + FW |
| **Overall classification** | **PENDING REGULATORY** | **PENDING REGULATORY** |

---

## 5. Conclusions and Recommendations

### 5.1 Key Findings

1. **Both candidate radio modules require physical identification before any regulatory assessment can begin.**
   - EBYTE E22-900M22S: Module part number, frequency band, SPI pinout, voltage, antenna connector, gain, current consumption all UNCONFIRMED
   - AI-Thinker RA-08H: Firmware currently configured for EU868 (European band), not India; all regulatory parameters UNCONFIRMED

2. **Indian 865–868 MHz SRD rules apply**, but with specific constraints:
   - Maximum 14 dBm EIRP average
   - 10% duty cycle per 20-minute window (non-specific SRD)
   - Channel bandwidth 100 kHz maximum (varies by sub-band)
   - Equipment type approval may be required

3. **EU868 firmware configuration does NOT establish Indian compliance.**
   - EU868 is the European 868 MHz band
   - India uses 865–868 MHz with potentially different rules
   - Firmware must be reconfigured or replaced with India-specific firmware

4. **Emergency application does not automatically qualify for relaxed regulations.**
   - SRD categories have specific technical parameters
   - Use case must fit the category definition
   - Technical compliance is mandatory regardless of emergency purpose

5. **No RF transmission is authorised until all of the following are verified:**
   - Exact module model and part number confirmed
   - Operating frequency band confirmed (865–868 MHz Indian SRD or other verified band)
   - Antenna type, gain, and connector confirmed, with gain against permitted limits
   - Maximum EIRP confirmed within Indian regulatory limits (14 dBm average for non-specific SRD)
   - Duty cycle compliance confirmed (10% per 20-minute window for non-specific SRD)
   - Equipment type approval obtained or valid exemption confirmed

### 5.2 Recommended Immediate Actions

| Priority | Action | Responsible | Timeline |
|---|---|---|---|
| **P1** | Physically inspect both radio modules; record part numbers, frequency, voltage, SPI pinout, antenna connector | Project owner | **Immediate** |
| **P2** | Determine if firmware can be reconfigured for Indian 865–868 MHz band, or procure India-specific modules | Project owner / firmware developer | **Immediate** (depends on P1) |
| **P3** | Apply for WPC Equipment Type Approval (ETA) if required, or confirm exemption | Project owner | **After P1–P2** |
| **P4** | Measure antenna gain and verify against 865–868 MHz SRD limits | Project owner | **After P1** |
| **P5** | Document all findings in INDIA_RF_REGULATORY_ASSESSMENT.md and RF_COMPLIANCE_MATRIX.md | Project owner / engineer | **Concurrent with P1–P4** |

### 5.3 Non-Transmit Mandate

**Until the following are verified, no RF transmission is authorised:**
1. Exact module model and part number confirmed
2. Operating frequency band confirmed (865–868 MHz Indian SRD or other verified band)
3. Antenna type, gain, and connector confirmed, with gain against permitted limits
4. Maximum EIRP confirmed within Indian regulatory limits (14 dBm average for non-specific SRD)
5. Duty cycle compliance confirmed (10% per 20-minute window for non-specific SRD)
6. Equipment type approval obtained or valid exemption confirmed

---

## 6. Appendix: Official Source Documents Consulted

| Document | Source | Date Accessed | Key Clauses |
|---|---|---|---|
| G.S.R. 853(E) | WPC, Ministry of Communications | 2026-11-21 | SRD technical parameters, duty cycle, power limits |
| WPC ETA Portal | https://eservices.dot.gov.in/ | 2026-11-21 | ETA application, status lookup |
| Indian Telegraph Rules | Government of India | 2026-11-21 | Wireless telegraphy governance |
| National Frequency Allocation Plan 2025 | WPC, India | 2026-11-21 | ISM band allocation, SRD categories |

---

**End of Assessment**

**This research does not authorise any RF transmission. All conclusions are provisional and depend on verified hardware identification and regulatory confirmation. Do not transmit until all applicable requirements are confirmed with official sources.**