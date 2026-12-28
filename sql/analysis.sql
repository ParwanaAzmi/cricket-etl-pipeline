-- Highest innings totals in each format
SELECT * FROM (
    SELECT m.match_type, m.name, i.inning, i.runs,
           RANK() OVER (PARTITION BY m.match_type ORDER BY i.runs DESC NULLS LAST) AS position
    FROM innings i JOIN matches m USING (match_id)
) ranked
WHERE position <= 5;

-- Average run rate by venue (overs.balls converted to true overs)
SELECT m.venue,
       ROUND(SUM(i.runs) / NULLIF(SUM(FLOOR(i.overs) + (i.overs % 1) * 10 / 6), 0), 2) AS run_rate
FROM innings i JOIN matches m USING (match_id)
GROUP BY m.venue
ORDER BY run_rate DESC NULLS LAST;
