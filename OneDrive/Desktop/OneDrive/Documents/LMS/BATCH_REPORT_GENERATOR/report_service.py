import os
import pandas as pd
import json


class ReportService:
    PASS_THRESHOLD = 40

    def __init__(self, input_path, output_path):
        self.input_path = input_path
        self.output_path = output_path

    def load_csv(self, filename):
        file_path = os.path.join(self.input_path, filename)
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"{filename} not found in {self.input_path}")
        return pd.read_csv(file_path)

    def clean_data(self, df):
        df = df.drop_duplicates()
        df = df.replace("", pd.NA)
        if "studentId" in df.columns:
            df = df.dropna(subset=["studentId"])
        return df

    def generate_report(self):
        students = self.clean_data(self.load_csv("students.csv"))
        attendance = self.clean_data(self.load_csv("attendance.csv"))
        marks = self.clean_data(self.load_csv("marks.csv"))

        attendance["totalClasses"] = pd.to_numeric(attendance["totalClasses"], errors="coerce")
        attendance["attendedClasses"] = pd.to_numeric(attendance["attendedClasses"], errors="coerce")
        marks["marks"] = pd.to_numeric(marks["marks"], errors="coerce")

        attendance["attendancePercent"] = (
            attendance["attendedClasses"] / attendance["totalClasses"] * 100
        )

        avg_marks = marks.groupby("studentId")["marks"].mean().reset_index()
        avg_marks.rename(columns={"marks": "avgMarks"}, inplace=True)

        report = students.merge(attendance[["studentId", "attendancePercent"]], on="studentId", how="left")
        report = report.merge(avg_marks, on="studentId", how="left")

        report["attendancePercent"] = report["attendancePercent"].fillna(0)
        report["avgMarks"] = report["avgMarks"].fillna(0)

        report["status"] = report["avgMarks"].apply(
            lambda x: "PASS" if x >= self.PASS_THRESHOLD else "FAIL"
        )

        return report

    def generate_summary(self, report):
        summary = {
            "totalStudents": int(len(report)),
            "avgAttendance": float(report["attendancePercent"].mean()),
            "avgMarks": float(report["avgMarks"].mean()),
            "passCount": int((report["status"] == "PASS").sum()),
            "failCount": int((report["status"] == "FAIL").sum()),
            "top3Students": report.sort_values(by="avgMarks", ascending=False)
                                .head(3)["name"].tolist()
        }
        return summary

    def save_outputs(self, report, summary):
        os.makedirs(self.output_path, exist_ok=True)

        report_path = os.path.join(self.output_path, "report.csv")
        summary_path = os.path.join(self.output_path, "summary.json")

        report.to_csv(report_path, index=False)

        with open(summary_path, "w") as f:
            json.dump(summary, f, indent=4)

    def run(self):
        report = self.generate_report()
        summary = self.generate_summary(report)
        self.save_outputs(report, summary)
