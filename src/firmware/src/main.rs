#[cfg(feature = "mesh002")]
mod mesh002;

fn main() {
    esp_idf_sys::link_patches();
    #[cfg(feature = "mesh002")]
    mesh002::run();
}
