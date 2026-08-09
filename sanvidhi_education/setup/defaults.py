# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

"""Seed data written once at install time. Everything here is editable
afterwards — these are starting points, not hard-coded rules."""

ROLES = [
	("Sanvidhi Education Manager", 1),
	("Admission Officer", 1),
	("Timetable Coordinator", 1),
	("Examination Officer", 1),
	("IQAC Coordinator", 1),
	("Fee Officer", 1),
	("Lab Incharge", 1),
	("Certificate Officer", 1),
	("HOD", 1),
	("Principal", 1),
	("Academics User", 1),
]

RESERVATION_CATEGORIES = [
	{"category_code": "OPEN", "category_name": "Open / General",
	 "category_type": "Social Reservation", "reservation_percentage": 0, "is_active": 1},
	{"category_code": "SC", "category_name": "Scheduled Caste",
	 "category_type": "Social Reservation", "reservation_percentage": 13,
	 "relaxation_percentage": 5, "fee_concession_applicable": 1, "is_active": 1},
	{"category_code": "ST", "category_name": "Scheduled Tribe",
	 "category_type": "Social Reservation", "reservation_percentage": 7,
	 "relaxation_percentage": 5, "fee_concession_applicable": 1, "is_active": 1},
	{"category_code": "OBC", "category_name": "Other Backward Class",
	 "category_type": "Social Reservation", "reservation_percentage": 19,
	 "relaxation_percentage": 5, "fee_concession_applicable": 1, "is_active": 1},
	{"category_code": "VJNT", "category_name": "VJ / NT",
	 "category_type": "Social Reservation", "reservation_percentage": 11,
	 "relaxation_percentage": 5, "fee_concession_applicable": 1, "is_active": 1},
	{"category_code": "SBC", "category_name": "Special Backward Class",
	 "category_type": "Social Reservation", "reservation_percentage": 2,
	 "relaxation_percentage": 5, "fee_concession_applicable": 1, "is_active": 1},
	{"category_code": "EWS", "category_name": "Economically Weaker Section",
	 "category_type": "Economic Reservation", "reservation_percentage": 10,
	 "fee_concession_applicable": 1, "is_active": 1},
	{"category_code": "TFW", "category_name": "Tuition Fee Waiver",
	 "category_type": "Economic Reservation", "reservation_percentage": 5,
	 "fee_concession_applicable": 1, "is_active": 1},
	{"category_code": "PWD", "category_name": "Person with Disability",
	 "category_type": "Other", "reservation_percentage": 5,
	 "relaxation_percentage": 5, "fee_concession_applicable": 1, "is_active": 1},
	{"category_code": "DEF", "category_name": "Defence Personnel Ward",
	 "category_type": "Other", "reservation_percentage": 5, "is_active": 1},
	{"category_code": "MGMT", "category_name": "Management Quota",
	 "category_type": "Institutional Quota", "reservation_percentage": 20, "is_active": 1},
	{"category_code": "NRI", "category_name": "NRI / Foreign National",
	 "category_type": "Institutional Quota", "reservation_percentage": 15, "is_active": 1},
]

ACADEMIC_TIME_SLOTS = [
	{"slot_name": "P1", "slot_order": 1, "slot_type": "Lecture",
	 "from_time": "09:00:00", "to_time": "09:55:00", "duration_minutes": 55, "is_active": 1},
	{"slot_name": "P2", "slot_order": 2, "slot_type": "Lecture",
	 "from_time": "09:55:00", "to_time": "10:50:00", "duration_minutes": 55, "is_active": 1},
	{"slot_name": "Short Break", "slot_order": 3, "slot_type": "Break",
	 "from_time": "10:50:00", "to_time": "11:05:00", "duration_minutes": 15, "is_active": 1},
	{"slot_name": "P3", "slot_order": 4, "slot_type": "Lecture",
	 "from_time": "11:05:00", "to_time": "12:00:00", "duration_minutes": 55, "is_active": 1},
	{"slot_name": "P4", "slot_order": 5, "slot_type": "Lecture",
	 "from_time": "12:00:00", "to_time": "12:55:00", "duration_minutes": 55, "is_active": 1},
	{"slot_name": "Lunch", "slot_order": 6, "slot_type": "Break",
	 "from_time": "12:55:00", "to_time": "13:40:00", "duration_minutes": 45, "is_active": 1},
	{"slot_name": "P5", "slot_order": 7, "slot_type": "Practical",
	 "from_time": "13:40:00", "to_time": "14:35:00", "duration_minutes": 55, "is_active": 1},
	{"slot_name": "P6", "slot_order": 8, "slot_type": "Practical",
	 "from_time": "14:35:00", "to_time": "15:30:00", "duration_minutes": 55, "is_active": 1},
	{"slot_name": "P7", "slot_order": 9, "slot_type": "Tutorial",
	 "from_time": "15:30:00", "to_time": "16:25:00", "duration_minutes": 55, "is_active": 1},
	{"slot_name": "Mentoring", "slot_order": 10, "slot_type": "Mentoring",
	 "from_time": "16:25:00", "to_time": "17:00:00", "duration_minutes": 35, "is_active": 1},
]

# A 10-point absolute scale of the kind most affiliating technical universities use.
GRADE_SCHEME = {
	"scheme_name": "Default 10-Point Scheme",
	"max_grade_point": 10,
	"passing_grade_point": 4,
	"is_default": 1,
	"first_class_distinction_cgpa": 7.75,
	"first_class_cgpa": 6.75,
	"second_class_cgpa": 6.0,
	"pass_class_cgpa": 5.0,
	"grades": [
		{"grade": "O", "grade_point": 10, "from_percentage": 90, "to_percentage": 100,
		 "is_pass": 1, "description": "Outstanding"},
		{"grade": "A+", "grade_point": 9, "from_percentage": 80, "to_percentage": 89.99,
		 "is_pass": 1, "description": "Excellent"},
		{"grade": "A", "grade_point": 8, "from_percentage": 70, "to_percentage": 79.99,
		 "is_pass": 1, "description": "Very Good"},
		{"grade": "B+", "grade_point": 7, "from_percentage": 60, "to_percentage": 69.99,
		 "is_pass": 1, "description": "Good"},
		{"grade": "B", "grade_point": 6, "from_percentage": 55, "to_percentage": 59.99,
		 "is_pass": 1, "description": "Above Average"},
		{"grade": "C", "grade_point": 5, "from_percentage": 50, "to_percentage": 54.99,
		 "is_pass": 1, "description": "Average"},
		{"grade": "P", "grade_point": 4, "from_percentage": 40, "to_percentage": 49.99,
		 "is_pass": 1, "description": "Pass"},
		{"grade": "F", "grade_point": 0, "from_percentage": 0, "to_percentage": 39.99,
		 "is_pass": 0, "description": "Fail"},
	],
}

# NBA graduate attributes, verbatim in intent and paraphrased in wording.
PROGRAM_OUTCOMES = [
	("PO1", "Engineering knowledge",
	 "Apply knowledge of mathematics, science, engineering fundamentals and an engineering "
	 "specialisation to the solution of complex engineering problems."),
	("PO2", "Problem analysis",
	 "Identify, formulate, review literature and analyse complex engineering problems, "
	 "reaching substantiated conclusions using first principles."),
	("PO3", "Design/development of solutions",
	 "Design solutions for complex engineering problems and design system components or "
	 "processes that meet specified needs with appropriate consideration for public health, "
	 "safety and environmental factors."),
	("PO4", "Conduct investigations of complex problems",
	 "Use research-based knowledge and research methods including design of experiments, "
	 "analysis and interpretation of data and synthesis of information."),
	("PO5", "Modern tool usage",
	 "Create, select and apply appropriate techniques, resources and modern engineering and "
	 "IT tools with an understanding of their limitations."),
	("PO6", "The engineer and society",
	 "Apply reasoning informed by contextual knowledge to assess societal, health, safety, "
	 "legal and cultural issues relevant to professional engineering practice."),
	("PO7", "Environment and sustainability",
	 "Understand the impact of professional engineering solutions in societal and "
	 "environmental contexts and demonstrate knowledge of sustainable development."),
	("PO8", "Ethics",
	 "Apply ethical principles and commit to professional ethics, responsibilities and norms "
	 "of engineering practice."),
	("PO9", "Individual and team work",
	 "Function effectively as an individual and as a member or leader in diverse teams and "
	 "in multidisciplinary settings."),
	("PO10", "Communication",
	 "Communicate effectively on complex engineering activities with the engineering "
	 "community and with society at large."),
	("PO11", "Project management and finance",
	 "Demonstrate knowledge and understanding of engineering and management principles and "
	 "apply these to one's own work as a member and leader in a team."),
	("PO12", "Life-long learning",
	 "Recognise the need for, and have the preparation and ability to engage in independent "
	 "and life-long learning in the broadest context of technological change."),
]

PROGRAM_OUTCOMES = [
	{
		"outcome_id": code,
		"po_code": code,
		"outcome_type": "Programme Outcome",
		"graduate_attribute": attribute,
		"statement": statement,
		"is_active": 1,
	}
	for code, attribute, statement in PROGRAM_OUTCOMES
]

CRITERIA = [
	("NAAC", "1", "Curricular Aspects", 100),
	("NAAC", "2", "Teaching-Learning and Evaluation", 350),
	("NAAC", "2.1", "Student Enrolment and Profile", 40),
	("NAAC", "2.4", "Teacher Profile and Quality", 60),
	("NAAC", "2.7", "Student Satisfaction Survey", 60),
	("NAAC", "3", "Research, Innovations and Extension", 120),
	("NAAC", "3.3", "Research Publications and Awards", 30),
	("NAAC", "4", "Infrastructure and Learning Resources", 100),
	("NAAC", "5", "Student Support and Progression", 130),
	("NAAC", "5.1", "Student Support", 50),
	("NAAC", "6", "Governance, Leadership and Management", 100),
	("NAAC", "6.5", "Internal Quality Assurance System", 30),
	("NAAC", "7", "Institutional Values and Best Practices", 100),
	("NBA", "1", "Vision, Mission and Programme Educational Objectives", 60),
	("NBA", "2", "Programme Curriculum and Teaching-Learning Processes", 120),
	("NBA", "3", "Course Outcomes and Programme Outcomes", 120),
	("NBA", "3.1", "Establish the Correlation between the Courses and the POs", 20),
	("NBA", "3.2", "Attainment of Course Outcomes", 50),
	("NBA", "3.3", "Attainment of Programme Outcomes", 50),
	("NBA", "4", "Students' Performance", 150),
	("NBA", "4.1", "Enrolment Ratio and Success Rate", 40),
	("NBA", "4.5", "Placement, Higher Studies and Entrepreneurship", 40),
	("NBA", "5", "Faculty Information and Contributions", 200),
	("NBA", "5.1", "Student-Faculty Ratio and Cadre Proportion", 45),
	("NBA", "5.4", "Faculty Competencies and Development", 30),
	("NBA", "6", "Facilities and Technical Support", 80),
	("NBA", "6.1", "Laboratories and Equipment", 30),
	("NBA", "7", "Continuous Improvement", 50),
	("NIRF", "TLR", "Teaching, Learning and Resources", 100),
	("NIRF", "RP", "Research and Professional Practice", 100),
	("NIRF", "GO", "Graduation Outcomes", 100),
	("NIRF", "OI", "Outreach and Inclusivity", 100),
	("NIRF", "PR", "Perception", 100),
]

CRITERIA = [
	{
		"criterion_id": f"{framework}-{number}",
		"framework": framework,
		"criterion_number": number,
		"title": title,
		"weightage": weightage,
	}
	for framework, number, title, weightage in CRITERIA
]

CERTIFICATE_TYPES = [
	("BON", "Bonafide Certificate", "Bonafide", 2, 0, 0),
	("TC", "Transfer Certificate", "Transfer Certificate", 7, 1, 1),
	("MIG", "Migration Certificate", "Migration Certificate", 10, 1, 1),
	("CHR", "Character Certificate", "Character Certificate", 5, 0, 1),
	("CON", "Course Completion Certificate", "Course Completion", 5, 1, 1),
	("PDC", "Provisional Degree Certificate", "Provisional Degree", 15, 1, 1),
	("DMS", "Duplicate Marksheet", "Duplicate Marksheet", 15, 1, 0),
	("MED", "Medium of Instruction Certificate", "Other", 3, 0, 0),
	("ATT", "Attendance Certificate", "Other", 3, 0, 0),
	("FEE", "Fee Payment Certificate", "Other", 2, 0, 0),
	("INT", "Internship / NOC Letter", "Other", 3, 0, 0),
]

CERTIFICATE_TYPES = [
	{
		"certificate_code": code,
		"certificate_name": name,
		"category": category,
		"sla_days": sla,
		"requires_no_dues": no_dues,
		"one_per_student": once,
		"student_can_request": 1,
		"is_active": 1,
	}
	for code, name, category, sla, no_dues, once in CERTIFICATE_TYPES
]
