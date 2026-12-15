use super::Mac;
pub struct Config {
    pub run: u32,
    pub channel: u8,
    pub id: Mac,
    pub ssid: Vec<u8>,
    pub router_pw: Vec<u8>,
    pub mesh_pw: Vec<u8>,
}
fn hex(s: &str) -> Option<Vec<u8>> {
    if !s.is_ascii() || s.len() % 2 != 0 {
        return None;
    }
    (0..s.len())
        .step_by(2)
        .map(|i| u8::from_str_radix(&s[i..i + 2], 16).ok())
        .collect()
}
pub fn parse(line: &str) -> Option<Config> {
    let fields: Vec<_> = line.split_ascii_whitespace().collect();
    let ["RUN", run, ch, id, ssid, rp, mp] = fields.as_slice() else {
        return None;
    };
    let cfg = Config {
        run: run.parse().ok()?,
        channel: ch.parse().ok()?,
        id: hex(id)?.try_into().ok()?,
        ssid: hex(ssid)?,
        router_pw: hex(rp)?,
        mesh_pw: hex(mp)?,
    };
    if !(1..=13).contains(&cfg.channel) {
        return None;
    }
    if !(1..=32).contains(&cfg.ssid.len()) {
        return None;
    }
    if [&cfg.router_pw, &cfg.mesh_pw]
        .iter()
        .any(|p| !(8..=63).contains(&p.len()) || p.contains(&0))
    {
        return None;
    }
    Some(cfg)
}
#[cfg(test)]
mod tests {
    use super::*;
    const INPUT: &str = "RUN 1 6 021122334455 74657374 4141414141414141 4242424242424242";
    #[test]
    fn settings() {
        let cfg = parse(INPUT).expect("valid run");
        assert_eq!(
            (cfg.run, cfg.channel, cfg.id),
            (1, 6, [2, 17, 34, 51, 68, 85])
        );
        assert_eq!(cfg.ssid, b"test");
        assert_eq!(cfg.router_pw, b"AAAAAAAA");
        assert_eq!(cfg.mesh_pw, b"BBBBBBBB");
    }
    #[test]
    fn channel() {
        assert!(parse(&INPUT.replace(" 6 ", " 14 ")).is_none());
    }
    #[test]
    fn ssid() {
        assert!(parse(&INPUT.replace("74657374", &"41".repeat(33))).is_none());
    }
    #[test]
    fn password() {
        assert!(parse(&INPUT.replace("4141414141414141", "41")).is_none());
    }
}

pub fn target(line: &str) -> Option<(Mac, Vec<u8>)> {
    let fields: Vec<_> = line.split_ascii_whitespace().collect();
    let ["MOVE", ap, ssid] = fields.as_slice() else {
        return None;
    };
    let name = hex(ssid)?;
    if name.len() > 32 {
        return None;
    };
    Some((hex(ap)?.try_into().ok()?, name))
}
#[cfg(test)]
mod move_tests {
    use super::*;
    #[test]
    fn move_fields() {
        assert_eq!(
            target("MOVE 1234567890ab 4142"),
            Some(([18, 52, 86, 120, 144, 171], b"AB".to_vec()))
        );
    }
    #[test]
    fn oversize_move() {
        assert!(target(&format!("MOVE 1234567890ab {}", "41".repeat(33))).is_none());
    }
}
pub fn anchor(line: &str) -> Option<Mac> {
    hex(line.strip_prefix("ANCHOR ")?)?.try_into().ok()
}
#[cfg(test)]
mod reference {
    use super::*;
    #[test]
    fn anchor_input() {
        assert_eq!(anchor("ANCHOR 010203040506"), Some([1, 2, 3, 4, 5, 6]));
    }
}
