# NexAlert Operator Guide
**Emergency Operations Centre Command Manual**

---

## Quick Start

### 1. Access the Dashboard

**URL:** `http://192.168.50.1:5000/dashboard` (or your gateway IP)

**Login:**
- You will be presented with an operator login page
- Enter the operator password (provided by system administrator)
- Password is configured in `.env` file: `NEXALERT_OPERATOR_PASSWORD`

**First Login:**
- Dashboard loads and shows real-time statistics
- Map displays Karnataka geographic coverage
- All panels refresh automatically every 5 seconds
- Socket.IO provides instant push notifications for new incidents

---

## Dashboard Overview

The operations centre is divided into key functional areas:

### Header Bar
- **Connection Status:** Green dot = Live, Red dot = Offline
- **Log Out:** End your operator session

### Statistics Cards (Top Row)
1. **Active Incidents** — Emergencies requiring immediate attention
2. **Registered Citizens** — Total citizens on network / currently online
3. **Network Nodes** — Master and field nodes / online count
4. **System Status** — Overall platform health indicator

---

## Managing Incidents

### Active Incident Queue

**Location:** Main column, second panel

**Each incident shows:**
- **Emergency Type:** Icon + label (Medical, Fire, Flood, etc.)
- **Incident ID:** Unique reference code (INC-xxxxx)
- **Citizen:** Username of reporter
- **Timestamp:** When incident was submitted
- **Description:** Citizen's emergency details
- **GPS Coordinates:** Location if shared by citizen
- **Delivery Status:** 
  - `saved_locally` — Stored on gateway
  - `queued` — Awaiting transport
  - `relayed` — Forwarded to transport
  - `received_by_command_centre` — Confirmed at command centre
  - `responder_assigned` — Help dispatched

### Incident Actions

**Assign Responder:**
1. Click "Assign Responder" button on incident card
2. Enter responder name or unit number (e.g., "Unit 7", "Ambulance 2")
3. Incident status changes to `responder_assigned`
4. Assignment recorded in incident timeline

**Resolve Incident:**
1. Click "Resolve" button when emergency is handled
2. Confirm the resolution
3. Incident removed from active queue
4. Record preserved in database for audit

**View on Map:**
- Incidents with GPS appear as red markers on geographic map
- Click marker to see incident details popup
- Zoom and pan to locate exact position

---

## Geographic Map

**Location:** Main column, top panel

### Map Features
- **Karnataka Coverage:** Entire state visible
- **Zoom/Pan:** Mouse wheel to zoom, drag to pan
- **Offline Operation:** Works without internet (once tiles installed)

### Map Markers
- 🔵 **Blue (Large)** — Master node (command centre)
- 🟢 **Green** — Field node (ESP32 slave)
- 🔴 **Red** — Active SOS incident
- 🟠 **Orange** — Citizen location (when shared)

### Reading the Map
1. **Node Positions:** Fixed locations show network coverage
2. **Incident Markers:** Emergency locations requiring response
3. **Citizen Markers:** Only appear when citizen explicitly shares GPS
4. **Popup Details:** Click any marker for full information

**Map Status Bar:**
- Shows whether offline tiles are installed
- Displays map readiness and coverage information

**Privacy Note:** Citizen locations are NEVER tracked continuously. GPS is only recorded when:
- Citizen submits an SOS (optional)
- Citizen explicitly shares location (optional)

---

## Network Management

### Network Nodes Panel

**Location:** Right column, third panel

### Viewing Nodes
- **Master Nodes:** ⬢ symbol (command/gateway)
- **Field Nodes:** ◯ symbol (ESP32 deployed units)
- **Status Badge:** ONLINE (green) or OFFLINE (gray)
- **Last Seen:** Timestamp of most recent heartbeat
- **GPS:** Node's fixed geographic position
- **Battery:** Voltage reading (if equipped with battery)
- **Signal:** Wi-Fi signal strength in dBm

### Registering New Nodes

1. Click "＋ Register Network Node" to expand form
2. **Fill Required Fields:**
   - **Node ID:** Unique identifier (e.g., MASTER-01, FIELD-02)
   - **Name:** Human-readable label (e.g., "Command Centre", "Coastal Station")
   - **Type:** Select Master or Field Node
   - **Status:** Online, Offline, or Unknown
3. **Optional Fields:**
   - **Latitude/Longitude:** GPS coordinates (decimal degrees)
   - **Notes:** Physical location, hardware details
4. Click "Save Node"
5. Node appears in list and on map (if GPS provided)

### Node Status Interpretation
- **ONLINE:** Node sending heartbeats within last 30 seconds
- **OFFLINE:** No heartbeat received for 30+ seconds
- **UNKNOWN:** Manually registered, never connected

### Removing Nodes
1. Find node in list
2. Click "Remove" button
3. Confirm deletion
4. Node removed from registry and map

**Note:** Removing a node does NOT affect its hardware. If ESP32 continues running, it will re-register on next heartbeat.

---

## Voice Communications

**Location:** Right column, top panel

### Receiving Calls from Citizens

1. **Incoming Call:**
   - Status shows "Incoming call from [username]"
   - Accept and Reject buttons become active
   
2. **Accept Call:**
   - Click "Accept" button
   - Browser will request microphone permission (first time only)
   - Voice connection establishes automatically
   - Status shows "Call connection: connected"
   - Audio plays through browser (ensure volume is on)

3. **During Call:**
   - Speak normally into your microphone
   - Citizen hears you through their browser
   - End Call button is active

4. **End Call:**
   - Click "End Call" at any time
   - Both sides are disconnected
   - Status returns to "Voice idle"

### Voice System Requirements
- **HTTPS:** Voice requires secure connection (microphone permission)
- **Microphone:** Browser must have access to your microphone
- **Network:** Local Wi-Fi only (not carried over LoRa)
- **Capacity:** 2 simultaneous calls maximum (target)

**Troubleshooting:**
- "Voice idle" persistent → Check if HTTPS is configured
- No audio → Check browser audio settings and permissions
- Connection fails → Verify citizen is on NexAlert Wi-Fi network

---

## Operator Broadcast

**Location:** Right column, fourth panel

### Sending Broadcasts

Broadcasts reach:
- ✅ All citizens viewing the portal
- ✅ All registered ESP32 field nodes (via command queue)

**Procedure:**
1. Type your message in the text area (max 1000 characters)
2. Click "📢 Send Broadcast"
3. Result shows:
   - Message number
   - How many ESP32 nodes queued
   - Delivery method for each audience

**Message Guidelines:**
- Use clear, urgent language
- Include specific instructions
- Mention geographic areas if applicable
- Keep under 280 characters for ESP32 OLED display

**Example Messages:**
- "Flood alert: Evacuate low-lying areas immediately"
- "All clear: Emergency services on site, shelter open at Community Centre"
- "Medical team at coordinates 12.9716, 77.5946"

---

## Registered Citizens

**Location:** Main column, bottom panel

### Viewing Citizen Registry
- **Username:** Pseudonymous ID (CIT-XXXX)
- **Full Name:** Auto-generated (e.g., "Citizen DD1234")
- **Phone:** Usually "Not provided" (emergency registration doesn't require PII)
- **Status:** ONLINE (green) or OFFLINE (gray)
- **Last Seen:** Most recent activity timestamp
- **GPS:** Shared location (or "Not shared")

### Understanding Citizen Data
- Citizens register **automatically** when they open the portal
- No name/phone required during emergency
- Identity is **pseudonymous** and tied to browser
- Online status based on Socket.IO connection
- GPS only recorded when citizen submits SOS or explicitly shares

**Privacy Principles:**
- Minimal data collection
- No continuous tracking
- Location consent required
- Emergency responders see only what's necessary

---

## Message Activity

**Location:** Right column, bottom panel

### Recent Messages Feed
- Shows last 10 messages (most recent at top)
- **Broadcast messages** — Operator → All citizens
- **Direct messages** — Citizen-to-operator (future)
- **Timestamp** — When message was sent

### Message Types
- **Operator Broadcasts:** Your emergency announcements
- **Citizen Messages:** Reports or questions from field
- **System Messages:** Automated notifications (if enabled)

---

## System Monitoring

### Connection Status (Header)
- **Green (● Live):** Backend connected, Socket.IO active, real-time updates working
- **Red (● Offline):** Connection lost, data may be stale, dashboard will retry automatically

### Auto-Refresh
- Dashboard refreshes all panels every **5 seconds**
- Socket.IO pushes updates **instantly** when events occur:
  - New SOS submission
  - Incident status change
  - Node heartbeat
  - Citizen registration
  - New broadcast message

### What to Monitor
1. **Active Incidents** — Should be zero in normal conditions
2. **Online Citizens** — Expect fluctuations as people connect/disconnect
3. **Node Status** — All deployed nodes should be ONLINE
4. **System Health** — Should show green indicator
5. **Map Markers** — Visual confirmation of network coverage

---

## Emergency Response Workflow

### When an SOS Arrives

1. **Alert Notification:**
   - New incident appears in Active Incident Queue
   - Red marker appears on map (if GPS provided)
   - Socket.IO sends instant push notification
   - Statistics card updates

2. **Assess the Emergency:**
   - Read emergency type (Medical, Fire, Flood, etc.)
   - Read citizen's description
   - Check GPS coordinates if available
   - Check delivery status (should be "received_by_command_centre")

3. **Coordinate Response:**
   - Contact appropriate emergency service
   - Provide incident ID for reference
   - Provide GPS coordinates if available
   - Note any special circumstances from description

4. **Assign Responder:**
   - Click "Assign Responder" on incident card
   - Enter unit identifier or responder name
   - Incident status changes to "responder_assigned"

5. **Monitor Progress:**
   - Use voice to communicate with citizen if needed
   - Send broadcast updates if situation affects others
   - Keep incident active until confirmed resolved

6. **Resolve Incident:**
   - Click "Resolve" when emergency is handled
   - Incident removed from active queue
   - Record preserved for audit and analysis

---

## Field Node Management

### ESP32 Nodes

**Purpose:**
- Extend communication into disaster-affected areas
- Display operator broadcasts on OLED screens
- Send telemetry (battery, signal strength)
- Act as mesh relay points (future)

**Monitoring:**
1. Check "Network Nodes" panel regularly
2. Verify all deployed nodes show ONLINE status
3. Watch "Last Seen" — should update every 3-5 seconds
4. Monitor battery voltage if equipped
5. Check signal strength (dBm) — lower (more negative) is weaker

**Troubleshooting:**
- **Node shows OFFLINE:** Check power, Wi-Fi coverage
- **Weak signal (< -70 dBm):** Node may need repositioning
- **Low battery (< 3.3V):** Node needs recharging/replacement
- **Last seen > 1 minute ago:** Connection interrupted

### Command Queue
- When you send operator broadcast, it's queued for each ESP32
- Nodes poll `/api/field-nodes/commands` every 2-3 seconds
- Nodes display message on OLED screen
- Nodes acknowledge receipt automatically

---

## Best Practices

### During Normal Operations
- ✅ Check dashboard every 15-30 minutes
- ✅ Verify all nodes are ONLINE
- ✅ Ensure zero active incidents
- ✅ Test voice system periodically
- ✅ Monitor connection status indicator

### During Emergency
- ✅ Prioritize critical incidents (medical, fire)
- ✅ Assign responders quickly
- ✅ Use broadcasts for area-wide alerts
- ✅ Keep incident descriptions brief and actionable
- ✅ Resolve incidents only when confirmed handled

### Communication Guidelines
- ✅ Use clear, simple language
- ✅ Specify locations precisely
- ✅ Include time-sensitive information
- ✅ Confirm receipt of critical messages
- ✅ Document all responder assignments

### Data Management
- ✅ Register all deployed field nodes
- ✅ Update node GPS coordinates accurately
- ✅ Remove decommissioned nodes promptly
- ✅ Review message history regularly
- ✅ Monitor system health indicators

---

## Troubleshooting

### "Connection Issue" in Header
**Cause:** Backend unreachable or Socket.IO disconnected  
**Solution:**
1. Check if backend is running
2. Refresh browser page
3. Check network connection
4. Contact system administrator if persists

### Map Shows "Offline map not installed"
**Cause:** Karnataka MBTiles data not installed  
**Solution:**
1. Map works with SVG overlay (limited functionality)
2. Full offline tiles require installation
3. Follow `OFFLINE_MAP_SETUP.md` for installation
4. Contact system administrator

### Voice System Unavailable
**Cause:** HTTPS not configured  
**Solution:**
1. Voice requires secure connection (HTTPS)
2. Contact system administrator to configure certificate
3. Follow `scripts/setup_voice_https.sh`

### Node Shows Offline but Hardware is Running
**Cause:** Network connectivity issue  
**Solution:**
1. Check node is connected to NexAlert Wi-Fi
2. Verify node has correct gateway IP
3. Check if node is polling commands (check backend logs)
4. Power cycle the node
5. Re-flash firmware if necessary

### No Incidents Appearing
**Cause:** Citizens may not be submitting, or backend issue  
**Solution:**
1. Check if citizens can access portal
2. Verify backend is running
3. Check database connectivity
4. Review backend logs for errors
5. Test SOS submission manually

---

## Security Reminders

### Passwords
- ✅ Never share operator password
- ✅ Change password periodically
- ✅ Use strong, unique password
- ✅ Log out when leaving workstation

### Data Privacy
- ✅ Citizen data is pseudonymous
- ✅ GPS locations are consent-based
- ✅ Do not export incident data unnecessarily
- ✅ Follow local data protection regulations

### Session Security
- ✅ Always log out when finished
- ✅ Lock workstation when away
- ✅ Do not leave dashboard unattended
- ✅ Use dedicated operator workstation if possible

---

## Support

### Technical Issues
- Check `logs/nexalert.log` for error messages
- Review `DEPLOYMENT_STATUS.md` for system status
- Contact system administrator

### Hardware Issues
- Refer to `docs/hardware/HARDWARE_INVENTORY.md`
- Check `docs/hardware/HARDWARE_VALIDATION.md`
- Contact field technician

### Software Updates
- System administrator handles updates
- Dashboard may require browser refresh after update
- Check `git log` for recent changes

---

## Quick Reference

### Essential URLs
- **Dashboard:** `http://192.168.50.1:5000/dashboard`
- **Citizen Portal:** `http://192.168.50.1:5000/`
- **Health Check:** `http://192.168.50.1:5000/health`

### Key Concepts
- **Incident ID:** Unique SOS reference (INC-xxxxx)
- **Pseudonymous Identity:** CIT-XXXX usernames (no PII)
- **Master Node:** Gateway/command centre
- **Field Node:** Deployed ESP32 unit
- **Transport:** Message delivery mechanism (currently simulated)
- **Delivery Status:** SOS routing state

### Response Times
- **Dashboard Refresh:** Every 5 seconds
- **Socket.IO Push:** Instant
- **Node Heartbeat:** Every 3-5 seconds
- **Command Poll:** Every 2-3 seconds (ESP32)

---

## Emergency Scenarios

### Scenario 1: Coastal Flood Alert
1. Receive SOS from citizen in flood zone
2. Check GPS coordinates on map
3. Assign rescue boat unit
4. Send broadcast: "Flood warning: Evacuate coastal area immediately"
5. Monitor for additional SOS from same zone
6. Update citizens when all-clear

### Scenario 2: Medical Emergency
1. Receive medical SOS
2. Note GPS location and description
3. Assign ambulance or medical unit
4. Use voice to confirm details with citizen
5. Provide incident ID to medical team
6. Resolve when patient transported

### Scenario 3: Communication Lost with Field Node
1. Notice node shows OFFLINE in panel
2. Check "Last Seen" timestamp
3. Attempt broadcast to verify other nodes
4. If multiple nodes offline → check gateway
5. If single node offline → dispatch technician
6. Document issue for maintenance log

---

**This guide covers normal operations. For system administration, deployment, or hardware integration, refer to technical documentation in `docs/` directory.**

---

*NexAlert Operations Centre*  
*Karnataka Emergency Response Network*  
*Version 3.0 — November 2026*
