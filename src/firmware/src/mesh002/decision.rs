pub type Mac = [u8; 6];
#[derive(Default)]
pub struct Control {
    state: State,
    root: Option<Mac>,
}
#[derive(Default)]
enum State {
    #[default]
    Star,
    Moving(u64),
    Via,
    Returning(u64),
    Failed,
}
#[derive(Debug, PartialEq)]
pub enum Action {
    None,
    Anchor,
    Move,
    Return,
    RootError,
    Timeout,
    Confirm,
    Restored,
}
pub enum Event {
    Anchor(Mac),
    Start,
    Tick,
    Root(Mac),
    Failure,
    Confirm,
    Lost,
    Restored,
}
impl Control {
    pub fn step(&mut self, now: u64, event: Event) -> Action {
        match event {
            Event::Anchor(mac) if self.root.is_some_and(|v| v != mac) => {
                self.state = State::Failed;
                Action::RootError
            }
            Event::Anchor(mac) => {
                self.root = Some(mac);
                Action::Anchor
            }
            Event::Start if self.root.is_some() && matches!(self.state, State::Star) => {
                self.state = State::Moving(now);
                Action::Move
            }
            Event::Tick if matches!(self.state,State::Moving(t) if now-t>=60000) => {
                self.state = State::Returning(now);
                Action::Return
            }
            Event::Root(mac) if self.root.is_some_and(|v| v != mac) => {
                self.state = State::Failed;
                Action::RootError
            }
            Event::Failure if matches!(self.state, State::Moving(_)) => {
                self.state = State::Returning(now);
                Action::Return
            }
            Event::Confirm if matches!(self.state,State::Moving(t) if now-t<=60000) => {
                self.state = State::Via;
                Action::Confirm
            }
            Event::Lost if matches!(self.state, State::Via | State::Moving(_)) => {
                self.state = State::Returning(now);
                Action::Return
            }
            Event::Tick if matches!(self.state,State::Returning(t) if now-t>=60000) => {
                self.state = State::Failed;
                Action::Timeout
            }
            Event::Restored if matches!(self.state,State::Returning(t) if now-t<=60000) => {
                self.state = State::Star;
                Action::Restored
            }
            _ => Action::None,
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn move_once_from_star() {
        let mut c = Control::default();
        c.step(0, Event::Anchor([1; 6]));
        assert_eq!(c.step(5, Event::Start), Action::Move);
    }
    #[test]
    fn sixty_seconds() {
        let mut c = Control::default();
        c.step(0, Event::Anchor([1; 6]));
        c.step(5, Event::Start);
        assert_eq!(c.step(60004, Event::Tick), Action::None);
        assert_eq!(c.step(60005, Event::Tick), Action::Return);
    }
    #[test]
    fn repeat_keeps_deadline() {
        let mut c = Control::default();
        c.step(0, Event::Anchor([1; 6]));
        c.step(5, Event::Start);
        c.step(59000, Event::Start);
        assert_eq!(c.step(60005, Event::Tick), Action::Return);
    }
    #[test]
    fn second_root() {
        let mut c = Control::default();
        c.step(0, Event::Anchor([1; 6]));
        for _ in 0..2 {
            assert_eq!(c.step(1, Event::Root([1; 6])), Action::None);
        }
        assert_eq!(c.step(3, Event::Root([2; 6])), Action::RootError);
    }
    #[test]
    fn api_failure() {
        let mut c = Control::default();
        c.step(0, Event::Anchor([1; 6]));
        c.step(5, Event::Start);
        assert_eq!(c.step(6, Event::Failure), Action::Return);
    }
    #[test]
    fn confirmed() {
        let mut c = Control::default();
        c.step(0, Event::Anchor([1; 6]));
        c.step(5, Event::Start);
        assert_eq!(c.step(60005, Event::Confirm), Action::Confirm);
        assert_eq!(c.step(60006, Event::Tick), Action::None);
    }
    #[test]
    fn lost_after_confirm() {
        let mut c = Control::default();
        c.step(0, Event::Anchor([1; 6]));
        c.step(5, Event::Start);
        c.step(9, Event::Confirm);
        assert_eq!(c.step(10, Event::Lost), Action::Return);
    }
    #[test]
    fn lost_before_confirm() {
        let mut c = Control::default();
        c.step(0, Event::Anchor([1; 6]));
        c.step(5, Event::Start);
        assert_eq!(c.step(10, Event::Lost), Action::Return);
    }
    #[test]
    fn return_timeout() {
        let mut c = Control::default();
        c.step(0, Event::Anchor([1; 6]));
        c.step(5, Event::Start);
        c.step(6, Event::Failure);
        assert_eq!(c.step(60006, Event::Tick), Action::Timeout);
        assert_eq!(c.step(60007, Event::Tick), Action::None);
    }
    #[test]
    fn restored() {
        let mut c = Control::default();
        c.step(0, Event::Anchor([1; 6]));
        c.step(5, Event::Start);
        c.step(6, Event::Failure);
        assert_eq!(c.step(60006, Event::Restored), Action::Restored);
        assert_eq!(c.step(60007, Event::Tick), Action::None);
    }
}

#[cfg(test)]
mod probe;

#[cfg(test)]
mod uart;

#[derive(Default)]
pub struct Target {
    pub ap: Option<Mac>,
    seen: bool,
}
impl Target {
    pub fn update(&mut self, parent: Option<Mac>) -> bool {
        if self.ap.is_some() && self.ap == parent {
            self.seen = true;
            return false;
        }
        std::mem::take(&mut self.seen)
    }
}
#[cfg(test)]
mod target_tests {
    use super::*;
    #[test]
    fn loss_after_target() {
        let mut t = Target {
            ap: Some([2; 6]),
            seen: false,
        };
        t.update(Some([2; 6]));
        assert!(t.update(None));
    }
    #[test]
    fn old_disconnect_ignored() {
        let mut t = Target {
            ap: Some([2; 6]),
            seen: false,
        };
        assert!(!t.update(None));
    }
    #[test]
    fn loss_once() {
        let mut t = Target {
            ap: Some([2; 6]),
            seen: false,
        };
        t.update(Some([2; 6]));
        t.update(None);
        assert!(!t.update(None));
    }
    #[test]
    fn anchor_after_election() {
        let mut c = Control::default();
        assert_eq!(c.step(1, Event::Anchor([1; 6])), Action::Anchor);
    }
    #[test]
    fn temporary_root() {
        let mut c = Control::default();
        c.step(1, Event::Root([1; 6]));
        assert_eq!(c.step(2, Event::Root([2; 6])), Action::None);
    }
    #[test]
    fn no_move_before_anchor() {
        let mut c = Control::default();
        c.step(1, Event::Root([1; 6]));
        assert_eq!(c.step(2, Event::Start), Action::None);
    }
    #[test]
    fn anchor_immutable() {
        let mut c = Control::default();
        c.step(1, Event::Anchor([1; 6]));
        assert_eq!(c.step(2, Event::Anchor([2; 6])), Action::RootError);
    }
}
