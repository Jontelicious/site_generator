# Firewall Rules Are Not Evidence

A firewall rule describes intended handling at one point in a network. An observation records what happened to a specific request, from a specific source, at a specific time. A rule review can explain the intent; it cannot substitute for that observation.

> A timeout is a symptom. It does not identify which device dropped traffic, or whether the service was available.

## Write the expectation first

In this synthetic lab, the service should answer HTTPS from the `desk` zone. The `guest` zone should not reach the same endpoint. Holding the destination and protocol fixed makes the results easier to compare. It does not isolate the effect of the source zone: the source hosts and routing paths may also differ.

1. Keep the destination address and port, protocol, IP family, request, and client timeout fixed. Test in the same time window without changing the service or firewall configuration.
2. Record the source host, source zone, routing path, expected result, and timestamp for each attempt. Note differences and mark any unknown parts of the path.
3. Confirm the test service is listening. Capture the client outcome and correlate it with firewall and service logs where available.
4. Compare expected and observed results. Keep missing observations separate from failures and record the evidence for each decision.

## Compare the records

This short Python example compares labels from a fictional run. It does not send traffic or infer why any request failed.

```
expected = {"desk": "response", "guest": "timeout"}
observed = {"desk": "timeout", "guest": "timeout"}
for zone, expected_result in expected.items():
    actual = observed.get(zone, "not measured")
    print(zone, expected_result, actual)
```

The `desk` timeout differs from the expectation. Check service health, routing, and the firewall record before assigning a cause. The `guest` result matches the expected client symptom; seek a correlated deny event before attributing it to the firewall.

## State the limits

A sample covers only the paths, protocols, address families, and time window tested. Retest after changes and record untested paths explicitly. Log gaps, asymmetric routing, and connection state can leave a test inconclusive.

Continue with [Designing Network Trust Boundaries](/blog/network-segmentation/) to turn these observations into a verification plan for distinct zones.
