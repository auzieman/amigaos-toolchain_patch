use std::sync::{Arc, atomic::{AtomicU32, Ordering}};
#[link(name="m")]
extern "C" { fn hypot(a:f64,b:f64)->f64; }
fn main() {
    let a=std::hint::black_box(1.25f64);
    let b=std::hint::black_box(2.5f64);
    assert_eq!(a+b,3.75);
    assert_eq!(a*b,3.125);
    assert_eq!(b/a,2.0);
    assert_eq!(std::hint::black_box(1.5f32)*2.0,3.0);
    assert_eq!(unsafe {hypot(3.0,4.0)},5.0);
    assert_eq!(format!("{:.2}",a+b),"3.75");
    let v:Vec<u32>=(0..1024).collect();
    assert_eq!(v.iter().sum::<u32>(),523776);
    let count=Arc::new(AtomicU32::new(0));
    let other=Arc::clone(&count);
    std::thread::spawn(move || {for _ in 0..1000 {other.fetch_add(1,Ordering::SeqCst);}}).join().unwrap();
    assert_eq!(count.load(Ordering::SeqCst),1000);
    std::panic::set_hook(Box::new(|_|{}));
    assert!(std::panic::catch_unwind(|| panic!("qualification")).is_err());
    println!("PASS: SPE float/double, C libm ABI, formatting, allocation, threads, atomics, unwind");
}
