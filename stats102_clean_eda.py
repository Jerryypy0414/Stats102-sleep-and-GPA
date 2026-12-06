from pathlib import Path

import pandas as pd


# 第 1 步：读取桌面上的 Qualtrics 问卷 CSV。
# Step 1: Read the Qualtrics survey CSV from the Desktop.
desktop = Path.home() / "Desktop"
csv_files = list(desktop.glob("Sleep, Grades*.csv"))
if len(csv_files) != 1:
    raise SystemExit(
        "请在桌面保留一份以 Sleep, Grades 开头的问卷 CSV。\n"
        "Keep one survey CSV starting with 'Sleep, Grades' on the Desktop."
    )

# 跳过列名下方的两行（问卷题目和导入信息）。
# Skip the two rows below the header (question text and import metadata).
data = pd.read_csv(csv_files[0], skiprows=[1, 2], dtype="string")
print(f"答卷总数 / Total responses: {len(data)}")

# 第 2 步：选出 GPA、工作日每晚睡眠时长和周末每晚睡眠时长。
# Step 2: Select GPA, weekday sleep hours per night, and weekend sleep hours per night.
questions = {
    "Q5": "GPA",
    "Q6": "工作日睡眠（小时） / Weekday sleep (hours)",
    "Q7": "周末睡眠（小时） / Weekend sleep (hours)",
}

for question, name in questions.items():
    # 第 3 步：去掉多余空格，把空白和“不愿透露”视为缺失，再按列删除。
    # Step 3: Trim spaces, treat blanks and "Prefer not to say" as missing, and drop them for this question.
    answers = data[question].str.strip().replace({"": pd.NA, "Prefer not to say": pd.NA})
    valid_answers = answers.dropna()

    # 第 4 步：提取区间的下限和上限，再取中点。例如 6–7 小时用 6.5 表示。
    # Step 4: Extract the lower and upper bounds, then take their midpoint. For example, 6–7 hours becomes 6.5.
    bounds = valid_answers.str.extract(r"^(\d+(?:\.\d+)?)\s*[-–—]\s*(\d+(?:\.\d+)?)(?:\s+hours?)?$")
    lower = bounds[0].astype(float)
    upper = bounds[1].astype(float)

    # “超过 9 小时”等开放区间没有明确中点，计算时跳过。
    # Skip open-ended ranges such as "More than 9 hours", which have no defined midpoint.
    midpoints = ((lower + upper) / 2).dropna()

    # 第 5 步：用区间中点估算均值和样本标准差，并显示纳入的答卷数。
    # Step 5: Estimate the mean and sample standard deviation from the midpoints and report how many were used.
    print(f"\n{name}")
    print(f"  缺失数 / Missing: {answers.isna().sum()}")
    print(f"  无中点的答卷数 / No midpoint: {len(valid_answers) - len(midpoints)}")
    print(f"  纳入计算 / Used: {len(midpoints)}")
    print(f"  估算均值 / Estimated mean: {midpoints.mean():.3f}")
    print(f"  估算样本标准差 / Estimated sample SD: {midpoints.std(ddof=1):.3f}")
