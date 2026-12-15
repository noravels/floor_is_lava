use std::{io::Read, thread, time::Duration};

pub fn run() {
    thread::Builder::new()
        .stack_size(32 * 1024)
        .spawn(experiment)
        .expect("mesh002 task")
        .join()
        .expect("mesh002 failed");
}

mod decision;
use decision::Mac;
mod probe;
mod radio;
mod uart;

#[derive(Default)]
struct Lines(Vec<u8>);
impl Lines {
    fn poll(&mut self) -> Option<String> {
        let mut input = std::io::stdin().lock();
        let mut byte = [0];
        while let Ok(1) = input.read(&mut byte) {
            match byte[0] {
                b'\n' | b'\r' if !self.0.is_empty() => {
                    return Some(String::from_utf8(std::mem::take(&mut self.0)).unwrap_or_default())
                }
                b'\n' | b'\r' => (),
                b if self.0.len() < 385 => self.0.push(b),
                _ => (),
            }
        }
        None
    }
    fn wait(&mut self) -> String {
        loop {
            if let Some(line) = self.poll() {
                return line;
            }
            thread::sleep(Duration::from_millis(10));
        }
    }
}
fn experiment() {
    println!("MESH002_START");
    let mut lines = Lines::default();
    let profile = lines.wait();
    match profile.as_str() {
        "A auto" | "B auto" | "C root" | "C node" => println!("MESH002_CONFIG {profile}"),
        _ => {
            println!("MESH002_INVALID");
            return;
        }
    }
    if let Some(cfg) = uart::parse(&lines.wait()) {
        let _ = radio::start(cfg, &profile, &mut lines);
    } else {
        println!("MESH002_INVALID");
    }
    loop {
        thread::sleep(Duration::from_secs(1));
    }
}
