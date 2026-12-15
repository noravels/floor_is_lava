use super::{probe::Packet, uart::Config, Lines, Mac};
use esp_idf_sys::*;
use std::ptr::{null, null_mut};

fn now() -> u64 {
    unsafe { esp_timer_get_time() as u64 / 1000 }
}
fn hex(data: &[u8]) -> String {
    data.iter().map(|v| format!("{v:02x}")).collect()
}
fn mac(m: Option<Mac>) -> String {
    m.map(|v| hex(&v)).unwrap_or_default()
}

#[derive(Default)]
struct Log {
    run: u32,
    boot: u32,
    sta: Mac,
    ap: Mac,
    phase: u32,
    root: Option<Mac>,
    parent: Option<Mac>,
    layer: i32,
    role: &'static str,
    mode: &'static str,
    fixed: &'static str,
}
impl Log {
    fn refresh(&mut self) {
        unsafe {
            self.role = if esp_mesh_is_root() { "root" } else { "node" };
            self.mode = if esp_mesh_get_self_organized() {
                "auto"
            } else {
                "manual"
            };
            self.layer = esp_mesh_get_layer();
            let mut parent = mesh_addr_t::default();
            let code = esp_mesh_get_parent_bssid(&mut parent);
            self.parent = (code == 0 && parent.addr != [0; 6]).then_some(parent.addr);
            if code != 0 {
                self.record("esp_mesh_get_parent_bssid", code, None, None);
            }
            if self.role == "root" {
                self.root = Some(self.sta);
            }
        }
    }
    fn record(&self, event: &str, code: i32, pkt: Option<Packet>, peer: Option<Mac>) {
        self.record_at(now(), event, code, pkt, peer);
    }
    fn record_at(&self, ms: u64, event: &str, code: i32, pkt: Option<Packet>, peer: Option<Mac>) {
        let (phase, src, seq) = pkt
            .map(|p| (p.phase, hex(&p.src), p.seq.to_string()))
            .unwrap_or((self.phase, String::new(), String::new()));
        let layer = if self.layer > 0 {
            self.layer.to_string()
        } else {
            String::new()
        };
        println!("MESH002 run={} boot={} ms={ms} sta={} ap={} event={event} role={} root={} parent={} layer={layer} mode={} code={code} phase={phase} src={src} seq={seq} peer={} fixed={} logged_ms={} ssid=",self.run,self.boot,hex(&self.sta),hex(&self.ap),self.role,mac(self.root),mac(self.parent),self.mode,mac(peer),self.fixed,now());
    }
    fn call(&self, name: &str, code: i32) -> Result<(), i32> {
        self.record(name, code, None, None);
        if code == 0 {
            Ok(())
        } else {
            Err(code)
        }
    }
}

// ESP-IDF v5.5.5 esp_wifi.h, WIFI_INIT_CONFIG_DEFAULT()
unsafe fn wifi_config() -> wifi_init_config_t {
    wifi_init_config_t {
        osi_funcs: &raw mut g_wifi_osi_funcs,
        wpa_crypto_funcs: g_wifi_default_wpa_crypto_funcs,
        static_rx_buf_num: CONFIG_ESP_WIFI_STATIC_RX_BUFFER_NUM as _,
        dynamic_rx_buf_num: CONFIG_ESP_WIFI_DYNAMIC_RX_BUFFER_NUM as _,
        tx_buf_type: CONFIG_ESP_WIFI_TX_BUFFER_TYPE as _,
        static_tx_buf_num: WIFI_STATIC_TX_BUFFER_NUM as _,
        dynamic_tx_buf_num: WIFI_DYNAMIC_TX_BUFFER_NUM as _,
        rx_mgmt_buf_type: CONFIG_ESP_WIFI_DYNAMIC_RX_MGMT_BUF as _,
        rx_mgmt_buf_num: WIFI_RX_MGMT_BUF_NUM_DEF as _,
        cache_tx_buf_num: WIFI_CACHE_TX_BUFFER_NUM as _,
        csi_enable: WIFI_CSI_ENABLED as _,
        ampdu_rx_enable: WIFI_AMPDU_RX_ENABLED as _,
        ampdu_tx_enable: WIFI_AMPDU_TX_ENABLED as _,
        amsdu_tx_enable: WIFI_AMSDU_TX_ENABLED as _,
        nvs_enable: WIFI_NVS_ENABLED as _,
        nano_enable: WIFI_NANO_FORMAT_ENABLED as _,
        rx_ba_win: WIFI_DEFAULT_RX_BA_WIN as _,
        wifi_task_core_id: WIFI_TASK_CORE_ID as _,
        beacon_max_len: WIFI_SOFTAP_BEACON_MAX_LEN as _,
        mgmt_sbuf_num: WIFI_MGMT_SBUF_NUM as _,
        feature_caps: WIFI_FEATURE_CAPS as _,
        sta_disconnected_pm: WIFI_STA_DISCONNECTED_PM_ENABLED != 0,
        espnow_max_encrypt_num: CONFIG_ESP_WIFI_ESPNOW_MAX_ENCRYPT_NUM as _,
        tx_hetb_queue_num: WIFI_TX_HETB_QUEUE_NUM as _,
        dump_hesigb_enable: WIFI_DUMP_HESIGB_ENABLED != 0,
        magic: WIFI_INIT_CONFIG_MAGIC as _,
    }
}
pub fn start(cfg: Config, profile: &str, lines: &mut Lines) -> Result<(), i32> {
    let mut log = Log {
        run: cfg.run,
        boot: unsafe { esp_random() },
        ..Default::default()
    };
    unsafe {
        let sta = esp_read_mac(log.sta.as_mut_ptr(), esp_mac_type_t_ESP_MAC_WIFI_STA);
        let ap = esp_read_mac(log.ap.as_mut_ptr(), esp_mac_type_t_ESP_MAC_WIFI_SOFTAP);
        log.call("RUN", 0)?;
        log.call("esp_read_mac_sta", sta)?;
        log.call("esp_read_mac_ap", ap)?;
        log.call("nvs_flash_init", nvs_flash_init())?;
        log.call("esp_netif_init", esp_netif_init())?;
        log.call(
            "esp_event_loop_create_default",
            esp_event_loop_create_default(),
        )?;
        let mut netif = null_mut();
        log.call(
            "esp_netif_create_default_wifi_mesh_netifs",
            esp_netif_create_default_wifi_mesh_netifs(&mut netif, null_mut()),
        )?;
        log.call("esp_wifi_init", esp_wifi_init(&wifi_config()))?;
        log.call(
            "esp_wifi_set_storage",
            esp_wifi_set_storage(wifi_storage_t_WIFI_STORAGE_RAM),
        )?;
        log.call("esp_wifi_start", esp_wifi_start())?;
        log.call("esp_mesh_init", esp_mesh_init())?;
        log.call(
            "esp_event_handler_register",
            esp_event_handler_register(MESH_EVENT, ESP_EVENT_ANY_ID, Some(on_event), null_mut()),
        )?;
        let mut mesh = mesh_cfg_t {
            mesh_id: mesh_addr_t { addr: cfg.id },
            crypto_funcs: &raw const g_wifi_default_mesh_crypto_funcs,
            channel: cfg.channel,
            ..Default::default()
        };
        mesh.router.ssid_len = cfg.ssid.len() as u8;
        mesh.router.ssid[..cfg.ssid.len()].copy_from_slice(&cfg.ssid);
        mesh.router.password[..cfg.router_pw.len()].copy_from_slice(&cfg.router_pw);
        mesh.mesh_ap.max_connection = 4;
        mesh.mesh_ap.password[..cfg.mesh_pw.len()].copy_from_slice(&cfg.mesh_pw);
        log.call(
            "esp_mesh_set_ap_authmode",
            esp_mesh_set_ap_authmode(wifi_auth_mode_t_WIFI_AUTH_WPA2_PSK),
        )?;
        log.call("esp_mesh_set_config", esp_mesh_set_config(&mesh))?;
        log.call(
            "esp_mesh_fix_root",
            esp_mesh_fix_root(profile.starts_with('C')),
        )?;
        if profile == "C root" {
            log.call(
                "esp_mesh_set_type",
                esp_mesh_set_type(mesh_type_t_MESH_ROOT),
            )?;
        }
        log.call("esp_mesh_send_block_time", esp_mesh_send_block_time(500))?;
        let code = esp_mesh_start();
        if code == 0 {
            log.fixed = if esp_mesh_is_root_fixed() { "1" } else { "0" };
        }
        log.call("esp_mesh_start", code)?;
    }
    let mut link = Link::default();
    let mut seq = 0u32;
    let mut next = now();
    loop {
        while let Some(notice) = pop() {
            if notice.name == "MESH_EVENT_ROOT_ADDRESS" {
                log.root = notice.peer;
            }
            log.refresh();
            if notice.name == "MESH_EVENT_PARENT_CONNECTED" {
                log.parent = notice.peer;
                link.connected = notice.peer.zip(notice.name_bytes);
            }
            if notice.name == "MESH_EVENT_PARENT_DISCONNECTED" {
                log.parent = None;
                link.connected = None;
            }
            if let Some(layer) = notice.layer {
                log.layer = layer;
            }
            log.record_at(notice.ms, notice.name, notice.code, None, notice.peer);
            link.observe(&log, &cfg);
        }
        if let Some(line) = lines.poll() {
            if let Some(n) = line.strip_prefix("PHASE ").and_then(|s| s.parse().ok()) {
                log.phase = n;
                log.record("PHASE", 0, None, None);
            } else {
                log.refresh();
                link.command(&line, &mut log, &cfg);
            }
        }
        if now() >= next {
            next += 1000;
            log.refresh();
            log.record("SAMPLE", 0, None, None);
            link.observe(&log, &cfg);
            if log.role == "node" {
                seq = seq.wrapping_add(1);
                log.send(Packet {
                    run: log.run,
                    phase: log.phase,
                    src: log.sta,
                    seq,
                    reply: false,
                });
            }
        }
        link.signal(Event::Tick, &log, &cfg);
        if log.layer > 0 {
            log.receive();
        }
        std::thread::sleep(std::time::Duration::from_millis(10));
    }
}

use std::{collections::VecDeque, sync::Mutex};
struct Notice {
    ms: u64,
    layer: Option<i32>,
    name_bytes: Option<[u8; 32]>,
    name: &'static str,
    peer: Option<Mac>,
    code: i32,
}
static EVENTS: Mutex<VecDeque<Notice>> = Mutex::new(VecDeque::new());
fn pop() -> Option<Notice> {
    EVENTS.lock().unwrap().pop_front()
}

// SDK veri işaretçisi yalnız callback boyunca geçerli. SDK çağrıları görevde kalır.
#[allow(non_upper_case_globals)]
unsafe extern "C" fn on_event(
    _: *mut core::ffi::c_void,
    _: esp_event_base_t,
    id: i32,
    data: *mut core::ffi::c_void,
) {
    let ms = now();
    let mut layer = None;
    let mut name_bytes = None;
    let mut peer = None;
    let mut code = 0;
    let name = match id as u32 {
        mesh_event_id_t_MESH_EVENT_STARTED => "MESH_EVENT_STARTED",
        mesh_event_id_t_MESH_EVENT_ROOT_ADDRESS => {
            peer = data
                .cast::<mesh_event_root_address_t>()
                .as_ref()
                .map(|v| v.addr);
            "MESH_EVENT_ROOT_ADDRESS"
        }
        mesh_event_id_t_MESH_EVENT_PARENT_CONNECTED => {
            if let Some(v) = data.cast::<mesh_event_connected_t>().as_ref() {
                peer = Some(v.connected.bssid);
                layer = Some(v.self_layer.into());
                let n = v.connected.ssid_len as usize;
                if (1..=32).contains(&n) {
                    let mut ssid = [0; 32];
                    ssid[..n].copy_from_slice(&v.connected.ssid[..n]);
                    name_bytes = Some(ssid);
                }
            }
            "MESH_EVENT_PARENT_CONNECTED"
        }
        mesh_event_id_t_MESH_EVENT_PARENT_DISCONNECTED => {
            if let Some(v) = data.cast::<mesh_event_disconnected_t>().as_ref() {
                peer = Some(v.bssid);
                code = v.reason.into();
            }
            "MESH_EVENT_PARENT_DISCONNECTED"
        }
        mesh_event_id_t_MESH_EVENT_LAYER_CHANGE => {
            layer = data
                .cast::<mesh_event_layer_change_t>()
                .as_ref()
                .map(|v| v.new_layer.into());
            "MESH_EVENT_LAYER_CHANGE"
        }
        mesh_event_id_t_MESH_EVENT_NO_PARENT_FOUND => "MESH_EVENT_NO_PARENT_FOUND",
        _ => return,
    };
    EVENTS.lock().unwrap().push_back(Notice {
        ms,
        layer,
        name_bytes,
        name,
        peer,
        code,
    });
}

fn data(buf: &mut [u8]) -> mesh_data_t {
    mesh_data_t {
        data: buf.as_mut_ptr(),
        size: buf.len() as u16,
        proto: mesh_proto_t_MESH_PROTO_BIN,
        tos: mesh_tos_t_MESH_TOS_P2P,
    }
}

impl Log {
    fn send(&self, p: Packet) {
        let mut buf = p.encode();
        let to = mesh_addr_t { addr: p.src };
        let peer = if p.reply { Some(p.src) } else { self.root };
        if !p.reply {
            self.record("REQUEST_BEGIN", 0, Some(p), peer);
        }
        let code = unsafe {
            esp_mesh_send(
                if p.reply { &to } else { null() },
                &data(&mut buf),
                MESH_DATA_P2P as _,
                null(),
                0,
            )
        };
        self.record(
            if p.reply { "REPLY_TX" } else { "REQUEST" },
            code,
            Some(p),
            peer,
        );
    }
    fn receive(&self) {
        let mut buf = [0; super::probe::SIZE + 1];
        let mut packet = data(&mut buf);
        let mut from = mesh_addr_t::default();
        let mut flags = 0;
        let code = unsafe { esp_mesh_recv(&mut from, &mut packet, 0, &mut flags, null_mut(), 0) };
        if code == ESP_ERR_MESH_TIMEOUT {
            return;
        }
        if code != 0 {
            self.record("esp_mesh_recv", code, None, None);
            return;
        }
        let peer = unsafe { from.addr };
        let Some(p) = buf.get(..packet.size as usize).and_then(Packet::decode) else {
            self.record("BAD_PACKET", ESP_ERR_INVALID_ARG, None, Some(peer));
            return;
        };
        if p.reply {
            let valid = p.run == self.run
                && p.src == self.sta
                && Some(peer) == self.root
                && self.role != "root";
            self.record(
                if valid { "REPLY" } else { "BAD_REPLY" },
                if valid { 0 } else { ESP_ERR_INVALID_ARG },
                Some(p),
                Some(peer),
            );
        } else if self.role == "root" {
            if let Some(response) = p.response(self.run, self.phase, peer) {
                self.record("REQUEST_RX", 0, Some(p), Some(peer));
                self.send(response);
            } else {
                self.record("BAD_REQUEST", ESP_ERR_INVALID_ARG, Some(p), Some(peer));
            }
        }
    }
}

use super::decision::{Action, Control, Event, Target};
#[derive(Default)]
struct Link {
    connected: Option<(Mac, [u8; 32])>,
    control: Control,
    old: Option<wifi_sta_config_t>,
    target: Target,
}

impl Link {
    fn observe(&mut self, log: &Log, cfg: &Config) {
        if let Some(root) = log.root {
            self.signal(Event::Root(root), log, cfg);
        }
        if self.target.update(log.parent) {
            self.signal(Event::Lost, log, cfg);
        }
    }
    fn signal(&mut self, event: Event, log: &Log, cfg: &Config) {
        match self.control.step(now(), event) {
            Action::Anchor => log.record("ANCHOR", 0, None, log.root),
            Action::Return => {
                if let Some(old) = self.old {
                    log.record("RETURN", 0, None, Some(old.bssid));
                    if log.role != "root" && log.mode == "manual" {
                        let _ = select(log, cfg, old, 2);
                    }
                }
            }
            Action::RootError => log.record("ROOT_ERROR", ESP_ERR_INVALID_STATE, None, None),
            Action::Timeout => log.record("RETURN_TIMEOUT", ESP_ERR_TIMEOUT, None, None),
            Action::Confirm => log.record("CONFIRM", 0, None, None),
            Action::Restored => {
                log.record("RESTORED", 0, None, None);
                self.target = Target::default();
                self.old = None;
            }
            _ => (),
        }
    }
    fn command(&mut self, line: &str, log: &mut Log, cfg: &Config) {
        let reject = |log: &Log| log.record("REJECT", ESP_ERR_INVALID_STATE, None, None);
        if let Some(mac) = super::uart::anchor(line) {
            if log.root != Some(mac) {
                return reject(log);
            }
            self.signal(Event::Anchor(mac), log, cfg);
            return;
        }
        let Some(parent) = log.parent else {
            return reject(log);
        };
        if log.role != "node" || log.root.is_none() {
            return reject(log);
        }
        if line == "CONFIRM" && log.layer == 3 && log.parent == self.target.ap {
            self.signal(Event::Confirm, log, cfg);
            return;
        }
        if line == "RESTORED" && log.layer == 2 && log.parent == self.old.map(|s| s.bssid) {
            self.signal(Event::Restored, log, cfg);
            return;
        }
        let Some((ap, ssid)) = super::uart::target(line) else {
            return reject(log);
        };
        if log.layer != 2 || ap == log.ap || ap == parent {
            return reject(log);
        }
        let Some((_, ssid_old)) = self.connected.filter(|(ap, _)| *ap == parent) else {
            return reject(log);
        };
        if self.control.step(now(), Event::Start) != Action::Move {
            return reject(log);
        }
        let mut old = wifi_sta_config_t {
            ssid: ssid_old,
            ..Default::default()
        };
        old.password[..cfg.mesh_pw.len()].copy_from_slice(&cfg.mesh_pw);
        old.channel = cfg.channel;
        old.bssid = parent;
        old.bssid_set = true;
        self.old = Some(old);
        self.target.ap = Some(ap);
        log.record("MOVE", 0, None, Some(ap));
        let code = unsafe { esp_mesh_set_self_organized(false, false) };
        log.refresh();
        if log.call("esp_mesh_set_self_organized", code).is_err() {
            self.signal(Event::Failure, log, cfg);
            return;
        }
        let mut dest = wifi_sta_config_t {
            channel: cfg.channel,
            bssid: ap,
            bssid_set: true,
            ..Default::default()
        };
        dest.ssid[..ssid.len()].copy_from_slice(&ssid);
        dest.password[..cfg.mesh_pw.len()].copy_from_slice(&cfg.mesh_pw);
        if select(log, cfg, dest, 3).is_err() {
            self.signal(Event::Failure, log, cfg);
        }
    }
}

fn select(log: &Log, cfg: &Config, sta: wifi_sta_config_t, layer: i32) -> Result<(), i32> {
    let code = unsafe {
        esp_mesh_set_parent(
            &wifi_config_t { sta },
            &mesh_addr_t { addr: cfg.id },
            mesh_type_t_MESH_NODE,
            layer,
        )
    };
    log.record("esp_mesh_set_parent", code, None, Some(sta.bssid));
    if code == 0 {
        Ok(())
    } else {
        Err(code)
    }
}
