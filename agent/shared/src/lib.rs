/// Shared types and utilities for NeuroWall agents
pub mod proto {
    include!(concat!(env!("OUT_DIR"), "/neurowall.proto.rs"));
}

pub mod config;
pub mod policy;
pub mod telemetry;

pub use config::*;
pub use policy::*;
pub use telemetry::*;

