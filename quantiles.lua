done = function(summary, latency, requests)
 print(string.format("tails %d %d",latency:percentile(95),latency:percentile(99)))
end
