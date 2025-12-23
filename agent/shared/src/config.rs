/// Agent configuration
use serde::{Deserialize, Serialize};
use std::path::PathBuf;

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct AgentConfig {
    pub device_id: String,
    pub server_url: String,
    pub grpc_endpoint: String,
    pub api_endpoint: String,
    pub policy_cache_path: PathBuf,
    pub log_level: String,
    pub heartbeat_interval_secs: u64,
    pub telemetry_batch_size: usize,
    pub telemetry_flush_interval_secs: u64,
}

impl Default for AgentConfig {
    fn default() -> Self {
        Self {
            device_id: uuid::Uuid::new_v4().to_string(),
            server_url: "http://localhost:8000".to_string(),
            grpc_endpoint: "http://localhost:50051".to_string(),
            api_endpoint: "http://localhost:8000/api/v1".to_string(),
            policy_cache_path: PathBuf::from("./policy_cache.json"),
            log_level: "info".to_string(),
            heartbeat_interval_secs: 30,
            telemetry_batch_size: 100,
            telemetry_flush_interval_secs: 5,
        }
    }
}

impl AgentConfig {
    pub fn load_from_file(path: &str) -> anyhow::Result<Self> {
        let content = std::fs::read_to_string(path)?;
        let config: AgentConfig = serde_json::from_str(&content)?;
        Ok(config)
    }

    pub fn save_to_file(&self, path: &str) -> anyhow::Result<()> {
        let content = serde_json::to_string_pretty(self)?;
        std::fs::write(path, content)?;
        Ok(())
    }
}

