/// NeuroWall Windows Agent
/// Uses Windows Filtering Platform (WFP) for kernel-level packet filtering
use anyhow::Result;
use neurowall_shared::{AgentConfig, PolicyCache, TelemetryEntry};
use std::sync::Arc;
use tokio::sync::RwLock;
use tracing::{info, error, warn};

mod wfp;
mod network;
mod grpc_client;
mod telemetry_collector;

use grpc_client::GrpcClient;
use telemetry_collector::TelemetryCollector;

#[tokio::main]
async fn main() -> Result<()> {
    // Initialize logging
    tracing_subscriber::fmt::init();

    info!("Starting NeuroWall Windows Agent");

    // Load configuration
    let config = AgentConfig::load_from_file("config.json")
        .unwrap_or_else(|_| {
            warn!("Config file not found, using defaults");
            let default = AgentConfig::default();
            default.save_to_file("config.json").ok();
            default
        });

    info!("Device ID: {}", config.device_id);

    // Load policy cache
    let policy_cache = Arc::new(RwLock::new(
        PolicyCache::load_from_file(&config.policy_cache_path)
            .unwrap_or_else(|_| PolicyCache::new())
    ));

    // Initialize gRPC client
    let grpc_client = GrpcClient::new(&config.grpc_endpoint).await?;

    // Register device
    grpc_client.register_device(&config).await?;

    // Initialize WFP filter engine
    let filter_engine = wfp::FilterEngine::new(policy_cache.clone())?;

    // Start telemetry collector
    let telemetry_collector = TelemetryCollector::new(
        config.clone(),
        grpc_client.clone(),
        policy_cache.clone(),
    );

    // Start background tasks
    let config_clone = config.clone();
    let grpc_clone = grpc_client.clone();
    let policy_cache_clone = policy_cache.clone();
    tokio::spawn(async move {
        heartbeat_loop(config_clone, grpc_clone, policy_cache_clone).await;
    });

    // Start network monitoring
    info!("Starting network monitoring...");
    network::start_monitoring(filter_engine, telemetry_collector).await?;

    Ok(())
}

async fn heartbeat_loop(
    config: AgentConfig,
    grpc_client: GrpcClient,
    policy_cache: Arc<RwLock<PolicyCache>>,
) {
    let mut interval = tokio::time::interval(
        tokio::time::Duration::from_secs(config.heartbeat_interval_secs)
    );

    loop {
        interval.tick().await;

        match grpc_client.send_heartbeat(&config).await {
            Ok(response) => {
                if response.policy_updated {
                    info!("Policy update available, fetching...");
                    match grpc_client.get_policy(&config.device_id).await {
                        Ok(policy) => {
                            let mut cache = policy_cache.write().await;
                            cache.update_policy(policy);
                            cache.save_to_file(&config.policy_cache_path).ok();
                            info!("Policy updated successfully");
                        }
                        Err(e) => error!("Failed to fetch policy: {}", e),
                    }
                }
            }
            Err(e) => error!("Heartbeat failed: {}", e),
        }
    }
}

