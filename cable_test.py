#!/usr/bin/env python3
"""
Cable Test CLI - A comprehensive network cable testing tool using iperf3
"""

import subprocess
import sys
import json
import socket
import time
from datetime import datetime
from pathlib import Path
import click
import re


class Colors:
    """ANSI color codes for terminal output"""
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    END = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


class CableTester:
    def __init__(self, log_file: Path, verbose: bool = True):
        self.log_file = log_file
        self.verbose = verbose
        self.results = []
        
    def log(self, message: str, color: str = ""):
        """Log message to both console and file"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_message = f"[{timestamp}] {message}"
        
        # Console output with color
        if self.verbose:
            if color:
                print(f"{color}{log_message}{Colors.END}")
            else:
                print(log_message)
        
        # File output without color codes
        with open(self.log_file, 'a') as f:
            f.write(log_message + "\n")
    
    def log_separator(self, char: str = "=", length: int = 80):
        """Log a separator line"""
        separator = char * length
        self.log(separator)
    
    def run_iperf_test(self, test_name: str, command: list) -> dict:
        """Run an iperf3 test and capture results"""
        self.log_separator()
        self.log(f"Starting Test: {test_name}", Colors.BOLD + Colors.CYAN)
        self.log(f"Command: {' '.join(command)}", Colors.BLUE)
        self.log_separator()
        
        start_time = time.time()
        
        try:
            # Run iperf3 with JSON output
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )
            
            duration = time.time() - start_time
            
            # Log raw output
            self.log("\n--- Raw Output ---")
            self.log(result.stdout)
            if result.stderr:
                self.log("--- Errors ---", Colors.YELLOW)
                self.log(result.stderr, Colors.YELLOW)
            
            # Parse JSON output if available
            test_result = {
                'name': test_name,
                'command': ' '.join(command),
                'duration': duration,
                'timestamp': datetime.now().isoformat(),
                'success': result.returncode == 0,
                'raw_output': result.stdout,
                'errors': result.stderr
            }
            
            # Try to parse JSON output
            try:
                json_output = json.loads(result.stdout)
                test_result['json_data'] = json_output
                self.parse_and_log_results(json_output, test_name)
            except json.JSONDecodeError:
                self.log("Could not parse JSON output, using raw output only", Colors.YELLOW)
            
            self.results.append(test_result)
            
            if result.returncode == 0:
                self.log(f"\n✓ Test completed successfully in {duration:.2f}s", Colors.GREEN + Colors.BOLD)
            else:
                self.log(f"\n✗ Test failed with return code {result.returncode}", Colors.RED + Colors.BOLD)
            
            return test_result
            
        except subprocess.TimeoutExpired:
            self.log("✗ Test timed out after 5 minutes", Colors.RED + Colors.BOLD)
            return {
                'name': test_name,
                'success': False,
                'error': 'Timeout'
            }
        except Exception as e:
            self.log(f"✗ Test failed with error: {str(e)}", Colors.RED + Colors.BOLD)
            return {
                'name': test_name,
                'success': False,
                'error': str(e)
            }
    
    def parse_and_log_results(self, json_data: dict, test_name: str):
        """Parse and log key metrics from iperf3 JSON output"""
        self.log("\n--- Key Metrics ---", Colors.BOLD + Colors.GREEN)
        
        try:
            # Get the end results summary
            if 'end' in json_data:
                end_data = json_data['end']
                
                # TCP tests
                if 'sum_sent' in end_data and 'sum_received' in end_data:
                    sent = end_data['sum_sent']
                    received = end_data['sum_received']
                    
                    self.log(f"Sent Bandwidth: {sent.get('bits_per_second', 0) / 1e9:.3f} Gbits/sec")
                    self.log(f"Received Bandwidth: {received.get('bits_per_second', 0) / 1e9:.3f} Gbits/sec")
                    self.log(f"Retransmits: {sent.get('retransmits', 'N/A')}")
                    
                    if sent.get('retransmits', 0) > 0:
                        self.log(f"⚠ WARNING: Retransmits detected! Possible cable issue.", Colors.YELLOW + Colors.BOLD)
                
                # UDP tests
                elif 'sum' in end_data:
                    sum_data = end_data['sum']
                    self.log(f"Bandwidth: {sum_data.get('bits_per_second', 0) / 1e9:.3f} Gbits/sec")
                    self.log(f"Jitter: {sum_data.get('jitter_ms', 'N/A')} ms")
                    self.log(f"Lost Packets: {sum_data.get('lost_packets', 'N/A')}")
                    self.log(f"Total Packets: {sum_data.get('packets', 'N/A')}")
                    
                    lost_percent = sum_data.get('lost_percent', 0)
                    self.log(f"Packet Loss: {lost_percent:.4f}%")
                    
                    if lost_percent > 0.01:
                        self.log(f"⚠ WARNING: Packet loss detected! Possible cable issue.", Colors.YELLOW + Colors.BOLD)
                    else:
                        self.log(f"✓ Excellent: No significant packet loss!", Colors.GREEN + Colors.BOLD)
                
                # CPU utilization
                if 'cpu_utilization_percent' in end_data:
                    cpu = end_data['cpu_utilization_percent']
                    self.log(f"CPU Usage - Host: {cpu.get('host_total', 'N/A')}%, Remote: {cpu.get('remote_total', 'N/A')}%")
        
        except Exception as e:
            self.log(f"Error parsing results: {str(e)}", Colors.YELLOW)
    
    def generate_summary(self):
        """Generate a final summary of all tests"""
        self.log_separator("=")
        self.log("FINAL TEST SUMMARY", Colors.BOLD + Colors.HEADER)
        self.log_separator("=")
        
        total_tests = len(self.results)
        passed_tests = sum(1 for r in self.results if r.get('success', False))
        
        self.log(f"\nTotal Tests Run: {total_tests}")
        self.log(f"Passed: {passed_tests}", Colors.GREEN)
        self.log(f"Failed: {total_tests - passed_tests}", Colors.RED if total_tests != passed_tests else Colors.GREEN)
        
        self.log("\n--- Individual Test Results ---")
        for i, result in enumerate(self.results, 1):
            status = "✓ PASS" if result.get('success', False) else "✗ FAIL"
            color = Colors.GREEN if result.get('success', False) else Colors.RED
            self.log(f"{i}. {result['name']}: {status}", color)
        
        # Overall assessment
        self.log("\n--- Cable Assessment ---", Colors.BOLD)
        if passed_tests == total_tests:
            self.log("✓ EXCELLENT: Your cable passed all tests!", Colors.GREEN + Colors.BOLD)
            self.log("  - No significant packet loss detected")
            self.log("  - Bandwidth utilization is optimal")
            self.log("  - Cable is performing as expected")
        elif passed_tests >= total_tests * 0.75:
            self.log("⚠ WARNING: Some tests failed", Colors.YELLOW + Colors.BOLD)
            self.log("  - Check for cable damage or bad crimps")
            self.log("  - Review individual test results above")
        else:
            self.log("✗ CRITICAL: Multiple test failures detected", Colors.RED + Colors.BOLD)
            self.log("  - Cable is likely faulty")
            self.log("  - Check crimps and re-terminate if necessary")
            self.log("  - Consider replacing the cable")
        
        self.log_separator("=")


def discover_iperf_server(timeout: int = 5) -> str:
    """Attempt to discover iperf3 server on local network"""
    click.echo(f"{Colors.CYAN}Searching for iperf3 server on local network...{Colors.END}")
    
    # Get local IP and subnet
    try:
        # Create a socket to determine local IP
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        
        # Extract subnet (assuming /24)
        ip_parts = local_ip.split('.')
        subnet = f"{ip_parts[0]}.{ip_parts[1]}.{ip_parts[2]}"
        
        click.echo(f"Local IP: {local_ip}")
        click.echo(f"Scanning subnet: {subnet}.0/24 on port 5201...")
        
        # Scan common IPs first (1, 2, 10, 100, etc.)
        priority_ips = [1, 2, 10, 100, 254]
        
        for host_num in priority_ips:
            if host_num == int(ip_parts[3]):  # Skip our own IP
                continue
            
            ip = f"{subnet}.{host_num}"
            if test_iperf_server(ip):
                click.echo(f"{Colors.GREEN}✓ Found iperf3 server at {ip}{Colors.END}")
                return ip
        
        click.echo(f"{Colors.YELLOW}Server not found at common IPs, trying full subnet scan...{Colors.END}")
        click.echo(f"{Colors.YELLOW}This may take a minute...{Colors.END}")
        
        # Full subnet scan (but skip priority IPs we already checked)
        for i in range(1, 255):
            if i in priority_ips or i == int(ip_parts[3]):
                continue
            
            ip = f"{subnet}.{i}"
            if test_iperf_server(ip):
                click.echo(f"{Colors.GREEN}✓ Found iperf3 server at {ip}{Colors.END}")
                return ip
        
        click.echo(f"{Colors.RED}✗ No iperf3 server found on subnet{Colors.END}")
        return None
        
    except Exception as e:
        click.echo(f"{Colors.RED}Error during discovery: {str(e)}{Colors.END}")
        return None


def test_iperf_server(ip: str, timeout: float = 0.5) -> bool:
    """Test if an iperf3 server is listening at the given IP"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((ip, 5201))
        sock.close()
        return result == 0
    except:
        return False


def check_iperf3_installed() -> bool:
    """Check if iperf3 is installed"""
    try:
        result = subprocess.run(['iperf3', '--version'], capture_output=True, text=True)
        return result.returncode == 0
    except FileNotFoundError:
        return False


@click.command()
@click.option('-s', '--server', is_flag=True, help='Run in server mode')
@click.option('-c', '--client', 'server_ip', help='Connect to server at specified IP')
@click.option('-t', '--duration', default=60, help='Duration of each test in seconds (default: 60)')
@click.option('-b', '--bandwidth', default='2.5g', help='Target bandwidth for UDP test (default: 2.5g)')
@click.option('-p', '--parallel', default=8, help='Number of parallel streams for multi-stream test (default: 8)')
@click.option('-o', '--output', 'output_dir', default='.', help='Output directory for log files (default: current directory)')
@click.option('-q', '--quiet', is_flag=True, help='Suppress console output (only log to file)')
def main(server: bool, server_ip: str, duration: int, bandwidth: str, parallel: int, output_dir: str, quiet: bool):
    """
    Cable Test CLI - Comprehensive network cable testing tool
    
    Examples:
    
        Start as server:
            cable_test.py -s
        
        Run tests (auto-discover server):
            cable_test.py
        
        Run tests (specific server IP):
            cable_test.py -c 192.168.1.1
        
        Run longer tests with custom bandwidth:
            cable_test.py -c 192.168.1.1 -t 120 -b 2.5g
    """
    
    # Check if iperf3 is installed
    if not check_iperf3_installed():
        click.echo(f"{Colors.RED}✗ iperf3 is not installed!{Colors.END}")
        click.echo(f"\nPlease install iperf3 using Homebrew:")
        click.echo(f"  {Colors.CYAN}brew install iperf3{Colors.END}")
        sys.exit(1)
    
    # Server mode
    if server:
        click.echo(f"{Colors.GREEN}{Colors.BOLD}Starting iperf3 server...{Colors.END}")
        click.echo(f"{Colors.CYAN}Server will listen on port 5201{Colors.END}")
        click.echo(f"{Colors.YELLOW}Press Ctrl+C to stop{Colors.END}\n")
        
        try:
            subprocess.run(['iperf3', '-s'])
        except KeyboardInterrupt:
            click.echo(f"\n{Colors.YELLOW}Server stopped{Colors.END}")
        
        sys.exit(0)
    
    # Client mode
    verbose = not quiet
    
    # Determine server IP
    if not server_ip:
        server_ip = discover_iperf_server()
        if not server_ip:
            click.echo(f"{Colors.RED}Could not find server. Please specify IP with -c option.{Colors.END}")
            sys.exit(1)
    else:
        # Verify server is reachable
        if not test_iperf_server(server_ip, timeout=2):
            click.echo(f"{Colors.RED}✗ Cannot connect to iperf3 server at {server_ip}:5201{Colors.END}")
            click.echo(f"Make sure the server is running with: cable_test.py -s")
            sys.exit(1)
        click.echo(f"{Colors.GREEN}✓ Connected to iperf3 server at {server_ip}{Colors.END}")
    
    # Create log file
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = output_path / f"cable_test_{timestamp}.log"
    
    # Initialize tester
    tester = CableTester(log_file, verbose=verbose)
    
    # Log test configuration
    tester.log_separator("=")
    tester.log("CABLE TEST SUITE", Colors.BOLD + Colors.HEADER)
    tester.log_separator("=")
    tester.log(f"Server IP: {server_ip}")
    tester.log(f"Test Duration: {duration} seconds per test")
    tester.log(f"UDP Bandwidth Target: {bandwidth}")
    tester.log(f"Parallel Streams: {parallel}")
    tester.log(f"Log File: {log_file}")
    tester.log(f"Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    tester.log_separator("=")
    
    click.echo(f"\n{Colors.BOLD}{Colors.GREEN}Starting comprehensive cable test suite...{Colors.END}")
    click.echo(f"Results will be logged to: {Colors.CYAN}{log_file}{Colors.END}\n")
    
    # Test 1: Sustained TCP Bandwidth
    tester.run_iperf_test(
        "Test 1: Sustained TCP Bandwidth",
        ['iperf3', '-c', server_ip, '-t', str(duration), '-J']
    )
    
    time.sleep(2)  # Brief pause between tests
    
    # Test 2: Reverse Mode TCP Test
    tester.run_iperf_test(
        "Test 2: Reverse Mode TCP (Server to Client)",
        ['iperf3', '-c', server_ip, '-t', str(duration), '-R', '-J']
    )
    
    time.sleep(2)
    
    # Test 3: Parallel Streams Test
    tester.run_iperf_test(
        "Test 3: Parallel Streams (High Throughput)",
        ['iperf3', '-c', server_ip, '-t', str(duration), '-P', str(parallel), '-J']
    )
    
    time.sleep(2)
    
    # Test 4: UDP Test (Packet Loss & Jitter)
    tester.run_iperf_test(
        "Test 4: UDP Test (Packet Loss & Jitter)",
        ['iperf3', '-c', server_ip, '-t', str(duration), '-u', '-b', bandwidth, '-J']
    )
    
    # Generate summary
    tester.generate_summary()
    
    click.echo(f"\n{Colors.BOLD}{Colors.GREEN}All tests complete!{Colors.END}")
    click.echo(f"Full results saved to: {Colors.CYAN}{log_file}{Colors.END}\n")


if __name__ == '__main__':
    main()

