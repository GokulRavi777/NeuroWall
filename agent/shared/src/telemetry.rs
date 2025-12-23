/// Telemetry data structures
use serde::{Deserialize, Serialize};
use chrono::{DateTime, Utc};

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct TelemetryEntry {
    pub process_id: u32,
    pub process_name: String,
    pub destination_ip: Option<String>,
    pub destination_port: Option<u16>,
    pub domain: Option<String>,
    pub protocol: String,
    pub bytes_sent: u64,
    pub bytes_received: u64,
    pub action_taken: String, // "allow" or "deny"
    pub rule_applied: Option<u32>,
    pub timestamp: DateTime<Utc>,
}

impl TelemetryEntry {
    pub fn new(
        process_id: u32,
        process_name: String,
        destination_ip: Option<String>,
        destination_port: Option<u16>,
        domain: Option<String>,
        protocol: String,
        bytes_sent: u64,
        bytes_received: u64,
        action_taken: String,
        rule_applied: Option<u32>,
    ) -> Self {
        Self {
            process_id,
            process_name,
            destination_ip,
            destination_port,
            domain,
            protocol,
            bytes_sent,
            bytes_received,
            action_taken,
            rule_applied,
            timestamp: Utc::now(),
        }
    }
}

