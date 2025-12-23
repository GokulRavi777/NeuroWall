/// Policy management and validation
use serde::{Deserialize, Serialize};
use std::fs;
use std::path::PathBuf;
use anyhow::Result;
use chrono::Utc;

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct FirewallRule {
    pub id: u32,
    pub name: String,
    pub action: String, // "allow" or "deny"
    pub destination_ip: Option<String>,
    pub destination_port: Option<u16>,
    pub domain: Option<String>,
    pub protocol: Option<String>, // "tcp", "udp", "icmp", "any"
    pub application_id: Option<u32>,
    pub priority: u32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Policy {
    pub policy_id: String,
    pub device_id: String,
    pub rules: Vec<FirewallRule>,
    pub signature: String,
    pub generated_at: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct PolicyCache {
    pub current_policy: Option<Policy>,
    pub rules_by_priority: Vec<FirewallRule>,
    pub last_updated: String,
}

impl PolicyCache {
    pub fn new() -> Self {
        Self {
            current_policy: None,
            rules_by_priority: Vec::new(),
            last_updated: Utc::now().to_rfc3339(),
        }
    }

    pub fn load_from_file(path: &PathBuf) -> Result<Self> {
        if path.exists() {
            let content = fs::read_to_string(path)?;
            let cache: PolicyCache = serde_json::from_str(&content)?;
            Ok(cache)
        } else {
            Ok(Self::new())
        }
    }

    pub fn save_to_file(&self, path: &PathBuf) -> Result<()> {
        let content = serde_json::to_string_pretty(self)?;
        fs::write(path, content)?;
        Ok(())
    }

    pub fn update_policy(&mut self, policy: Policy) {
        self.current_policy = Some(policy.clone());
        self.rules_by_priority = policy.rules;
        self.rules_by_priority.sort_by_key(|r| r.priority);
        self.last_updated = Utc::now().to_rfc3339();
    }

    pub fn evaluate_rule(
        &self,
        process_name: &str,
        destination_ip: Option<&str>,
        destination_port: Option<u16>,
        domain: Option<&str>,
        protocol: &str,
    ) -> Option<&FirewallRule> {
        // Match rules in priority order
        for rule in &self.rules_by_priority {
            if rule_matches(rule, destination_ip, destination_port, domain, protocol) {
                return Some(rule);
            }
        }
        None
    }
}

fn rule_matches(
    rule: &FirewallRule,
    destination_ip: Option<&str>,
    destination_port: Option<u16>,
    domain: Option<&str>,
    protocol: &str,
) -> bool {
    // Match destination IP
    if let Some(rule_ip) = &rule.destination_ip {
        if let Some(ip) = destination_ip {
            if rule_ip != ip && rule_ip != "*" {
                return false;
            }
        } else {
            return false;
        }
    }

    // Match destination port
    if let Some(rule_port) = rule.destination_port {
        if let Some(port) = destination_port {
            if rule_port != port && rule_port != 0 {
                return false;
            }
        } else {
            return false;
        }
    }

    // Match domain
    if let Some(rule_domain) = &rule.domain {
        if let Some(dom) = domain {
            if rule_domain != dom && rule_domain != "*" {
                return false;
            }
        } else {
            return false;
        }
    }

    // Match protocol
    if let Some(rule_protocol) = &rule.protocol {
        if rule_protocol != protocol && rule_protocol != "any" {
            return false;
        }
    }

    true
}

