/// Telemetry collection and batching
use anyhow::Result;
use neurowall_shared::{AgentConfig, PolicyCache, TelemetryEntry};
use crate::grpc_client::GrpcClient;
use std::sync::Arc;
use tokio::sync::RwLock;
use tokio::time::{interval, Duration};
use std::collections::VecDeque;

pub struct TelemetryCollector {
    config: AgentConfig,
    grpc_client: GrpcClient,
    policy_cache: Arc<RwLock<PolicyCache>>,
    buffer: Arc<RwLock<VecDeque<TelemetryEntry>>>,
}

impl TelemetryCollector {
    pub fn new(
        config: AgentConfig,
        grpc_client: GrpcClient,
        policy_cache: Arc<RwLock<PolicyCache>>,
    ) -> Self {
        let collector = Self {
            config: config.clone(),
            grpc_client,
            policy_cache,
            buffer: Arc::new(RwLock::new(VecDeque::new())),
        };

        // Start flush task
        let buffer_clone = collector.buffer.clone();
        let grpc_clone = collector.grpc_client.clone();
        let device_id = config.device_id.clone();
        let flush_interval = config.telemetry_flush_interval_secs;
        let batch_size = config.telemetry_batch_size;

        tokio::spawn(async move {
            let mut interval = interval(Duration::from_secs(flush_interval));
            loop {
                interval.tick().await;
                
                let mut buffer = buffer_clone.write().await;
                if buffer.len() >= batch_size || !buffer.is_empty() {
                    let entries: Vec<TelemetryEntry> = buffer.drain(..).collect();
                    drop(buffer);
                    
                    if let Err(e) = grpc_clone.send_telemetry(&device_id, entries).await {
                        eprintln!("Failed to send telemetry: {}", e);
                    }
                }
            }
        });

        collector
    }

    pub async fn collect(
        &self,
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
    ) {
        let entry = TelemetryEntry::new(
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
        );

        let mut buffer = self.buffer.write().await;
        buffer.push_back(entry);

        // Flush if buffer is full
        if buffer.len() >= self.config.telemetry_batch_size {
            let entries: Vec<TelemetryEntry> = buffer.drain(..).collect();
            drop(buffer);
            
            if let Err(e) = self.grpc_client.send_telemetry(&self.config.device_id, entries).await {
                eprintln!("Failed to send telemetry: {}", e);
            }
        }
    }
}

