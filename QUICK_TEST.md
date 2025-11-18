# Quick Test Guide - Vehicle Telemetry Simulation

## Problem: Simulation Not Working

Here are the steps to test and fix the simulation:

## Option 1: Test WITHOUT Arduino (Recommended First)

### Step 1: Run the Test Simulation Server

```powershell
python test_simulation.py
```

This simulates 3 vehicles without needing any Arduino hardware.

**Expected Output:**
```
======================================================================
  Vehicle Telemetry TEST Server (Simulated Data)
======================================================================
  Dashboard: http://127.0.0.1:8080/
  API:       http://127.0.0.1:8080/api/telemetry
======================================================================
  Simulating 3 vehicles:
    - Vehicle 1: John Doe
    - Vehicle 2: Jane Smith
    - Vehicle 3: Bob Johnson
======================================================================

[INFO] Starting HTTP server...
[INFO] Press Ctrl+C to stop
```

### Step 2: Open Dashboard

Open your browser to: **http://127.0.0.1:8080/**

You should see:
- ✅ 3 vehicles in the fleet table
- ✅ 3 vehicle detail cards with gauges
- ✅ Speed gauges showing animated values
- ✅ Battery bars showing percentage
- ✅ Maps with vehicle locations
- ✅ Data updating every second

---

## Option 2: Test WITH Arduino

### Prerequisites
- Arduino Uno connected via USB
- Arduino IDE installed
- `vehicle_telemetry.ino` uploaded to Arduino

### Step 1: Check Arduino is Working

1. Open Arduino IDE
2. Tools → Serial Monitor
3. Set baud rate to **115200**
4. You should see JSON output like:
   ```json
   {"vid":1,"driver":"John Doe","did":4567,"speed":85,"battery":67,"lat":37.77490,"lon":-122.41940,"ts":5240}
   ```

**If you don't see JSON:**
- Check USB cable connection
- Verify sketch uploaded successfully
- Check correct COM port selected in Arduino IDE

### Step 2: Install Python Dependencies

```powershell
pip install pyserial flask flask-cors
```

### Step 3: Run Bridge Server

```powershell
python telemetry_bridge.py
```

**Expected Output:**
```
[INFO] Detected Arduino on COM3: Arduino Uno
[INFO] Started reader thread for COM3
[INFO] Connected to COM3 at 115200 baud

[DATA] Vehicle 1: Speed=85km/h, Battery=67%, Location=(37.7749, -122.4194)
```

**If Arduino not detected:**
- Check Device Manager (Windows) for COM port
- Edit `telemetry_bridge.py` and set:
  ```python
  AUTO_DETECT_ARDUINO = False
  MANUAL_PORTS = ['COM3']  # Replace with your port
  ```

### Step 4: Open Dashboard

Open browser to: **http://127.0.0.1:8080/**

---

## Common Issues & Solutions

### Issue 1: "Cannot connect to server"
**Solution:** Make sure Python server is running (either `test_simulation.py` or `telemetry_bridge.py`)

### Issue 2: "No vehicles connected"
**Solution:** 
- Check Python console for error messages
- Verify JSON is being received (should see `[DATA]` messages)

### Issue 3: Dashboard shows but data not updating
**Solution:**
- Open browser console (F12)
- Check for JavaScript errors
- Verify API endpoint returns data: http://127.0.0.1:8080/api/telemetry

### Issue 4: Maps not showing
**Solution:**
- Requires internet connection for OpenStreetMap tiles
- Check browser console for Leaflet.js errors

### Issue 5: Port 8080 already in use
**Solution:**
- Close other programs using port 8080
- Or change port in Python file:
  ```python
  HTTP_PORT = 3000  # Use different port
  ```

---

## Quick Debug: Test API Manually

Open these URLs in browser while server is running:

1. **http://127.0.0.1:8080/api/telemetry**
   - Should return JSON array of vehicles
   
2. **http://127.0.0.1:8080/api/status**
   - Should return server status

If these work, the dashboard should work too.

---

## Next Steps

1. **START HERE**: Run `test_simulation.py` first (no hardware needed)
2. If test works, move to Arduino setup
3. If test doesn't work, check firewall/antivirus blocking port 8080

## Need More Help?

Check these files:
- `README.md` - Complete documentation
- Python console output - Shows what's happening
- Browser console (F12) - Shows JavaScript errors
