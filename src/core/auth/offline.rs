use uuid::Uuid;

use crate::core::accounts::Account;
use crate::core::auth::MinecraftSession;

/// Java's UUID.nameUUIDFromBytes("OfflinePlayer:" + name) uses MD5 with the
/// version/variant bits patched in, so it is not the same as UUID v3 with an
/// arbitrary namespace.
pub fn offline_uuid(name: &str) -> String {
    let digest = md5::compute(format!("OfflinePlayer:{name}"));
    let mut bytes = digest.0;
    bytes[6] = (bytes[6] & 0x0f) | 0x30;
    bytes[8] = (bytes[8] & 0x3f) | 0x80;
    Uuid::from_bytes(bytes).to_string()
}

/// Fallback session for an already-verified Microsoft account when Microsoft or
/// Xbox sign-in servers are temporarily unreachable (singleplayer only).
pub fn session(account: &Account) -> MinecraftSession {
    MinecraftSession {
        username: account.username.clone(),
        uuid: account.uuid.replace('-', ""),
        access_token: "0".to_string(),
        xuid: None,
        user_type: "legacy".to_string(),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn offline_uuid_matches_java_algorithm() {
        assert_eq!(
            offline_uuid("Notch"),
            "b50ad385-829d-3141-a216-7e7d7539ba7f"
        );
        assert_eq!(
            offline_uuid("E2EUser"),
            "b5aafda2-30b0-32ae-8aac-ea21cbc5841d"
        );
    }
}
