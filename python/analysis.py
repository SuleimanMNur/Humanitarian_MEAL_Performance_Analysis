import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

data = pd.read_excel("../excel/Humanitarian_MEAL_Cleaned_Dataset.xlsx", sheet_name=None)
# Beneficiaries and Feedback_Complaints have empty extra columns ("Unnamed...") from Excel - remove them now
for name in data:
    data[name] = data[name].loc[:, ~data[name].columns.astype(str).str.startswith("Unnamed")]

names = ["Beneficiaries", "Cash_Distribution", "Attendance_Sheet", "Awareness_Activities",
         "Feedback_Complaints", "Meal_Indicators", "PDM_Survey", "Pre_Pos_Ass",
         "Training_Session", "Project_Budget"]
ben, cash, att, aw, fb, ind, pdm, prepost, train, budget = [data[n] for n in names]

# # Inspect the data: head(), info(), describe()
print("\nINSPECT Data Using")
print(ben.head())
print(prepost.info())
print(prepost[["pre_test_score", "post_test_score", "improvement_score"]].describe())

print("\n DUPLICATES AND MISSING VALUES ")
for name in names:
    d = data[name]
    print(name, "| rows:", len(d), "| duplicates:", d.duplicated().sum(), "| missing cells:", d.isna().sum().sum())

budget["expenditure_percentage"] = pd.to_numeric(budget["expenditure_percentage"])
fb["feedback_date"] = pd.to_datetime(fb["feedback_date"])
fb["resolution_date"] = pd.to_datetime(fb["resolution_date"])
fb["date_problem"] = fb["resolution_date"] < fb["feedback_date"]
print("\nCLEANING ")
print("Feedback rows with resolution date before feedback date:", fb["date_problem"].sum())

# Meal Indicators
print("\n MEAL INDICATORS")
registered = len(ben)
received = (ben["cash_assistance_status"] == "Received").sum()
cash_coverage = received / registered * 100

training_achievement = train["actual_participants"].sum() / train["planned_participants"].sum() * 100
participants = len(att)
full_attendance = (att["attendance_status"] == "Present").mean() * 100
avg_improvement = prepost["improvement_score"].mean()
pct_improved = (prepost["improvement_score"] > 0).mean() * 100

sessions_target = ind.loc[ind["indicator_id"] == "IND-06", "target"].iloc[0]
awareness_completion = (aw["activity_status"] == "Completed").sum() / sessions_target * 100

recipients = pdm[pdm["received_assistance"] == "Yes"]
pdm_satisfaction = (recipients["satisfaction_score"] >= 4).mean() * 100

complaints = fb[fb["feedback_category"] != "Positive feedback"]
resolution_rate = (complaints["resolution_status"] == "Resolved").mean() * 100

budget_spent = budget["actual_expenditure_usd"].sum() / budget["planned_budget_usd"].sum() * 100

indicators = pd.DataFrame({
    "indicator": ["Cash assistance coverage %", "Training achievement %", "Full attendance %",
                  "Average score improvement (points)", "Participants who improved %",
                  "Awareness session completion %", "PDM satisfaction % (recipients)",
                  "Complaint resolution rate %", "Budget spent %"],
    "result": [cash_coverage, training_achievement, full_attendance, avg_improvement,
               pct_improved, awareness_completion, pdm_satisfaction, resolution_rate, budget_spent]})
indicators["result"] = indicators["result"].round(1)
print(indicators.to_string(index=False))

 # Group and compare performance by site
print("\n SITE COMPARISON")
by_site = pd.DataFrame({
    "households": ben.groupby("site").size(),
    "cash_coverage_%": ben.groupby("site")["cash_assistance_status"].apply(lambda s: (s == "Received").mean() * 100),
    "avg_payment_delay_days": cash.groupby("site")["delay_days"].mean(),
    "training_achievement_%": train.groupby("site")["actual_participants"].sum() / train.groupby("site")["planned_participants"].sum() * 100,
    "awareness_participation_%": aw.groupby("site")["actual_participants"].sum() / aw.groupby("site")["planned_participants"].sum() * 100,
    "pdm_satisfaction_%": pdm.groupby("site")["satisfaction_score"].apply(lambda s: (s >= 4).mean() * 100),
})
fb_site = fb.merge(ben[["household_id", "site"]], on="household_id")     # feedback has no site, so join
by_site["complaint_resolution_%"] = fb_site.groupby("site")["resolution_status"].apply(lambda s: (s == "Resolved").mean() * 100)
by_site = by_site.round(1)
print(by_site)

# Analyze pre- and post-assessment results ---------
print("\n PRE and POST ASSESSMENT ---")
pp = prepost.merge(train[["session_id", "site", "training_topic"]], on="session_id")
print("Average pre-test :", round(pp["pre_test_score"].mean(), 1))
print("Average post-test:", round(pp["post_test_score"].mean(), 1))
print("Improved:", (pp["improvement_score"] > 0).sum(), "| No change:", (pp["improvement_score"] == 0).sum(),
      "| Declined:", (pp["improvement_score"] < 0).sum())
by_topic = pp.groupby("training_topic")[["pre_test_score", "post_test_score", "improvement_score"]].mean().round(1)
print(by_topic)
by_site_pp = pp.groupby("site")[["pre_test_score", "post_test_score", "improvement_score"]].mean().round(1)
print(by_site_pp)

# 95. Create charts
print("\n CHARTS ")
Path("pycharts").mkdir(parents=True, exist_ok=True)
colors = ["#1F3864", "#ED7D31", "#2E9A8F"]

by_site["cash_coverage_%"].plot(kind="bar", color=colors)
plt.title("Cash coverage by site (%)  - fictional data"); plt.ylabel("%"); plt.xticks(rotation=0)
plt.tight_layout(); plt.savefig("pycharts/py_cash_coverage_by_site.png", dpi=150); plt.close()

train.groupby("site")[["planned_participants", "actual_participants"]].sum().plot(kind="bar", color=colors[:2])
plt.title("Training: planned vs actual participants - fictional data"); plt.xticks(rotation=0)
plt.ylim(0, plt.ylim()[1] * 1.2)
plt.tight_layout(); plt.savefig("pycharts/py_training_by_site.png", dpi=150); plt.close()

by_site_pp[["pre_test_score", "post_test_score"]].plot(kind="bar", color=colors[:2])
plt.title("Average pre vs post test score by site - fictional data"); plt.xticks(rotation=0)
plt.ylim(0, plt.ylim()[1] * 1.2)
plt.tight_layout(); plt.savefig("pycharts/py_prepost_by_site.png", dpi=150); plt.close()

budget.set_index("budget_line")[["planned_budget_usd", "actual_expenditure_usd"]].plot(kind="barh", color=colors[:2])
plt.title("Budget: planned vs actual (USD) - fictional data")
plt.xlim(0, plt.xlim()[1] * 1.25)
plt.tight_layout(); plt.savefig("pycharts/py_budget.png", dpi=150); plt.close()

fb["feedback_category"].value_counts().plot(kind="barh", color=colors[0])
plt.title("Feedback entries by category - fictional data"); plt.gca().invert_yaxis()
plt.tight_layout(); plt.savefig("pycharts/py_feedback_categories.png", dpi=150); plt.close()
print("5 charts saved in the charts folder")

