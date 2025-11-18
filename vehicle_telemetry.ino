/*
 * Vehicle Telemetry System - Arduino Uno
 * 
 * Description: Simulates vehicle telemetry (speed, battery, GPS) and transmits
 *              JSON data via Serial to localhost Python bridge at 1 Hz.
 * 
 * Hardware: Arduino Uno
 * Communication: USB Serial at 115200 baud
 * Data Format: JSON (newline-delimited)
 */

// ============================================================================
// CONFIGURATION (Change for each vehicle)
// ============================================================================
const int VEHICLE_ID = 1;                    // Unique ID (1-99)
const char DRIVER_NAME[] = "John Doe";       // Driver name (max 15 chars)
const int DRIVER_ID = 4567;                  // Driver ID (1000-9999)
const unsigned long SEND_INTERVAL = 1000;    // Transmission interval (ms)

// ============================================================================
// DATA STRUCTURES
// ============================================================================
typedef struct {
    int vehicle_id;
    char driver_name[16];
    int driver_id;
    int speed;              // 0-200 km/h
    int battery_level;      // 0-100 %
    float latitude;         // GPS coordinate
    float longitude;        // GPS coordinate
    unsigned long timestamp; // millis()
} TelemetryData;

// ============================================================================
// GLOBAL VARIABLES
// ============================================================================
static float gps_lat = 37.7500;   // Starting GPS position (San Francisco)
static float gps_lon = -122.4500;
static float battery_start = 100.0;
static unsigned long boot_time = 0;

// ============================================================================
// SENSOR SIMULATION MODULE
// ============================================================================

/**
 * Simulate vehicle speed sensor
 * Returns: Speed in km/h (0-200)
 * Algorithm: Sinusoidal pattern with random noise
 */
int simulate_speed_sensor() {
    unsigned long t = millis();
    float base_speed = 80.0 + sin(t / 5000.0) * 60.0;
    int noise = random(-10, 11);
    int speed = (int)(base_speed + noise);
    
    // Clamp to valid range
    if (speed < 0) speed = 0;
    if (speed > 200) speed = 200;
    
    return speed;
}

/**
 * Simulate battery level sensor
 * Returns: Battery percentage (0-100)
 * Algorithm: Linear discharge over time with random fluctuation
 */
int simulate_battery_sensor() {
    unsigned long t = millis();
    // Discharge 1% every 5 minutes (300000 ms)
    float discharge = (t / 300000.0);
    float current_level = battery_start - discharge;
    
    // Add random fluctuation ±2%
    int fluctuation = random(-2, 3);
    int battery = (int)(current_level + fluctuation);
    
    // Clamp to valid range
    if (battery < 0) battery = 0;
    if (battery > 100) battery = 100;
    
    return battery;
}

/**
 * Simulate GPS module
 * Parameters: Pointers to latitude and longitude
 * Algorithm: Random walk from starting position
 */
void simulate_gps_module(float* lat, float* lon) {
    // Random walk: ±0.0001 degrees per update (~11 meters)
    float lat_change = (random(-10, 11)) / 100000.0;
    float lon_change = (random(-10, 11)) / 100000.0;
    
    gps_lat += lat_change;
    gps_lon += lon_change;
    
    // Keep within San Francisco Bay Area bounds
    if (gps_lat < 37.7000) gps_lat = 37.7000;
    if (gps_lat > 37.8500) gps_lat = 37.8500;
    if (gps_lon < -122.5500) gps_lon = -122.5500;
    if (gps_lon > -122.3500) gps_lon = -122.3500;
    
    *lat = gps_lat;
    *lon = gps_lon;
}

// ============================================================================
// DATA ACQUISITION MODULE
// ============================================================================

/**
 * Read all sensors and populate telemetry structure
 * Parameters: Pointer to TelemetryData struct
 */
void read_telemetry_data(TelemetryData* data) {
    data->vehicle_id = VEHICLE_ID;
    strncpy(data->driver_name, DRIVER_NAME, 15);
    data->driver_name[15] = '\0';
    data->driver_id = DRIVER_ID;
    data->speed = simulate_speed_sensor();
    data->battery_level = simulate_battery_sensor();
    simulate_gps_module(&data->latitude, &data->longitude);
    data->timestamp = millis();
}

/**
 * Get current timestamp
 * Returns: Milliseconds since boot
 */
unsigned long get_timestamp() {
    return millis();
}

// ============================================================================
// COMMUNICATION MODULE
// ============================================================================

/**
 * Initialize Serial communication
 */
void init_communication() {
    Serial.begin(115200);
    
    // Wait for Serial port to be ready (timeout 2 seconds)
    unsigned long start = millis();
    while (!Serial && (millis() - start < 2000)) {
        ; // Wait
    }
    
    Serial.println("{\"status\":\"Arduino Telemetry System Ready\"}");
}

/**
 * Send telemetry data as JSON over Serial
 * Parameters: Pointer to TelemetryData struct
 */
void send_telemetry_json(TelemetryData* data) {
    // Build JSON string using char buffer
    char json_buffer[256];
    
    snprintf(json_buffer, sizeof(json_buffer),
        "{\"vid\":%d,\"driver\":\"%s\",\"did\":%d,\"speed\":%d,\"battery\":%d,\"lat\":%.5f,\"lon\":%.5f,\"ts\":%lu}",
        data->vehicle_id,
        data->driver_name,
        data->driver_id,
        data->speed,
        data->battery_level,
        data->latitude,
        data->longitude,
        data->timestamp
    );
    
    Serial.println(json_buffer);
}

// ============================================================================
// MAIN LOOP
// ============================================================================

/**
 * Setup function - runs once at boot
 */
void setup() {
    // Initialize communication
    init_communication();
    
    // Seed random number generator from analog noise
    randomSeed(analogRead(0));
    
    // Record boot time
    boot_time = millis();
    
    // Send boot message
    Serial.print("{\"info\":\"Vehicle ");
    Serial.print(VEHICLE_ID);
    Serial.print(" initialized - Driver: ");
    Serial.print(DRIVER_NAME);
    Serial.println("\"}");
}

/**
 * Main loop - runs continuously
 */
void loop() {
    static unsigned long last_send_time = 0;
    unsigned long current_time = millis();
    
    // Check if it's time to send telemetry
    if (current_time - last_send_time >= SEND_INTERVAL) {
        TelemetryData telemetry;
        
        // Read sensor data
        read_telemetry_data(&telemetry);
        
        // Send via Serial
        send_telemetry_json(&telemetry);
        
        // Update last send time
        last_send_time = current_time;
    }
    
    // Optional: Handle incoming Serial commands (future expansion)
    if (Serial.available() > 0) {
        // Read and discard for now
        while (Serial.available()) {
            Serial.read();
        }
    }
}
