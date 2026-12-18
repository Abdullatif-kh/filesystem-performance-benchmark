<div align="center">

# Filesystem Performance Benchmark

**A Python tool that measures and compares read and write speed across different filesystems.**

Point it at a drive, name the filesystem, and get average speeds in MB/s.

</div>

## What it does

- **Write test.** Writes a file of the size you choose and reports the speed of each trial.
- **Read test.** Creates a test file, reads it back and reports the speed of each trial.
- **Several trials.** Run each test more than once and get the average.
- **Saved reports.** Each run writes a timestamped text report, so you can compare filesystems side by side.
- **Progress display** while a test runs.

## Usage

```
usage: fs_performance_test.py [-h] --path PATH [--output OUTPUT] --type TYPE
                              [--size SIZE] [--trials TRIALS] [--skip-write]
                              [--skip-read]

options:
  --path PATH      Path to test filesystem
  --output OUTPUT  Output directory
  --type TYPE      Filesystem type name for reporting
  --size SIZE      File size in GB for tests
  --trials TRIALS  Number of trials for each test
  --skip-write     Skip write tests
  --skip-read      Skip read tests
```

Example: benchmark an NTFS drive with a 1 GB file and 3 trials.

```bash
python fs_performance_test.py --path D:\ --type NTFS --size 1 --trials 3 --output results
```

Repeat the run on a drive formatted with another filesystem (for example ext4 or exFAT) and compare the reports in the output folder.

## Tips

- Make sure the drive has enough free space for the test file.
- Close other programs that use the disk, since they affect the numbers.
- Use the same file size and number of trials on every filesystem you compare.

## Requirements

Python 3. The tool uses only the standard library, so there is nothing to install.

## Project layout

```
├── fs_performance_test.py   The benchmark tool
└── README.md
```

## Related project

[filesystem-journaling-crash-test](https://github.com/Abdullatif-kh/filesystem-journaling-crash-test) checks how filesystems recover from a crash.

## Author

Built by [Abdullatif Alkhanbashi](https://github.com/Abdullatif-kh).
