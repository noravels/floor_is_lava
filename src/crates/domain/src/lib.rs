//! Donanımdan bağımsız domain katmanı.

#[cfg(test)]
mod tests {
    #[test]
    fn host_is_macos_arm64() {
        assert_eq!(std::env::consts::OS, "macos");
        assert_eq!(std::env::consts::ARCH, "aarch64");
    }
}
