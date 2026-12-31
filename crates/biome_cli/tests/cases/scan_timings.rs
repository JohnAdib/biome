use biome_fs::TemporaryFs;
use std::process::Command;

#[test]
fn logs_project_scan_timings_in_whole_milliseconds() {
    let mut fs = TemporaryFs::new("logs_project_scan_timings_in_whole_milliseconds");
    fs.create_file("biome.json", "{}");
    fs.create_file("index.ts", "export const value = 1;");
    let output = Command::new(env!("CARGO_BIN_EXE_biome"))
        .current_dir(&fs.working_directory)
        .args([
            "lint",
            "--only=suspicious/noImportCycles",
            "--log-level=info",
            "--log-kind=json",
            "--log-file=scan.log",
            "index.ts",
        ])
        .output()
        .unwrap();
    assert!(output.status.success(), "{output:?}");

    let log = std::fs::read_to_string(fs.working_directory.join("scan.log")).unwrap();
    std::fs::remove_dir_all(fs.working_directory).unwrap();
    let mut timings = log
        .lines()
        .map(|line| serde_json::from_str::<serde_json::Value>(line).unwrap())
        .filter(|event| event["message"] == "Project scan timings");
    let event = timings.next().unwrap();
    assert!(timings.next().is_none());
    assert!(event["setup_ms"].is_u64());
    assert!(event["files_ms"].is_u64());
    assert_eq!(event["dependencies_ms"].as_u64(), Some(0));
}
