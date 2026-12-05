#!/usr/bin/env python3
"""Build organization.json from the department, employee, and project CSV files."""

import csv
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


HERE = Path(__file__).resolve().parent
DATA = HERE / "data"


def read_csv(filename):
    with (DATA / filename).open(newline="", encoding="utf-8") as source:
        return list(csv.DictReader(source))


def generate():
    departments = read_csv("departments.csv")
    employees = read_csv("employees.csv")
    projects = read_csv("projects.csv")

    employees_by_id = {}
    employee_departments = {}
    for row in employees:
        employee = {
            "id": row["id"],
            "name": row["name"],
            "position": row["position"],
            "skills": [skill.strip() for skill in row["skills"].split(";") if skill.strip()],
            "years_of_service": int(row["years_of_service"]),
        }
        employees_by_id[row["id"]] = employee
        employee_departments[row["id"]] = row["department_id"]

    projects_by_department = {}
    for row in projects:
        projects_by_department.setdefault(row["department_id"], []).append(
            {
                "name": row["name"],
                "status": row["status"],
                "members": [
                    employees_by_id[member_id]["name"]
                    for member_id in row["member_ids"].split(";")
                    if member_id in employees_by_id
                ],
                "deadline": row["deadline"],
            }
        )

    result_departments = []
    for row in departments:
        department_employees = [
            employee
            for employee in employees_by_id.values()
            if employee_departments[employee["id"]] == row["id"]
        ]
        result_departments.append(
            {
                "id": row["id"],
                "name": row["name"],
                "budget": float(row["budget"]),
                "employees": department_employees,
                "projects": projects_by_department.get(row["id"], []),
            }
        )

    skill_counts = Counter(
        skill for employee in employees_by_id.values() for skill in employee["skills"]
    )
    status_counts = Counter(project["status"] for project in projects)
    budgets = [float(department["budget"]) for department in departments]
    years = [int(employee["years_of_service"]) for employee in employees]

    return {
        "metadata": {
            "version": "1.0",
            "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
            "generator": "orgjson/generate.py",
        },
        "organization": {
            "name": "Example Organization",
            "founded": "2000-01-01",
            "departments": result_departments,
        },
        "statistics": {
            "averageDepartmentBudget": sum(budgets) / len(budgets) if budgets else 0,
            "totalEmployees": len(employees),
            "skillDistribution": dict(sorted(skill_counts.items())),
            "departmentSizes": {
                department["name"]: len(department["employees"])
                for department in result_departments
            },
            "projectStatusDistribution": dict(sorted(status_counts.items())),
            "averageYearsOfService": sum(years) / len(years) if years else 0,
        },
    }


if __name__ == "__main__":
    output = HERE / "organization.json"
    output.write_text(json.dumps(generate(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {output}")
