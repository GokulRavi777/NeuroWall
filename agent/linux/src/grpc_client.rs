/// gRPC client for communication with backend
use anyhow::Result;
use neurowall_shared::{AgentConfig, Policy, TelemetryEntry};
use neurowall_shared::proto::*;
use tonic::Request;
use tracing::info;

#[derive(Clone)]
pub struct GrpcClient {
    telemetry_client: telemetry_service_client::TelemetryServiceClient<tonic::transport::Channel>,
    policy_client: policy_service_client::PolicyServiceClient<tonic::transport::Channel>,
}

impl GrpcClient {
    pub async fn new(endpoint: &str) -> Result<Self> {
        let channel = tonic::transport::Channel::from_shared(endpoint.to_string())?
            .connect()
            .await?;

        let telemetry_client = telemetry_service_client::TelemetryServiceClient::new(channel.clone());
        let policy_client = policy_service_client::PolicyServiceClient::new(channel);

        Ok(Self {
            telemetry_client,
            policy_client,
        })
    }

    pub async fn register_device(&self, config: &AgentConfig) -> Result<()> {
        let hostname = hostname::get()
            .unwrap_or_else(|_| std::ffi::OsString::from("unknown"))
            .to_string_lossy()
            .to_string();

        let request = Request::new(DeviceRegistration {
            device_id: config.device_id.clone(),
            hostname,
            platform: "linux".to_string(),
            ip_address: None,
            mac_address: None,
            agent_version: env!("CARGO_PKG_VERSION").to_string(),
        });

        let response = self.policy_client.register_device(request).await?;
        info!("Device registered: {:?}", response.get_ref());
        Ok(())
    }

    pub async fn send_heartbeat(&self, config: &AgentConfig) -> Result<HeartbeatResponse> {
        let hostname = hostname::get()
            .unwrap_or_else(|_| std::ffi::OsString::from("unknown"))
            .to_string_lossy()
            .to_string();

        let request = Request::new(HeartbeatRequest {
            device_id: config.device_id.clone(),
            hostname,
            platform: "linux".to_string(),
            agent_version: env!("CARGO_PKG_VERSION").to_string(),
        });

        let response = self.telemetry_client.heartbeat(request).await?;
        Ok(response.into_inner())
    }

    pub async fn get_policy(&self, device_id: &str) -> Result<Policy> {
        let request = Request::new(PolicyRequest {
            device_id: device_id.to_string(),
        });

        let response = self.policy_client.get_policy(request).await?;
        let policy_response = response.into_inner();

        // Convert proto PolicyResponse to shared Policy
        let policy = Policy {
            policy_id: policy_response.policy_id,
            device_id: policy_response.device_id,
            rules: policy_response.rules.into_iter().map(|r| {
                neurowall_shared::FirewallRule {
                    id: r.id,
                    name: r.name,
                    action: r.action,
                    destination_ip: r.destination_ip,
                    destination_port: r.destination_port.map(|p| p as u16),
                    domain: r.domain,
                    protocol: r.protocol,
                    application_id: r.application_id.map(|a| a as u32),
                    priority: r.priority,
                }
            }).collect(),
            signature: policy_response.signature,
            generated_at: policy_response.generated_at,
        };

        Ok(policy)
    }

    pub async fn send_telemetry(&self, device_id: &str, entries: Vec<TelemetryEntry>) -> Result<()> {
        let proto_entries: Vec<_> = entries.into_iter().map(|e| {
            neurowall_shared::proto::TelemetryEntry {
                process_id: e.process_id,
                process_name: e.process_name,
                destination_ip: e.destination_ip,
                destination_port: e.destination_port.map(|p| p as u32),
                domain: e.domain,
                protocol: e.protocol,
                bytes_sent: e.bytes_sent,
                bytes_received: e.bytes_received,
                action_taken: e.action_taken,
                rule_applied: e.rule_applied.map(|r| r as u32),
                timestamp: e.timestamp.timestamp(),
            }
        }).collect();

        let request = Request::new(TelemetryBatch {
            device_id: device_id.to_string(),
            entries: proto_entries,
        });

        self.telemetry_client.send_telemetry(request).await?;
        Ok(())
    }
}

