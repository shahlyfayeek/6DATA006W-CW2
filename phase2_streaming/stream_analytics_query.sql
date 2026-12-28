-- Task 2.2: summarise the live events for each warehouse, every 10 seconds.
-- This runs in Azure Stream Analytics. Paste it into the job's Query page.
--
-- [warehouse-events] is the name of the job's input  (Event Hubs, JSON, UTF-8)
-- [streaming-sink]   is the name of the job's output (ADLS Gen2, line-separated JSON,
--                    saved in folders by date and hour)

SELECT
    -- The warehouse: W1, W2 or W3
    category,

    -- The 10 seconds that this row covers.
    -- System.Timestamp() is the end of the window, so the start is 10 seconds earlier.
    DATEADD(second, -10, System.Timestamp()) AS WindowStart,
    System.Timestamp() AS WindowEnd,

    -- How many events arrived
    COUNT(*) AS EventVolume,

    -- Average stock risk: 0 is a full shelf, 1 is an empty shelf
    AVG(metric_value) AS AvgMetricValue,

    -- Longest transport delay, in milliseconds
    MAX(latency_ms) AS MaxLatencyMs

INTO [streaming-sink]

-- Use the time inside each event, not the time it reached Azure
FROM [warehouse-events] TIMESTAMP BY event_timestamp

-- One result per warehouse for each 10-second window. Windows never overlap.
GROUP BY category, TUMBLINGWINDOW(second, 10)
