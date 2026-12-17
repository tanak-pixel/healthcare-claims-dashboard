SELECT YEAR(claim_end_date) AS claim_year,
       MONTH(claim_end_date) AS claim_month,
       COUNT(*) AS claims,
       COUNT(DISTINCT member_id) AS members_with_claims,
       SUM(paid_amount) AS total_paid,
       CAST(AVG(paid_amount) AS decimal(18,2)) AS average_paid_per_claim
FROM dbo.inpatient_claims
GROUP BY YEAR(claim_end_date), MONTH(claim_end_date)
ORDER BY claim_year, claim_month;
