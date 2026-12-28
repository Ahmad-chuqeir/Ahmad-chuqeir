-- One decision per invoice. A missing input blocks the price comparison.
WITH joined AS (
    SELECT i.*, c.tariff, c.base_ct, c.rate_ct, r.kwh,
           count(*) OVER (PARTITION BY i.contract, i.month) AS copies,
           c.base_ct + c.rate_ct * r.kwh AS expected
    FROM invoices i
    LEFT JOIN contracts c USING (contract)
    LEFT JOIN readings r USING (contract, month)
), classified AS (
    SELECT *,
        CASE WHEN tariff IS NULL THEN 'Vertrag fehlt'
             WHEN copies > 1 THEN 'Doppelbeleg'
             WHEN kwh IS NULL THEN 'Messwert fehlt'
             WHEN kwh < 0 THEN 'Messwert negativ'
             WHEN billed > expected THEN 'Zu hoch'
             WHEN billed < expected THEN 'Zu niedrig'
             ELSE 'OK' END AS reason
    FROM joined
)
SELECT id, contract, month, tariff, kwh, base_ct, rate_ct, billed, reason,
       CASE WHEN reason IN ('OK', 'Zu hoch', 'Zu niedrig')
            THEN billed - expected END AS delta
FROM classified
ORDER BY abs(delta) DESC, id;
