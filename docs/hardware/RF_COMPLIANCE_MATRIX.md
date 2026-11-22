# RF Compliance Matrix — NexAlert

**Generated**: 2026-11-21 (Stage 1 Phase 1B)  
**Project**: NexAlert — Disaster-Resilient Emergency Communication System  
**Purpose**: Structured compliance evaluation for candidate radio modules against Indian DoT/WPC SRD regulations  

**Disclaimer**: No RF transmission is authorised. All classifications depend on verified hardware identification.

---

## 1. Classification Definitions

| Classification | Meaning | Confidence Level |
|---|---|---|
| **VERIFIED** | Confirmed from official datasheet or measurement | High — direct evidence |
| **PROVISIONAL** | Supported by documentation, pending physical verification | Medium — indirect evidence |
| **PENDING HW ID** | Depends on physical hardware identification | Low — cannot assess without hardware |
| **PENDING REGULATORY** | Depends on WPC/ETA confirmation | Very low — regulatory gate |
| **DISPROVED** | Contradicted by evidence (e.g., EU868 ≠ India) | High — direct contradiction |

---

## 2. RF Compliance Matrix — NebAlert Candidate Modules

| criterion | EBYTE E22-900M22S | AI-Thinker RA-08H | Classification Basis |
|---|---|---|---|
| **Frequency band** | PENDING HW ID | PENDING HW ID + FW verif. | Module part number unconfirmed; firmware EU868 for RA-08H |
| **EIRP ≤ 14 dBm (avg)** | PENDING HW ID | PENDING HW ID + FW verif. | 14 dBm limit for non-specific SRD (865–868 MHz) |
| **Duty cycle ≤ 10% (per 20 min)** | PENDING HW ID | PENDING HW ID + FW verif. | WPC SRD notification G.S.R. 853(E), Clause 6.2 |
| **Equipment type approval** | PENDING ETA | PENDING ETA | ETA required unless exemption confirmed |
| **865–868 MHz compliance** | PENDING REGULATORY | PENDING REGULATORY + FW | Indian SRD rules vs. EU868 firmware |
| **Modulation compatibility** | CSS/LoRa (SX1262) | CSS/LoRa (SX1262-based) | Chip capability confirmed; band use pending |
| **Antenna gain verification** | PENDING HW ID | PENDING HW ID + meas. | Gain must not exceed permitted SRD limits |
| **Overall classification** | **PENDING REGULATORY** | **PENDING REGULATORY** | Both modules blocked until ID + regulatory clearance |

---

## 3. Classification Detail — EBYTE E22-900M22S

| Finding | Classification | Confidence | Notes |
|---|---|---|---|
| Module part number (silkscreen) | PENDING HW ID | Low | Requires physical inspection |
| Operating frequency | PENDING HW ID | Low | Must be determined from datasheet |
| Frequency band (865–868 MHz) | PENDING HW ID | Low | Critical for Indian SRD compliance |
| EIRP ≤ 14 dBm (average) | PENDING HW ID | Low | Must be from module + antenna |
| Duty cycle ≤ 10% (20-min window) | PENDING HW ID | Low | WPC SRD rule; must verify from configuration |
| Equipment type approval (ETA) | PENDING ETA | Very low | Application required unless exemption |
| **Module-level overall** | **PENDING REGULATORY** | **Very low** | **Blocked until HW identified** |
| **System-level overall** | **PENDING REGULATORY** | — | **Blocked until module identified** |

---

## 4. Classification Detail — AI-Thinker RA-08H

| Finding | Classification | Confidence | Notes |
|---|---|---|---|
| Module part number (silkscreen) | PENDING HW ID | Low | Requires physical inspection |
| Firmware band configuration | PENDING HW ID + FW verif. | Low | Currently EU868; must reconfig. for India |
| Operating frequency | PENDING HW ID + FW verif. | Low | Must reconfig. or replace firmware |
| EIRP ≤ 14 dBm (average) | PENDING HW ID + FW verif. | Low | Depends on band and antenna |
| Duty cycle ≤ 10% (20-min window) | PENDING HW ID + FW verif. | Low | WPC rule; depends on band config. |
| Equipment type approval (ETA) | PENDING ETA | Very low | Application required |
| **Module-level overall** | **PENDING REGULATORY** | **Very low** | **Blocked until HW identified + FW verif.** |
| **System-level overall** | **PENDING REGULATORY** | — | **Blocked until HW identified + FW verif.** |

---

## 5. Cross-Comparison

| Criterion | EBYTE E22-900M22S | AI-Thinker RA-08H | Relative Difficulty |
|---|---|---|---|
| **Physical identification** | Part number, frequency, pinout, voltage, antenna | Part number, firmware band, antenna, gain | Both require hardware inspection; E22 has more electrical params |
| **Firmware reconfiguration** | Not applicable (passive module) | Required (EU868 → Indian 865–868 MHz) | RA-08H has additional firmware gate |
| **Antenna gain verification** | PENDING HW ID | PENDING HW ID + meas. | Both require antenna measurement |
| **Equipment type approval** | PENDING ETA | PENDING ETA | Both require WPC ETA or exemption |
| **Overall blockage reason** | Module not identified | Module not identified + EU868 firmware | Both blocked; RA-08H has firmware additional gate |

---

## 6. Regulatory Progression Path

### Path A — EBYTE E22-900M22S (Recommended if Module Suitable)

| Step | Action | Classification Change |
|---|---|---|
| 1 | Physically inspect module; record part number, frequency, voltage, pinout | HW ID: PROVISIONAL → VERIFIED (partial) |
| 2 | Measure antenna gain; verify against 865–868 MHz SRD limits | Antenna: PROVISIONAL → VERIFIED |
| 3 | Confirm EIRP ≤ 14 dBm average; document calculation | EIRP: PROVISIONAL → VERIFIED |
| 4 | Confirm duty cycle ≤ 10% (20-min window) from configuration | Duty cycle: PROVISIONAL → VERIFIED |
| 5 | Apply for WPC ETA or confirm exemption | Type approval: PENDING → VERIFIED (if exempt) |
| 6 | **Overall: VERIFIED / COMPLIANT** | **All classifications progress from PENDING to VERIFIED** |

| Step | Action | Classification Change |
|---|---|---|
| 1 | Flash firmware for Indian 865–868 MHz band (or procure India-specific module) | FW band: EU868 → PROVISIONAL Indian 865–868 MHz |
| 2 | Measure antenna gain; verify against 865–868 MHz SRD limits | Antenna: PROVISIONAL → VERIFIED |
| 3 | Confirm EIRP ≤ 14 dBm average; document calculation | EIRP: PROVISIONAL → VERIFIED |
| 4 | Confirm duty cycle ≤ 10% (20-min window) from modified firmware | Duty cycle: PROVISIONAL → VERIFIED |
| 4 | Apply for WPC ETA or confirm exemption | Type approval: PENDING → VERIFIED (if exempt) |
| 4 | **Overall: VERIFIED / COMPLIANT** | **All classifications progress from PENDING to VERIFIED** |

### Path B — AI-Thinker RA-08H (If Firmware Reconfiguration Possible)

| Step | Action | Classification Change |
|---|---|---|
| 1 | Physically inspect module; record part number, voltage, antenna, gain | HW ID: PROVISIONAL → VERIFIED (partial) |
| 2 | Flash firmware reconfigured for Indian 865–868 MHz band | FW band: EU868 → PROVISIONAL Indian 865–868 MHz |
| 3 | Measure antenna gain; verify against 865–868 MHz SRD limits | Antenna: PROVISIONAL → VERIFIED |
| 4 | Confirm EIRP ≤ 14 dBm average from modified firmware + antenna | EIRP: PROVISIONAL → VERIFIED |
| 4 | Confirm duty cycle ≤ 10% (20-min window) from modified firmware | Duty cycle: PROVISIONAL → VERIFIED |
| 4 | Apply for WPC ETA or confirm exemption | Type approval: PENDING → VERIFIED (if exempt) |
| 4 | **Overall: VERIFIED / COMPLIANT** | **All classifications progress from PENDING to VERIFIED** |

### Path C — Neither Module (Alternative Radio Selection)

If neither module can be made compliant:

| Step | Action | Rationale |
|---|---|---|
| 1 | Evaluate Meshtastic/ClusterDuck off-the-shelf devices with India WPC approval | Alternative reduces development risk; existing firmware may already have WPC approval |
| 2 | Assess 915–928 MHz ISM band (secondary) if 865–868 MHz constraints too restrictive | Different band may have different power/duty-cycle rules |
| 3 | Abandon LoRa for MVP; use Wi-Fi/IP-only for initial SOS workflow | Wi-Fi operates in 2.4 GHz ISM; different regulatory framework; may have different ETA requirements |
| 4 | **Overall: DEFER LoRa MVP** | **Prioritise Wi-Fi/IP or alternative radio with existing WPC approval** |

---

## 7. Compliance Status Timeline

| Milestone | EBYTE E22-900M22S | AI-Thinker RA-08H |
|---|---|---|
| **T0 (Now)**: Module physically identified | HW ID started | HW ID started |
| **T+1 week**: Module datasheet reviewed | HW ID: PROVISIONAL | HW ID: PROVISIONAL |
| **T+2 weeks**: Antenna gain measured | Antenna: PROVISIONAL | Antenna: PROVISIONAL |
| **T+3 weeks**: EIRP calculated; duty cycle verified | EIRP: PROVISIONAL → VERIFIED | EIRP: PROVISIONAL → VERIFIED |
| **T+4 weeks**: ETA applied for / exemption confirmed | Type approval: PENDING → VERIFIED (if exempt) | Type approval: PENDING → VERIFIED (if exempt) |
| **T+5 weeks**: **COMPLIANT** — no RF transmission until then | **COMPLIANT** | **COMPLIANT** |

**Critical**: No RF transmission authorised at any point before T+5 weeks and confirmed VERIFIED status for the selected module.

---

## 7. Key Regulatory References

| Reference | Clause / Section | Subject |
|---|---|---|
| **WPC G.S.R. 853(E)** | Clause 5.1 | SRD definition |
| **WPC G.S.R. 853(E)** | Clause 5.2 | Technical parameters |
| **WPC G.S.R. 853(E)** | Clause 6.2 | Duty cycle: 10% per 20-minute window |
| **WPC G.S.R. 853(E)** | Clause 7.1 | Adaptive power control (some sub-bands) |
| **WPC G.S.R. 853(E)** | Schedule 2 | EIRP limits by category |
| **Indian Telegraph Rules** | Section 4 | Wireless governance |
| **National Frequency Allocation Plan 2025** | — | ISM band allocation |

---

## 8. Non-Transmit Mandate

**Until the compliance status column reads "VERIFIED" for the selected module, no RF transmission is authorised under any circumstance.**

This applies to:
- Development testing
- Bench validation
- Prototype demonstration
- any radio frequency transmission

The only exception is **receive-only** operation (monitoring, packet capture), which does not constitute transmission and does not require regulatory compliance. However, receive-only operation does not validate the full radio path and must not be presented as "compliant operation."

---

## 8. Appendix: Classification Confidence Scale

| Label | Description |
|---|---|
| **HIGH** | Direct evidence from official datasheet, measurement, or WPC confirmation |
| **MEDIUM** | Supported by documentation, design calculations, or partial verification |
| **LOW** | Requires physical hardware identification or further investigation |
| **VERY LOW** | Blocked by multiple gates (hardware ID + firmware + regulatory) |
| **DISPROVED** | Contradicted by evidence (e.g., EU868 firmware ≠ Indian compliance) |

---
*This matrix was generated on 2026-11-21 and will be updated as hardware identification and regulatory confirmation progress. No RF transmission is authorised at any stage until full compliance is verified.*