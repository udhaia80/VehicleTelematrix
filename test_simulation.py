"""
Test Arduino Telemetry Simulation
This simulates Arduino telemetry data without hardware for testing the dashboard.
"""

import json
import time
import random
import math
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse

HOST = '127.0.0.1'
PORT = 5000

# Simulated vehicle data
vehicles = {
    1: {
        "vid": 1,
        "driver": "John Doe",
        "did": 4567,
        "speed": 85,
        "battery": 100,
        "lat": 37.7500,
        "lon": -122.4500,
        "start_time": time.time()
    },
    2: {
        "vid": 2,
        "driver": "Jane Smith",
        "did": 8912,
        "speed": 45,
        "battery": 100,
        "lat": 37.7600,
        "lon": -122.4400,
        "start_time": time.time()
    },
    3: {
        "vid": 3,
        "driver": "Bob Johnson",
        "did": 3456,
        "speed": 120,
        "battery": 100,
        "lat": 37.7700,
        "lon": -122.4300,
        "start_time": time.time()
    }
}

def simulate_speed(elapsed_time):
    """Simulate realistic speed with sinusoidal pattern"""
    base_speed = 80.0 + math.sin(elapsed_time / 5.0) * 60.0
    noise = random.randint(-10, 10)
    speed = int(base_speed + noise)
    return max(0, min(200, speed))

def simulate_battery(start_battery, elapsed_time):
    """Simulate battery discharge"""
    discharge = elapsed_time / 300.0  # 1% per 5 minutes
    fluctuation = random.randint(-2, 2)
    battery = int(start_battery - discharge + fluctuation)
    return max(0, min(100, battery))

def simulate_gps(start_lat, start_lon, elapsed_time):
    """Simulate GPS movement"""
    # Random walk
    lat_change = random.randint(-10, 10) / 100000.0
    lon_change = random.randint(-10, 10) / 100000.0
    
    lat = start_lat + lat_change
    lon = start_lon + lon_change
    
    # Keep in SF Bay Area
    lat = max(37.7000, min(37.8500, lat))
    lon = max(-122.5500, min(-122.3500, lon))
    
    return lat, lon

def update_telemetry():
    """Update all vehicle telemetry"""
    current_time = time.time()
    
    for vid, vehicle in vehicles.items():
        elapsed = current_time - vehicle["start_time"]
        
        vehicle["speed"] = simulate_speed(elapsed)
        vehicle["battery"] = simulate_battery(100, elapsed)
        vehicle["lat"], vehicle["lon"] = simulate_gps(vehicle["lat"], vehicle["lon"], elapsed)
        vehicle["ts"] = int(elapsed * 1000)
        vehicle["server_timestamp"] = int(current_time * 1000)

class TelemetryHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed_path = urlparse(self.path)
        
        # Update telemetry before each request
        update_telemetry()
        
        if parsed_path.path == '/' or parsed_path.path == '/dashboard.html':
            # Serve dashboard.html
            try:
                with open('dashboard.html', 'r', encoding='utf-8') as f:
                    content = f.read()
                self.send_response(200)
                self.send_header('Content-type', 'text/html')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(content.encode())
            except FileNotFoundError:
                self.send_response(404)
                self.send_header('Content-type', 'text/html')
                self.end_headers()
                self.wfile.write(b'<h1>dashboard.html not found</h1>')
        
        elif parsed_path.path == '/api/telemetry':
            # Return all vehicle telemetry
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            telemetry_list = list(vehicles.values())
            response = json.dumps(telemetry_list)
            self.wfile.write(response.encode())
        
        elif parsed_path.path.startswith('/api/telemetry/'):
            # Return specific vehicle
            try:
                vid = int(parsed_path.path.split('/')[-1])
                if vid in vehicles:
                    self.send_response(200)
                    self.send_header('Content-type', 'application/json')
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.end_headers()
                    response = json.dumps(vehicles[vid])
                    self.wfile.write(response.encode())
                else:
                    self.send_response(404)
                    self.send_header('Content-type', 'application/json')
                    self.end_headers()
                    self.wfile.write(json.dumps({"error": "Vehicle not found"}).encode())
            except ValueError:
                self.send_response(400)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"error": "Invalid vehicle ID"}).encode())
        
        elif parsed_path.path == '/api/status':
            # Return server status
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            status = {
                "status": "online",
                "vehicle_count": len(vehicles),
                "vehicle_ids": list(vehicles.keys()),
                "timestamp": int(time.time() * 1000)
            }
            response = json.dumps(status)
            self.wfile.write(response.encode())
        
        else:
            self.send_response(404)
            self.end_headers()
    
    def log_message(self, format, *args):
        # Print simplified logs
        if '/api/telemetry' in args[0] and 'GET' in format:
            print(f"[API REQUEST] Sending data for {len(vehicles)} vehicles")
        elif '/api/' in args[0]:
            print(f"[API] {args[0]}")
        elif args[0] == '/' or 'dashboard.html' in args[0]:
            print(f"[DASHBOARD] Serving dashboard.html")

def main():
    print("=" * 70)
    print("  Vehicle Telemetry TEST Server (Simulated Data)")
    print("=" * 70)
    print(f"  Dashboard: http://{HOST}:{PORT}/")
    print(f"  API:       http://{HOST}:{PORT}/api/telemetry")
    print("=" * 70)
    print(f"  Simulating {len(vehicles)} vehicles:")
    for vid, v in vehicles.items():
        print(f"    - Vehicle {vid}: {v['driver']}")
    print("=" * 70)
    print("\n[INFO] Starting HTTP server...")
    print("[INFO] Server is RUNNING - Keep this window open!")
    print("[INFO] Press Ctrl+C to stop\n")
    
    try:
        server = HTTPServer((HOST, PORT), TelemetryHandler)
        print(f"[SUCCESS] Server listening on http://{HOST}:{PORT}")
        print("[INFO] Open browser to http://127.0.0.1:8080/\n")
        server.serve_forever()
    except OSError as e:
        if "address already in use" in str(e).lower():
            print(f"\n[ERROR] Port {PORT} is already in use!")
            print(f"[FIX] Either:")
            print(f"  1. Close other program using port {PORT}")
            print(f"  2. Change PORT in this file to 3000 or 5000")
        else:
            print(f"[ERROR] {e}")
    except KeyboardInterrupt:
        print("\n[INFO] Shutting down server...")
    except Exception as e:
        print(f"[ERROR] {e}")

if __name__ == "__main__":
    main()
