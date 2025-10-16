# Quick Start Guide

## Installation (One-Time Setup on Both Macs)

```bash
./install.sh
```

Or manually:
```bash
brew install iperf3
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
chmod +x cable_test.py
```

## Basic Usage

### On Server Mac (Mac A):
```bash
./cable_test -s
```

Leave this running. You'll see "Server listening on 5201".

### On Client Mac (Mac B):
```bash
./cable_test
```

That's it! The client will automatically find the server and run all 4 tests.

> **Note:** Use `./cable_test` (wrapper script) or activate venv first with `source venv/bin/activate` then use `./cable_test.py`

## Common Scenarios

### Specify server IP manually:
```bash
./cable_test -c 192.168.1.1
```

### Run longer tests (120 seconds each):
```bash
./cable_test -t 120
```

### Test a 10Gbps connection:
```bash
./cable_test -b 10g -t 120
```

### Quick 30-second test:
```bash
./cable_test -t 30
```

## What to Expect

The tool will run 4 tests:

1. **TCP Forward** (~60 seconds)
2. **TCP Reverse** (~60 seconds)  
3. **Parallel Streams** (~60 seconds)
4. **UDP Packet Loss** (~60 seconds)

**Total time: ~4-5 minutes** (for default 60-second tests)

## Reading Results

Look for these key indicators in the output:

✅ **Good Cable:**
- Bandwidth: 2.3-2.5 Gbits/sec (for 2.5Gbps)
- Retransmits: 0 or very low
- Packet Loss: 0.0000%
- Jitter: < 1ms

❌ **Bad Cable:**
- Low bandwidth (< 2.0 Gbits/sec)
- High retransmits (> 10)
- Any packet loss (> 0.01%)
- High jitter (> 5ms)

## Log Files

Results are saved to timestamped log files:
```
cable_test_20251016_143022.log
```

These contain full details of every test run.

## Network Setup

### Option 1: Direct Cable (Simplest)
Just plug the cable directly between the two Macs. They'll auto-configure link-local addresses, and the tool will find them.

### Option 2: Static IPs (Most Reliable)

**Mac A:**
- System Settings → Network → Ethernet → Details → TCP/IP
- Configure IPv4: Manually
- IP Address: 192.168.1.1
- Subnet Mask: 255.255.255.0

**Mac B:**
- Same steps, but use IP: 192.168.1.2

Then run:
```bash
# Mac A
./cable_test -s

# Mac B  
./cable_test -c 192.168.1.1
```

## Troubleshooting

**"iperf3 is not installed"**
```bash
brew install iperf3
```

**"Cannot connect to server"**
- Check that server Mac is running: `./cable_test -s`
- Try specifying IP: `./cable_test -c 192.168.1.1`
- Check firewall (allow port 5201)

**Server not found automatically**
- Use static IPs (see above)
- Or specify IP manually: `./cable_test -c <server-ip>`

## Tips

- Run tests when network is idle (no downloads/uploads)
- For best results, use Thunderbolt/USB-C to Ethernet adapters that support 2.5Gbps
- Close other network-intensive applications
- Run multiple test passes to verify consistency
- Compare with a known-good cable as a baseline

## Questions?

Check the full README.md for detailed documentation and advanced usage.

