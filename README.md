# Vehicle Telemetry Visualization System

A real-time vehicle fleet monitoring system with Arduino Uno telemetry clients, Python bridge server, and HTML dashboard. Tracks speed (0-200 km/h), battery level (0-100%), GPS coordinates, and driver information for multiple vehicles.

## 🎯 System Architecture

```
┌─────────────────┐
│  Arduino Uno    │  Simulates vehicle sensors
│  (Telemetry)    │  Sends JSON via USB Serial
└────────┬────────┘
         │ USB
         ↓
┌─────────────────┐
│ Python Bridge   │  Reads Serial ports
│   (localhost)   │  Serves REST API
└────────┬────────┘
         │ HTTP
         ↓
┌─────────────────┐
│ HTML Dashboard  │  Real-time visualization
│  (Browser)      │  Maps, gauges, tables
└─────────────────┘
```

## 📋 Components

1. **`vehicle_telemetry.ino`** - Arduino C code for telemetry client
2. **`telemetry_bridge.py`** - Python server for Serial-to-HTTP bridge
3. **`dashboard.html`** - HTML/CSS/JS dashboard with Leaflet.js maps

## 🔧 Requirements

### Hardware
- **Arduino Uno** (one per vehicle, ATmega328P)
- **USB Cable** (Type A to Type B)
- **Computer** with Windows/Linux/macOS

### Software
- **Arduino IDE** 1.8.x or 2.x ([Download](https://www.arduino.cc/en/software))
- **Python** 3.7+ ([Download](https://www.python.org/downloads/))
- **Modern Web Browser** (Chrome, Firefox, Edge)

### Python Dependencies
```bash
pip install pyserial flask flask-cors
```

## 🚀 Setup Instructions

### Step 1: Flash Arduino with Telemetry Code

1. **Open Arduino IDE**
2. **Load the sketch**: File → Open → Select `vehicle_telemetry.ino`
3. **Configure vehicle settings** (lines 12-15):
   ```cpp
   const int VEHICLE_ID = 1;              // Change for each Arduino (1-99)
   const char DRIVER_NAME[] = "John Doe"; // Driver name
   const int DRIVER_ID = 4567;            // Driver ID
   ```
4. **Connect Arduino** via USB
5. **Select board**: Tools → Board → Arduino Uno
6. **Select port**: Tools → Port → (select COM port)
7. **Upload**: Click Upload button (→) or Sketch → Upload
8. **Verify**: Open Serial Monitor (Ctrl+Shift+M) at 115200 baud to see JSON output

**For multiple vehicles**: Repeat with different VEHICLE_ID values and connect to different USB ports.

### Step 2: Install Python Dependencies

```bash
# Windows
pip install pyserial flask flask-cors

# Linux/macOS
pip3 install pyserial flask flask-cors
```

### Step 3: Run Python Bridge Server

```bash
python telemetry_bridge.py
```

**Expected output:**
```
======================================================================
  Vehicle Telemetry Bridge Server
======================================================================
  HTTP Server: http://127.0.0.1:8080
  Dashboard:   http://127.0.0.1:8080/
  API:         http://127.0.0.1:8080/api/telemetry
======================================================================
[INFO] Detected Arduino on COM3: Arduino Uno
[INFO] Started reader thread for COM3
[INFO] Connected to COM3 at 115200 baud

[INFO] Starting HTTP server on 127.0.0.1:8080...
[INFO] Press Ctrl+C to stop

[DATA] Vehicle 1: Speed=85km/h, Battery=67%, Location=(37.7749, -122.4194)
```

**Troubleshooting:**
- **Arduino not detected**: Check USB connection, try different port
- **Permission denied (Linux)**: Run `sudo usermod -a -G dialout $USER`, then logout/login
- **Port already in use**: Change `HTTP_PORT` in `telemetry_bridge.py` (line 18)

### Step 4: Open Dashboard

1. **Open web browser**
2. **Navigate to**: `http://127.0.0.1:8080`
3. **Dashboard should display** vehicle data updating every 1 second

**Alternative**: Open `dashboard.html` directly in browser, but change API_URL to `http://127.0.0.1:8080/api/telemetry`.

## 📊 Dashboard Features

### Fleet Overview Table
- Real-time table of all vehicles
- Columns: Vehicle ID, Driver, Speed, Battery, Location, Status
- Click rows to focus on specific vehicle
- Color-coded status badges (Normal/Caution/Alert)

### Vehicle Detail Cards
- **Speed Gauge**: Analog circular gauge (0-200 km/h) with color zones
  - Green: 0-80 km/h
  - Yellow: 81-140 km/h
  - Red: 141-200 km/h
- **Battery Bar**: Horizontal progress bar with percentage
  - Green: >80%
  - Yellow: 30-80%
  - Red: <30%
- **Mini Map**: Individual map showing vehicle location
- **Driver Info**: Name and ID

### Global Map
- Interactive map with all vehicle markers
- Click markers for quick stats popup
- Auto-fit bounds to show entire fleet
- Powered by OpenStreetMap + Leaflet.js

### Status Indicators
- 🟢 **Normal**: Speed <120 km/h, Battery >30%
- 🟡 **Caution**: Speed 120-160 km/h or Battery 15-30%
- 🔴 **Alert**: Speed >160 km/h or Battery <15%
- ⚠ **Offline**: No data received for >10 seconds

## 🔌 API Endpoints

### GET /api/telemetry
Returns JSON array of all vehicle telemetry.

**Example response:**
```json
[
  {
    "vid": 1,
    "driver": "John Doe",
    "did": 4567,
    "speed": 85,
    "battery": 67,
    "lat": 37.7749,
    "lon": -122.4194,
    "ts": 125340,
    "server_timestamp": 1700318525000
  }
]
```

### GET /api/telemetry/\<vehicle_id\>
Returns JSON object for specific vehicle.

### GET /api/status
Returns server status and vehicle count.

## 🔬 Data Specifications

### Telemetry Data Structure
| Field | Type | Range | Description |
|-------|------|-------|-------------|
| vid | int | 1-99 | Vehicle ID |
| driver | string | max 15 chars | Driver name |
| did | int | 1000-9999 | Driver ID |
| speed | int | 0-200 | Speed in km/h |
| battery | int | 0-100 | Battery percentage |
| lat | float | 37.7-37.85 | GPS latitude (SF Bay Area) |
| lon | float | -122.55--122.35 | GPS longitude |
| ts | unsigned long | - | Arduino millis() timestamp |
| server_timestamp | long | - | Server Unix timestamp (ms) |

### Sensor Simulation Algorithms

**Speed**: `80 + sin(time/5000) * 60 + random(-10, 10)` km/h
- Sinusoidal pattern with noise
- Range: 0-200 km/h

**Battery**: `100 - (time/300000) + random(-2, 2)` %
- Linear discharge: -1% per 5 minutes
- Range: 0-100%

**GPS**: Random walk from starting point (37.75, -122.45)
- Drift: ±0.0001° per update (~11 meters)
- Bounded to San Francisco Bay Area

## 🛠️ Customization

### Change Update Rate
Edit `SEND_INTERVAL` in `vehicle_telemetry.ino`:
```cpp
const unsigned long SEND_INTERVAL = 500; // 2 Hz (500ms)
```

### Change Serial Baud Rate
**Arduino** (`vehicle_telemetry.ino`):
```cpp
Serial.begin(9600); // Change to 9600
```
**Python** (`telemetry_bridge.py`):
```python
SERIAL_BAUD_RATE = 9600 # Match Arduino
```

### Manual Port Configuration
If auto-detection fails, edit `telemetry_bridge.py`:
```python
AUTO_DETECT_ARDUINO = False
MANUAL_PORTS = ['COM3', 'COM4']  # Windows
# MANUAL_PORTS = ['/dev/ttyUSB0', '/dev/ttyUSB1']  # Linux
```

### Change HTTP Port
Edit `telemetry_bridge.py`:
```python
HTTP_PORT = 3000  # Change from 8080
```

### Modify GPS Starting Location
Edit `vehicle_telemetry.ino`:
```cpp
static float gps_lat = 40.7128;   // New York City
static float gps_lon = -74.0060;
```

## 📈 Multi-Vehicle Fleet Setup

### Simulating Multiple Vehicles

1. **Flash multiple Arduinos** with different VEHICLE_ID values:
   - Arduino 1: `VEHICLE_ID = 1`, Driver: "John Doe"
   - Arduino 2: `VEHICLE_ID = 2`, Driver: "Jane Smith"
   - Arduino 3: `VEHICLE_ID = 3`, Driver: "Bob Johnson"

2. **Connect all Arduinos** to different USB ports:
   - Windows: COM3, COM4, COM5
   - Linux: /dev/ttyUSB0, /dev/ttyUSB1, /dev/ttyUSB2

3. **Run Python bridge** - it will auto-detect all Arduino ports

4. **Open dashboard** - all vehicles will appear in the fleet table and map

### Performance
- **Tested**: Up to 10 vehicles simultaneously
- **Theoretical**: 50+ vehicles (limited by USB hub bandwidth)
- **Dashboard**: Optimized for 1-20 vehicles with smooth animations

## 🐛 Troubleshooting

### Arduino Not Sending Data
- **Check Serial Monitor**: Open at 115200 baud, verify JSON output
- **Check USB cable**: Try different cable (data, not charging-only)
- **Check port permissions (Linux)**: `ls -l /dev/ttyUSB0`

### Python Can't Read Serial Port
- **Windows**: Check Device Manager for COM port number
- **Linux**: Run `sudo chmod 666 /dev/ttyUSB0` or add user to dialout group
- **macOS**: Port name is `/dev/cu.usbserial-XXXX` or `/dev/cu.usbmodem-XXXX`

### Dashboard Shows No Data
- **Check Python server**: Should show `[DATA]` messages
- **Check browser console**: Press F12, look for fetch errors
- **Check CORS**: Flask-CORS should be installed
- **Check firewall**: Allow localhost:8080 connections

### Map Not Loading
- **Internet required**: OpenStreetMap tiles need network access
- **Check browser console**: F12 → Console for Leaflet errors
- **Alternative**: Use offline map tiles (advanced)

### Data Appears Stale/Offline
- **Check Arduino**: Should send data every 1 second
- **Check Python timestamps**: Should increment continuously
- **Restart Python server**: May have lost Serial connection

## 📁 Project Structure

```
Copilot_Training/
├── vehicle_telemetry.ino    # Arduino C code (upload to Arduino)
├── telemetry_bridge.py      # Python Serial-to-HTTP server
├── dashboard.html            # HTML dashboard (served by Python)
└── README.md                 # This file
```

## 🔮 Future Enhancements

- [ ] WebSocket support for lower latency (<100ms)
- [ ] SQLite logging for historical data playback
- [ ] Configurable alert thresholds in dashboard UI
- [ ] Export telemetry data to CSV
- [ ] Real GPS module integration (NEO-6M/7M)
- [ ] Real sensors (speedometer, voltage sensor)
- [ ] OTA firmware updates for Arduino
- [ ] Authentication for production deployment
- [ ] Mobile-responsive PWA version

## 📝 License

This project is for educational and demonstration purposes.

## 🤝 Support

For issues or questions:
1. Check Serial Monitor for Arduino debug output
2. Check Python console for server logs
3. Check browser console (F12) for JavaScript errors
4. Verify all dependencies are installed

## 🎓 Learning Resources

- **Arduino**: https://www.arduino.cc/en/Tutorial/HomePage
- **Python Serial**: https://pyserial.readthedocs.io/
- **Flask**: https://flask.palletsprojects.com/
- **Leaflet.js**: https://leafletjs.com/
- **JSON**: https://www.json.org/

---

**Developed as a comprehensive vehicle telemetry demonstration system**
