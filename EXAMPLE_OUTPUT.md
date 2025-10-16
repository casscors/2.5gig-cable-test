# Example Output

This document shows what you can expect to see when running the Cable Test CLI.

## Console Output

```
$ ./cable_test -c 192.168.1.1

✓ Connected to iperf3 server at 192.168.1.1

Starting comprehensive cable test suite...
Results will be logged to: cable_test_20251016_143022.log

[2025-10-16 14:30:22] ================================================================================
[2025-10-16 14:30:22] Starting Test: Test 1: Sustained TCP Bandwidth
[2025-10-16 14:30:22] Command: iperf3 -c 192.168.1.1 -t 60 -J
[2025-10-16 14:30:22] ================================================================================

[2025-10-16 14:30:22] --- Raw Output ---
Connecting to host 192.168.1.1, port 5201
[  5] local 192.168.1.2 port 54321 connected to 192.168.1.1 port 5201
[ ID] Interval           Transfer     Bitrate         Retr  Cwnd
[  5]   0.00-1.00   sec   281 MBytes  2.36 Gbits/sec    0   3.00 MBytes
[  5]   1.00-2.00   sec   281 MBytes  2.36 Gbits/sec    0   3.00 MBytes
[  5]   2.00-3.00   sec   281 MBytes  2.36 Gbits/sec    0   3.00 MBytes
...
[  5]  59.00-60.00 sec   281 MBytes  2.36 Gbits/sec    0   3.00 MBytes
- - - - - - - - - - - - - - - - - - - - - - - - -
[ ID] Interval           Transfer     Bitrate         Retr
[  5]   0.00-60.00  sec  16.5 GBytes  2.36 Gbits/sec    0             sender
[  5]   0.00-60.04  sec  16.5 GBytes  2.36 Gbits/sec                  receiver

[2025-10-16 14:31:22] --- Key Metrics ---
[2025-10-16 14:31:22] Sent Bandwidth: 2.360 Gbits/sec
[2025-10-16 14:31:22] Received Bandwidth: 2.359 Gbits/sec
[2025-10-16 14:31:22] Retransmits: 0
[2025-10-16 14:31:22] 
✓ Test completed successfully in 60.12s

[2025-10-16 14:31:24] ================================================================================
[2025-10-16 14:31:24] Starting Test: Test 2: Reverse Mode TCP (Server to Client)
[2025-10-16 14:31:24] Command: iperf3 -c 192.168.1.1 -t 60 -R -J
[2025-10-16 14:31:24] ================================================================================

[Test output continues...]

[2025-10-16 14:35:30] ================================================================================
[2025-10-16 14:35:30] FINAL TEST SUMMARY
[2025-10-16 14:35:30] ================================================================================

[2025-10-16 14:35:30] Total Tests Run: 4
[2025-10-16 14:35:30] Passed: 4
[2025-10-16 14:35:30] Failed: 0

[2025-10-16 14:35:30] --- Individual Test Results ---
[2025-10-16 14:35:30] 1. Test 1: Sustained TCP Bandwidth: ✓ PASS
[2025-10-16 14:35:30] 2. Test 2: Reverse Mode TCP (Server to Client): ✓ PASS
[2025-10-16 14:35:30] 3. Test 3: Parallel Streams (High Throughput): ✓ PASS
[2025-10-16 14:35:30] 4. Test 4: UDP Test (Packet Loss & Jitter): ✓ PASS

[2025-10-16 14:35:30] --- Cable Assessment ---
[2025-10-16 14:35:30] ✓ EXCELLENT: Your cable passed all tests!
[2025-10-16 14:35:30]   - No significant packet loss detected
[2025-10-16 14:35:30]   - Bandwidth utilization is optimal
[2025-10-16 14:35:30]   - Cable is performing as expected
[2025-10-16 14:35:30] ================================================================================

All tests complete!
Full results saved to: cable_test_20251016_143022.log
```

## Example of Good Cable Results

### Test 1: TCP Forward
- **Bandwidth**: 2.36 Gbits/sec
- **Retransmits**: 0
- **Status**: ✓ PASS

### Test 2: TCP Reverse
- **Bandwidth**: 2.35 Gbits/sec
- **Retransmits**: 0
- **Status**: ✓ PASS

### Test 3: Parallel Streams
- **Total (SUM) Bandwidth**: 2.38 Gbits/sec
- **Retransmits**: 2
- **Status**: ✓ PASS

### Test 4: UDP
- **Bandwidth**: 2.40 Gbits/sec
- **Jitter**: 0.023 ms
- **Packet Loss**: 0.0000%
- **Total Packets**: 19,532,846
- **Status**: ✓ PASS

**Final Assessment**: ✓ EXCELLENT

---

## Example of Bad Cable Results

### Test 1: TCP Forward
- **Bandwidth**: 1.82 Gbits/sec ⚠️
- **Retransmits**: 156 ⚠️
- **Status**: ⚠ PASS (with warnings)

### Test 2: TCP Reverse
- **Bandwidth**: 1.45 Gbits/sec ⚠️
- **Retransmits**: 234 ⚠️
- **Status**: ⚠ PASS (with warnings)

### Test 3: Parallel Streams
- **Total (SUM) Bandwidth**: 1.67 Gbits/sec ⚠️
- **Retransmits**: 412 ⚠️
- **Status**: ⚠ PASS (with warnings)

### Test 4: UDP
- **Bandwidth**: 1.89 Gbits/sec
- **Jitter**: 2.341 ms ⚠️
- **Packet Loss**: 0.1234% ⚠️
- **Lost Packets**: 2,412 / 1,954,123
- **Status**: ✗ FAIL

**Final Assessment**: ✗ CRITICAL: Multiple test failures detected

**Recommendations**:
- Check crimps and re-terminate if necessary
- Look for cable damage, kinks, or sharp bends
- Consider replacing the cable
- Test with a known-good cable to isolate the issue

---

## Log File Contents

The log file (`cable_test_20251016_143022.log`) contains:

1. **Test Configuration**
   - Server IP
   - Test duration
   - Bandwidth targets
   - Timestamp

2. **Full Test Output**
   - Raw iperf3 output for each test
   - JSON data (when available)
   - Parsed metrics

3. **Detailed Metrics**
   - Bandwidth (sent/received)
   - Retransmit counts
   - Packet loss percentages
   - Jitter measurements
   - CPU utilization

4. **Final Summary**
   - Pass/fail status for each test
   - Overall cable assessment
   - Recommendations

---

## Server Mode Output

When running in server mode:

```
$ ./cable_test -s

Starting iperf3 server...
Server will listen on port 5201
Press Ctrl+C to stop

-----------------------------------------------------------
Server listening on 5201 (test #1)
-----------------------------------------------------------
Accepted connection from 192.168.1.2, port 54321
[  5] local 192.168.1.1 port 5201 connected to 192.168.1.2 port 54322
[ ID] Interval           Transfer     Bitrate
[  5]   0.00-1.00   sec   281 MBytes  2.36 Gbits/sec
[  5]   1.00-2.00   sec   281 MBytes  2.36 Gbits/sec
...
```

The server will continue running and accept connections from clients until you press Ctrl+C.

---

## Tips for Interpreting Results

### Bandwidth
- **2.5Gbps connection**: Expect 2.3-2.5 Gbits/sec
- **1Gbps connection**: Expect 940-980 Mbits/sec
- **10Gbps connection**: Expect 9.2-9.8 Gbits/sec

Anything significantly lower suggests cable issues or adapter limitations.

### Retransmits
- **0-10**: Excellent
- **10-50**: Good (minor issues)
- **50-100**: Concerning (check cable)
- **100+**: Bad (likely cable problem)

### Packet Loss (UDP Test)
- **0.0000%**: Perfect
- **< 0.01%**: Excellent
- **0.01-0.1%**: Good
- **> 0.1%**: Poor (cable issue likely)
- **> 1.0%**: Critical (definitely a problem)

### Jitter (UDP Test)
- **< 0.5ms**: Excellent
- **0.5-1.0ms**: Very Good
- **1.0-5.0ms**: Acceptable
- **> 5.0ms**: Poor (check cable and network)

