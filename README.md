# Cable Test CLI

A comprehensive network cable testing tool using iperf3 to validate Ethernet cable quality with thorough bandwidth, packet loss, and jitter testing.

## Features

- 🔍 **Auto-discovery**: Automatically finds iperf3 servers on your local network
- 📊 **4 Comprehensive Tests**: 
  - Sustained TCP Bandwidth
  - Reverse Mode TCP (bidirectional check)
  - Parallel Streams (stress test)
  - UDP Packet Loss & Jitter
- 📝 **Detailed Logging**: Timestamped logs with full metrics
- 🎨 **Beautiful CLI**: Color-coded output with progress indicators
- ⚡ **2.5Gbps Optimized**: Default settings for 2.5Gbps connections
- 🔧 **Configurable**: Adjust duration, bandwidth, and parallel streams

## Installation

### Prerequisites

Install iperf3 on both Macs:

```bash
brew install iperf3
```

### Install Cable Test CLI

Run the installation script (recommended):
```bash
./install.sh
```

This will create a virtual environment and install all dependencies.

Or manually:
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Make executable
chmod +x cable_test.py
```

## Usage

### Quick Start

After running `./install.sh`, you can use the `cable_test` wrapper script:

**On Mac A (Server):**
```bash
./cable_test -s
```

**On Mac B (Client):**
```bash
./cable_test
```

The client will automatically discover the server on your network!

Or activate the virtual environment first:
```bash
source venv/bin/activate
./cable_test.py -s  # or ./cable_test.py for client
```

### Specify Server IP

If auto-discovery doesn't work or you prefer to specify the IP:

```bash
./cable_test -c 192.168.1.1
```

### Custom Test Configuration

Run longer, more thorough tests:

```bash
./cable_test -c 192.168.1.1 -t 120 -b 2.5g
```

**Options:**
- `-t, --duration`: Duration of each test in seconds (default: 60)
- `-b, --bandwidth`: Target bandwidth for UDP test (default: 2.5g)
- `-p, --parallel`: Number of parallel streams (default: 8)
- `-o, --output`: Output directory for log files (default: current directory)
- `-q, --quiet`: Suppress console output (only log to file)

### Examples

**Ultra-thorough test (5 minutes per test, millions of packets):**
```bash
./cable_test -t 300 -b 2.5g
```

**Quick validation (30 second tests):**
```bash
./cable_test -t 30
```

**Save logs to specific directory:**
```bash
./cable_test -o ~/cable-test-logs
```

## What the Tests Check

### Test 1: Sustained TCP Bandwidth
Measures consistent throughput over time. For 2.5Gbps you should see ~2.3-2.5 Gbits/sec.

### Test 2: Reverse Mode TCP
Flips the direction to check for asymmetrical issues. Results should match Test 1.

### Test 3: Parallel Streams
Uses 8 simultaneous streams to stress-test the cable. The SUM should still reach full bandwidth.

### Test 4: UDP Packet Loss & Jitter
The most critical test for detecting cable flaws:
- **Jitter**: Should be < 1ms
- **Packet Loss**: Should be 0% or near-0%
- Any significant packet loss indicates a physical problem

## Interpreting Results

The tool will automatically assess your cable:

- **✓ EXCELLENT**: All tests passed, no packet loss, optimal bandwidth
- **⚠ WARNING**: Some tests failed, check for cable damage
- **✗ CRITICAL**: Multiple failures, cable is likely faulty

## Network Setup

### Option 1: Static IPs (Recommended)

**Mac A:**
- IP: 192.168.1.1
- Subnet: 255.255.255.0

**Mac B:**
- IP: 192.168.1.2
- Subnet: 255.255.255.0

### Option 2: Link-Local (Auto-discovery)

Just connect the cable directly and let the Macs auto-assign link-local addresses. The CLI will discover the server automatically.

## Log Files

Each test run creates a timestamped log file with:
- Full test configuration
- Raw iperf3 output
- Parsed metrics (bandwidth, retransmits, packet loss, jitter)
- Final assessment and recommendations

Example: `cable_test_20251016_143022.log`

## Troubleshooting

**"iperf3 is not installed"**
```bash
brew install iperf3
```

**"Cannot connect to iperf3 server"**
- Make sure server is running with `-s` flag
- Check firewall settings (allow port 5201)
- Verify network connectivity with `ping`

**"No iperf3 server found on subnet"**
- Specify IP manually with `-c` flag
- Check that both Macs are on same subnet
- Verify server is running

**High packet loss or retransmits**
- Check cable crimps (T568B standard)
- Look for cable damage or kinks
- Test with a known-good cable
- Try different network adapters

## Advanced Usage

### Run tests in background, log only
```bash
./cable_test -c 192.168.1.1 -q > /dev/null 2>&1 &
```

### Test a 10Gbps connection
```bash
./cable_test -b 10g -t 120
```

### Multiple test runs with different parameters
```bash
for duration in 30 60 120; do
  ./cable_test -t $duration -o results/
  sleep 5
done
```

## Technical Details

- Uses iperf3 JSON output for precise parsing
- Default 60 second tests provide millions of packets at 2.5Gbps
- Automatic retransmit and packet loss detection
- Network scanner checks port 5201 (iperf3 default)
- Tests run sequentially with 2-second pauses

## License

Free to use and modify. Have fun testing those cables! 🔌⚡

