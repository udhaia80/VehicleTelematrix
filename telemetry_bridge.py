#!/usr/bin/env python3
"""
Vehicle Telemetry Bridge Server

Description: Reads telemetry JSON data from Arduino via Serial port(s) and
             serves REST API on localhost:8080 for HTML dashboard consumption.

Requirements: pyserial, flask, flask-cors
Install: pip install pyserial flask flask-cors

Usage: python telemetry_bridge.py
"""

import serial
import serial.tools.list_ports
import json
import threading
import time
from datetime import datetime
from flask import Flask, jsonify, send_file
from flask_cors import CORS

# ============================================================================
# CONFIGURATION
# ============================================================================
SERIAL_BAUD_RATE = 115200
HTTP_HOST = '127.0.0.1'
HTTP_PORT = 5000
AUTO_DETECT_ARDUINO = True  # Automatically detect Arduino ports
MANUAL_PORTS = []  # e.g., ['COM3', 'COM4'] or ['/dev/ttyUSB0']

# ============================================================================
# GLOBAL DATA STORE
# ============================================================================
vehicle_data = {}  # Key: vehicle_id, Value: latest telemetry dict
data_lock = threading.Lock()

# ============================================================================
# FLASK APP SETUP
# ============================================================================
app = Flask(__name__)
CORS(app)  # Enable CORS for cross-origin requests

# ============================================================================
# SERIAL COMMUNICATION MODULE
# ============================================================================

def detect_arduino_ports():
    """
    Auto-detect Arduino ports by checking for Arduino USB devices.
    Returns: List of port names
    """
    ports = []
    for port in serial.tools.list_ports.comports():
        # Check if it's an Arduino (common VID/PID patterns)
        if 'Arduino' in port.description or \
           'CH340' in port.description or \
           'USB Serial' in port.description or \
           port.vid in [0x2341, 0x1A86, 0x0403]:  # Common Arduino VIDs
            ports.append(port.device)
            print(f"[INFO] Detected Arduino on {port.device}: {port.description}")
    
    return ports

def read_serial_port(port_name):
    """
    Continuously read JSON data from Serial port and update vehicle_data.
    Runs in separate thread for each port.
    """
    try:
        ser = serial.Serial(port_name, SERIAL_BAUD_RATE, timeout=1)
        print(f"[INFO] Connected to {port_name} at {SERIAL_BAUD_RATE} baud")
        
        buffer = ""
        
        while True:
            try:
                if ser.in_waiting > 0:
                    # Read available data
                    chunk = ser.read(ser.in_waiting).decode('utf-8', errors='ignore')
                    buffer += chunk
                    
                    # Process complete lines (JSON messages)
                    while '\n' in buffer:
                        line, buffer = buffer.split('\n', 1)
                        line = line.strip()
                        
                        if line:
                            try:
                                # Parse JSON
                                data = json.loads(line)
                                
                                # Check if it's telemetry data (has 'vid' field)
                                if 'vid' in data:
                                    vid = data['vid']
                                    
                                    # Add server timestamp
                                    data['server_timestamp'] = int(time.time() * 1000)
                                    
                                    # Store in global dict (thread-safe)
                                    with data_lock:
                                        vehicle_data[vid] = data
                                    
                                    print(f"[DATA] Vehicle {vid}: Speed={data.get('speed')}km/h, "
                                          f"Battery={data.get('battery')}%, "
                                          f"Location=({data.get('lat'):.4f}, {data.get('lon'):.4f})")
                                else:
                                    # Info/status message
                                    print(f"[{port_name}] {line}")
                                    
                            except json.JSONDecodeError as e:
                                print(f"[ERROR] Invalid JSON from {port_name}: {line[:50]}")
                            except Exception as e:
                                print(f"[ERROR] Processing data from {port_name}: {e}")
                
                time.sleep(0.01)  # Small delay to avoid busy-waiting
                
            except serial.SerialException as e:
                print(f"[ERROR] Serial error on {port_name}: {e}")
                break
            except Exception as e:
                print(f"[ERROR] Unexpected error reading {port_name}: {e}")
                break
        
        ser.close()
        print(f"[INFO] Disconnected from {port_name}")
        
    except serial.SerialException as e:
        print(f"[ERROR] Cannot open {port_name}: {e}")
    except Exception as e:
        print(f"[ERROR] Fatal error on {port_name}: {e}")

# ============================================================================
# REST API ENDPOINTS
# ============================================================================

@app.route('/')
def serve_dashboard():
    """Serve the HTML dashboard"""
    try:
        return send_file('dashboard.html')
    except FileNotFoundError:
        return jsonify({"error": "dashboard.html not found"}), 404

@app.route('/api/telemetry')
def get_all_telemetry():
    """
    Get telemetry data for all vehicles.
    Returns: JSON array of vehicle telemetry objects
    """
    with data_lock:
        vehicles = list(vehicle_data.values())
    
    return jsonify(vehicles)

@app.route('/api/telemetry/<int:vehicle_id>')
def get_vehicle_telemetry(vehicle_id):
    """
    Get telemetry data for specific vehicle.
    Returns: JSON object of vehicle telemetry
    """
    with data_lock:
        if vehicle_id in vehicle_data:
            return jsonify(vehicle_data[vehicle_id])
        else:
            return jsonify({"error": f"Vehicle {vehicle_id} not found"}), 404

@app.route('/api/status')
def get_status():
    """
    Get server status and connected vehicle count.
    Returns: JSON object with status info
    """
    with data_lock:
        vehicle_count = len(vehicle_data)
        vehicle_ids = list(vehicle_data.keys())
    
    return jsonify({
        "status": "online",
        "vehicle_count": vehicle_count,
        "vehicle_ids": vehicle_ids,
        "timestamp": int(time.time() * 1000)
    })

# ============================================================================
# MAIN
# ============================================================================

def start_serial_readers():
    """Start Serial reader threads for all detected/configured ports"""
    ports = []
    
    if AUTO_DETECT_ARDUINO:
        ports = detect_arduino_ports()
    
    if MANUAL_PORTS:
        ports.extend(MANUAL_PORTS)
    
    if not ports:
        print("[WARNING] No Arduino ports detected or configured!")
        print("[INFO] Please connect Arduino and restart, or set MANUAL_PORTS in code.")
    else:
        for port in ports:
            thread = threading.Thread(target=read_serial_port, args=(port,), daemon=True)
            thread.start()
            print(f"[INFO] Started reader thread for {port}")

def main():
    print("=" * 70)
    print("  Vehicle Telemetry Bridge Server")
    print("=" * 70)
    print(f"  HTTP Server: http://{HTTP_HOST}:{HTTP_PORT}")
    print(f"  Dashboard:   http://{HTTP_HOST}:{HTTP_PORT}/")
    print(f"  API:         http://{HTTP_HOST}:{HTTP_PORT}/api/telemetry")
    print("=" * 70)
    
    # Start Serial readers
    start_serial_readers()
    
    # Give Serial connections time to establish
    time.sleep(2)
    
    # Start Flask HTTP server
    print(f"\n[INFO] Starting HTTP server on {HTTP_HOST}:{HTTP_PORT}...")
    print("[INFO] Press Ctrl+C to stop\n")
    
    try:
        app.run(host=HTTP_HOST, port=HTTP_PORT, debug=False, threaded=True)
    except KeyboardInterrupt:
        print("\n[INFO] Shutting down server...")
    except Exception as e:
        print(f"[ERROR] Server error: {e}")

if __name__ == "__main__":
    main()
