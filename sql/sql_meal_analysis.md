# Humanitarian MEAL Performance Analysis: SQL Practice

> **Note: fictional data for learning purposes.**
> All data in this project are **synthetic (fictional)**. They were created for educational and portfolio practice only to demonstrate SQL analysis skills. The programme, households, sites and results do not represent real people, organisations or operations, and the findings must not be used for real decision-making.

---

## SELECT, WHERE AND ORDER BY
### Q1: Count the rows in every sheet
```sql
SELECT 'beneficiaries' as sheet_name, COUNT(*) AS row_count FROM beneficiaries
UNION ALL
SELECT 'cash_distributions', COUNT(*) FROM cash_distributions
UNION ALL
SELECT 'attendance', COUNT(*) FROM attendance
UNION ALL
SELECT 'awareness_activities', COUNT(*) FROM awareness_activities
UNION ALL
SELECT 'feedback_complaints', COUNT(*) FROM feedback_complaints
UNION ALL
SELECT 'meal_indicators', COUNT(*) FROM meal_indicators
UNION ALL
SELECT 'pdm_survey', COUNT(*) FROM pdm_survey
UNION ALL
SELECT 'pre_post_assessment', COUNT(*) FROM pre_post_assessment
UNION ALL
SELECT 'training_sessions', COUNT(*) FROM training_sessions
UNION ALL
SELECT 'project_budget', COUNT(*) FROM project_budget;
```

![Q1sqloutput.png](../charts/Q1sqloutput.png)

### Q2: Households whose registration is still pending
```sql
SELECT household_id, site, household_size, registration_status, phone_number_verified, cash_assistance_status
FROM beneficiaries
WHERE registration_status = 'Pending'
ORDER BY site, household_id;
```

![Q2sqlouput.png](../charts/Q2sqlouput.png)

### Q3: Verified households that have not received cash
```sql
SELECT household_id, site, household_size, vulnerability_category, phone_number_verified
FROM beneficiaries
WHERE registration_status = 'Verified'
  AND cash_assistance_status = 'Not Received'
ORDER BY site, household_id;
```
![Q3sqlouput.png](../charts/Q3sqlouput.png)

### Q4:Cash payments delayed by more than 5 days
```sql
SELECT distribution_id, household_id, site, delay_days, payment_provider, payment_note
FROM cash_distributions
WHERE delay_days > 5
ORDER BY delay_days DESC, distribution_id;
```

![Q4sqlouput.png](../charts/Q4sqlouput.png)

### Q5:Participants whose test score went down
```sql
SELECT assessment_id, household_id, session_id, pre_test_score, post_test_score, improvement_score
FROM pre_post_assessment
WHERE improvement_score < 0
ORDER BY improvement_score, assessment_id
LIMIT 10;
```

![Q5sqlouput.png](../charts/Q5sqlouput.png)

### Q6:PDM respondents who gave a low satisfaction score (1 or 2)
```sql
SELECT pdm_id, household_id, site, received_assistance, satisfaction_score, assistance_accessibility
FROM pdm_survey
WHERE satisfaction_score <= 2
ORDER BY satisfaction_score, site, pdm_id
LIMIT 10;
```
![Q6sqlouput.png](../charts/Q6sqlouput.png)

## GROUP BY AND AGGREGATE FUNCTIONS
### Q7:Households, people and average household size by site
```sql
SELECT site,
       COUNT(*) AS households,
       SUM(household_size) AS total_people,
       ROUND(AVG(household_size), 1) AS avg_household_size
FROM beneficiaries
GROUP BY site
ORDER BY households DESC;
```
![Q7sqlouput.png](../charts/Q7sqlouput.png)

### Q8:Feedback categories with more than 20 entries (HAVING)
```sql
SELECT feedback_category,
       COUNT(*) AS entries
FROM feedback_complaints
GROUP BY feedback_category
HAVING COUNT(*) > 20
ORDER BY entries DESC;
```
![Q8sqlouput.png](../charts/Q8sqlouput.png)

### Q9:Attendance status by site
```sql
SELECT site,
       attendance_status,
       COUNT(*) AS participants
FROM attendance
GROUP BY site, attendance_status
ORDER BY site, attendance_status;
```
![Q9sqlouput.png](../charts/Q9sqlouput.png)

### Q10:Satisfaction scores by site
```sql
SELECT site,
       COUNT(*) AS respondents,
       ROUND(AVG(satisfaction_score), 2) AS avg_score,
       MIN(satisfaction_score) AS lowest_score,
       MAX(satisfaction_score) AS highest_score
FROM pdm_survey
GROUP BY site
ORDER BY avg_score DESC;
```

![Q10sqlouput.png](../charts/Q10sqlouput.png)

## JOINS (household_id AND session_id)
### Q11: Connect each household to its cash payment
```sql
SELECT b.household_id, b.site, b.vulnerability_category, c.distribution_id, c.amount_usd, c.delay_days
FROM beneficiaries b
JOIN cash_distributions c
  ON b.household_id = c.household_id
ORDER BY c.distribution_id
LIMIT 5;
```

![Q11sqlouput.png](../charts/Q11sqlouput.png)

### Q12:Training attendance by topic (join on session_id)
```sql
SELECT t.training_topic,
       COUNT(*) AS attendance_records,
       SUM(CASE WHEN a.attendance_status = 'Partial attendance' THEN 1 ELSE 0 END) AS partial_attendance
FROM attendance a
JOIN training_sessions t
  ON a.session_id = t.session_id
GROUP BY t.training_topic
ORDER BY attendance_records DESC, t.training_topic;
```

![Q12sqlouput.png](../charts/Q12sqlouput.png)

### Q13:Average test scores by training topic
```sql
SELECT t.training_topic,
       COUNT(*) AS participants,
       ROUND(AVG(p.pre_test_score), 1) AS avg_pre,
       ROUND(AVG(p.post_test_score), 1) AS avg_post,
       ROUND(AVG(p.improvement_score), 1) AS avg_improvement
FROM pre_post_assessment p
JOIN training_sessions t
  ON p.session_id = t.session_id
GROUP BY t.training_topic
ORDER BY avg_improvement DESC;
```

![Q13sqlouput.png](../charts/Q13sqlouput.png)