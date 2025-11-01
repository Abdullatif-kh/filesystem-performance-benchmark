"""
Filesystem Performance Tester

A tool to benchmark filesystem read and write performance.
"""

import os
import time
import platform
import argparse
from datetime import datetime


class FileSystemTester:
    def __init__(self, fs_path, output_dir, fs_type):
        """Initialize the tester with filesystem path."""
        self.fs_path = fs_path
        self.output_dir = output_dir
        self.fs_type = fs_type
        self.results = {"write": [], "read": []}
        
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
    
    def test_write_performance(self, file_size_gb=1, chunk_size_mb=10, trials=1):
        """Test write performance by writing a large file."""
        print(f"Testing {self.fs_type} write performance ({file_size_gb}GB file)...")
        
        # Convert sizes to bytes - make sure to convert to integers
        file_size = int(file_size_gb * 1024 * 1024 * 1024)  # GB to bytes
        chunk_size = int(chunk_size_mb * 1024 * 1024)       # MB to bytes
        
        # Create a chunk of random data
        print("Creating test data chunk...")
        data_chunk = os.urandom(min(chunk_size, 10 * 1024 * 1024))  # 10MB max
        
        for trial in range(trials):
            print(f"  Trial {trial+1}/{trials}:")
            
            filename = os.path.join(self.fs_path, f"write_test_{trial}.dat")
            
            # Measure write time
            start_time = time.time()
            
            with open(filename, 'wb') as f:
                remaining_size = file_size
                chunks_written = 0
                
                while remaining_size > 0:
                    # Make sure write_size is an integer
                    write_size = int(min(remaining_size, len(data_chunk)))
                    f.write(data_chunk[:write_size])
                    
                    remaining_size -= write_size
                    chunks_written += 1
                    
                    # Progress update every 10 chunks
                    if chunks_written % 10 == 0:
                        progress = 100 * (file_size - remaining_size) / file_size
                        print(f"    Progress: {progress:.1f}%", end='\r')
                
                # Ensure data is written to disk
                f.flush()
                os.fsync(f.fileno())
            
            end_time = time.time()
            elapsed = end_time - start_time
            speed_mbs = (file_size / (1024 * 1024)) / elapsed
            
            print(f"\n    Completed in {elapsed:.2f} seconds")
            print(f"    Write speed: {speed_mbs:.2f} MB/s")
            
            # Store results
            self.results["write"].append(speed_mbs)
            
            # Clean up
            os.remove(filename)
        
        # Calculate and print average results
        avg_speed = sum(self.results["write"]) / len(self.results["write"])
        print(f"\n  Average {self.fs_type} Write Speed: {avg_speed:.2f} MB/s")
        
        return avg_speed
    
    def test_read_performance(self, file_size_gb=1, chunk_size_mb=10, trials=1):
        """Test read performance by reading a large file."""
        print(f"\nTesting {self.fs_type} read performance ({file_size_gb}GB file)...")
        
        # Convert sizes to bytes - make sure to convert to integers
        file_size = int(file_size_gb * 1024 * 1024 * 1024)  # GB to bytes
        chunk_size = int(chunk_size_mb * 1024 * 1024)       # MB to bytes
        
        # Create a chunk of random data
        print("Creating test data chunk...")
        data_chunk = os.urandom(min(chunk_size, 10 * 1024 * 1024))  # 10MB max
        
        # Create test file first
        filename = os.path.join(self.fs_path, "read_test.dat")
        print(f"  Creating test file ({file_size_gb}GB)...")
        
        with open(filename, 'wb') as f:
            remaining_size = file_size
            while remaining_size > 0:
                # Make sure write_size is an integer
                write_size = int(min(remaining_size, len(data_chunk)))
                f.write(data_chunk[:write_size])
                remaining_size -= write_size
                
                # Progress update
                if remaining_size % (1024*1024*100) == 0:  # Every 100MB
                    progress = 100 * (file_size - remaining_size) / file_size
                    print(f"    Progress: {progress:.1f}%", end='\r')
            
            f.flush()
            os.fsync(f.fileno())
        
        print("\n  File created. Starting read tests...")
        
        # Run read trials
        for trial in range(trials):
            print(f"  Trial {trial+1}/{trials}:")
            
            # Clear cache to ensure fair test (Linux only)
            if platform.system() == "Linux":
                os.system("sudo sync")
                try:
                    os.system("echo 3 | sudo tee /proc/sys/vm/drop_caches > /dev/null")
                except:
                    print("  Warning: Could not clear cache. Read results might be affected.")
            
            # Measure read time
            start_time = time.time()
            
            with open(filename, 'rb') as f:
                bytes_read = 0
                read_chunk_size = 1024 * 1024  # 1MB chunks
                
                while True:
                    data = f.read(read_chunk_size)
                    if not data:
                        break
                    
                    bytes_read += len(data)
                    
                    # Progress update
                    if bytes_read % (1024*1024*100) == 0:  # Every 100MB
                        progress = 100 * bytes_read / file_size
                        print(f"    Progress: {progress:.1f}%", end='\r')
            
            end_time = time.time()
            elapsed = end_time - start_time
            speed_mbs = (bytes_read / (1024 * 1024)) / elapsed
            
            print(f"\n    Completed in {elapsed:.2f} seconds")
            print(f"    Read speed: {speed_mbs:.2f} MB/s")
            
            # Store results
            self.results["read"].append(speed_mbs)
        
        # Clean up
        os.remove(filename)
        
        # Calculate and print average results
        avg_speed = sum(self.results["read"]) / len(self.results["read"])
        print(f"\n  Average {self.fs_type} Read Speed: {avg_speed:.2f} MB/s")
        
        return avg_speed
    
    def save_results(self):
        """Save the results to a text file."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        result_file = os.path.join(self.output_dir, f"{self.fs_type}_{timestamp}.txt")
        
        with open(result_file, 'w') as f:
            f.write(f"File System Performance Test: {self.fs_type}\n")
            f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"System: {platform.system()} {platform.release()}\n")
            f.write(f"Path: {self.fs_path}\n\n")
            
            # Write performance
            f.write("WRITE PERFORMANCE\n")
            f.write("----------------\n")
            for i, speed in enumerate(self.results["write"]):
                f.write(f"Trial {i+1}: {speed:.2f} MB/s\n")
            
            avg_write = sum(self.results["write"]) / len(self.results["write"]) if self.results["write"] else 0
            f.write(f"Average: {avg_write:.2f} MB/s\n\n")
            
            # Read performance
            f.write("READ PERFORMANCE\n")
            f.write("---------------\n")
            for i, speed in enumerate(self.results["read"]):
                f.write(f"Trial {i+1}: {speed:.2f} MB/s\n")
            
            avg_read = sum(self.results["read"]) / len(self.results["read"]) if self.results["read"] else 0
            f.write(f"Average: {avg_read:.2f} MB/s\n\n")
            
            # Summary for easy comparison
            f.write("SUMMARY FOR COMPARISON\n")
            f.write("---------------------\n")
            f.write(f"Filesystem: {self.fs_type}\n")
            f.write(f"Write: {avg_write:.2f} MB/s\n")
            f.write(f"Read: {avg_read:.2f} MB/s\n")
        
        print(f"\nResults saved to: {result_file}")
        return result_file


def main():
    """Main function to parse arguments and run tests."""
    parser = argparse.ArgumentParser(description='Test filesystem performance')
    parser.add_argument('--path', required=True, help='Path to test filesystem')
    parser.add_argument('--output', default=os.path.join(os.path.expanduser('~'), 'fs_test_results'),
                        help='Output directory')
    parser.add_argument('--type', required=True, help='Filesystem type name for reporting')
    parser.add_argument('--size', type=float, default=1, help='File size in GB for tests')
    parser.add_argument('--trials', type=int, default=1, help='Number of trials for each test')
    parser.add_argument('--skip-write', action='store_true', help='Skip write tests')
    parser.add_argument('--skip-read', action='store_true', help='Skip read tests')
    
    args = parser.parse_args()
    
    # Create tester instance
    tester = FileSystemTester(args.path, args.output, args.type)
    
    # Run tests
    if not args.skip_write:
        tester.test_write_performance(file_size_gb=args.size, trials=args.trials)
    
    if not args.skip_read:
        tester.test_read_performance(file_size_gb=args.size, trials=args.trials)
    
    # Save results
    tester.save_results()


if __name__ == "__main__":
    main()
