# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

"""Adds this app's documents to the connections panel of upstream DocTypes."""


def student_dashboard(data):
	data["transactions"].extend(
		[
			{
				"label": "Admission",
				"items": ["Admission Application", "Admission Confirmation",
				          "Document Verification"],
			},
			{
				"label": "Fees",
				"items": ["Fee Assignment", "Concession Application", "Fee Refund Request",
				          "No Dues Certificate"],
			},
			{
				"label": "Examination",
				"items": ["Hall Ticket", "Student Result", "Revaluation Request",
				          "Malpractice Case"],
			},
			{
				"label": "Student Services",
				"items": ["Certificate Request", "Issued Certificate", "Elective Choice",
				          "Student Mentor Log"],
			},
		]
	)
	return data


def instructor_dashboard(data):
	data["transactions"].extend(
		[
			{
				"label": "Teaching",
				"items": ["Faculty Workload", "Substitution Request", "Marks Entry"],
			},
			{
				"label": "Examination Duty",
				"items": ["Invigilation Duty"],
			},
			{
				"label": "Appraisal",
				"items": ["Faculty Self Appraisal", "Faculty Development Record",
				          "Research Publication", "Student Feedback Score",
				          "CAS Promotion Application"],
			},
		]
	)
	return data


def course_dashboard(data):
	data["transactions"].extend(
		[
			{
				"label": "Outcomes",
				"items": ["Course Outcome", "CO PO Mapping", "CO Attainment",
				          "Course Exit Survey"],
			},
			{
				"label": "Assessment",
				"items": ["Marks Entry", "Examination Event"],
			},
			{
				"label": "Laboratory",
				"items": ["Lab Experiment", "Experiment Schedule"],
			},
		]
	)
	return data
