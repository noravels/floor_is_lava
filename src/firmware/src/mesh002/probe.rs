use super::Mac;

#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Packet {
    pub run: u32,
    pub phase: u32,
    pub src: Mac,
    pub seq: u32,
    pub reply: bool,
}
pub const SIZE: usize = 19;
impl Packet {
    pub fn encode(self) -> [u8; SIZE] {
        let mut data = [0; SIZE];
        data[0..4].copy_from_slice(&self.run.to_be_bytes());
        data[4..8].copy_from_slice(&self.phase.to_be_bytes());
        data[8..14].copy_from_slice(&self.src);
        data[14..18].copy_from_slice(&self.seq.to_be_bytes());
        data[18] = self.reply.into();
        data
    }
    pub fn decode(data: &[u8]) -> Option<Self> {
        if data.len() != SIZE || data[18] > 1 {
            return None;
        }
        Some(Self {
            run: u32::from_be_bytes(data[..4].try_into().ok()?),
            phase: u32::from_be_bytes(data[4..8].try_into().ok()?),
            src: data[8..14].try_into().ok()?,
            seq: u32::from_be_bytes(data[14..18].try_into().ok()?),
            reply: data[18] == 1,
        })
    }
    pub fn response(self, run: u32, phase: u32, from: Mac) -> Option<Self> {
        if self.run != run {
            return None;
        }
        if self.phase != phase {
            return None;
        }
        if self.src != from {
            return None;
        }
        if self.reply {
            return None;
        }
        Some(Self {
            reply: true,
            ..self
        })
    }
}
#[cfg(test)]
mod tests {
    use super::*;
    const P: Packet = Packet {
        run: 1,
        phase: 2,
        src: [3; 6],
        seq: u32::MAX,
        reply: false,
    };
    #[test]
    fn request_wire() {
        assert_eq!(
            P.encode(),
            [0, 0, 0, 1, 0, 0, 0, 2, 3, 3, 3, 3, 3, 3, 255, 255, 255, 255, 0]
        );
    }
    #[test]
    fn request_decode() {
        assert_eq!(Packet::decode(&P.encode()), Some(P));
    }
    #[test]
    fn unknown_kind() {
        let mut data = P.encode();
        data[18] = 2;
        assert_eq!(Packet::decode(&data), None);
    }
    #[test]
    fn reply_identity() {
        let reply = P.response(1, 2, P.src);
        assert_eq!(reply, Some(Packet { reply: true, ..P }));
        assert_eq!(Packet::decode(&reply.unwrap().encode()), reply);
    }
    #[test]
    fn wrong_run() {
        assert_eq!(P.response(9, 2, P.src), None);
    }
    #[test]
    fn wrong_phase() {
        assert_eq!(P.response(1, 9, P.src), None);
    }
    #[test]
    fn wrong_sender() {
        assert_eq!(P.response(1, 2, [4; 6]), None);
    }
    #[test]
    fn no_loop() {
        assert_eq!(Packet { reply: true, ..P }.response(1, 2, P.src), None);
    }
}
