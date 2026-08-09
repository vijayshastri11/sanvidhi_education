# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

"""Approval chains installed at setup time.

Every one of these follows the same shape: a draft state the requester owns, one
or more verification states, an approval state that triggers the downstream
posting, and a terminal rejection. The approver roles are seeded roles, so an
institute can re-point them without touching code.
"""

MGR = "Sanvidhi Education Manager"


def state(name, doc_status, allow_edit, style="", only_owner=0):
	return {
		"state": name,
		"doc_status": doc_status,
		"allow_edit": allow_edit,
		"style": style,
		"is_optional_state": 0,
		"only_allow_edit_for_owner": only_owner,
	}


def transition(from_state, action, to_state, allowed, condition=None):
	row = {
		"state": from_state,
		"action": action,
		"next_state": to_state,
		"allowed": allowed,
		"allow_self_approval": 0,
	}
	if condition:
		row["condition"] = condition
	return row


WORKFLOWS = [
	# ------------------------------------------------------ fee concessions
	{
		"workflow_name": "Concession Application Approval",
		"document_type": "Concession Application",
		"send_email_alert": 1,
		"states": [
			state("Draft", "0", "Fee Officer", "", only_owner=1),
			state("Submitted", "1", "Fee Officer", "Warning"),
			state("Verified", "1", "Fee Officer", "Info"),
			state("Approved", "1", MGR, "Success"),
			state("Rejected", "1", MGR, "Danger"),
		],
		"transitions": [
			transition("Draft", "Submit", "Submitted", "Fee Officer"),
			transition("Submitted", "Verify", "Verified", "Fee Officer"),
			transition("Submitted", "Reject", "Rejected", "Fee Officer"),
			transition("Verified", "Approve", "Approved", "Principal"),
			transition("Verified", "Approve", "Approved", MGR),
			transition("Verified", "Reject", "Rejected", MGR),
		],
	},
	# ----------------------------------------------------- lab consumables
	{
		"workflow_name": "Lab Consumable Indent Approval",
		"document_type": "Lab Consumable Indent",
		"send_email_alert": 1,
		"states": [
			state("Draft", "0", "Lab Incharge", "", only_owner=1),
			state("Submitted", "1", "Lab Incharge", "Warning"),
			state("HOD Approved", "1", "HOD", "Info"),
			state("Budget Checked", "1", "Accounts User", "Info"),
			state("Material Requested", "1", "Purchase User", "Primary"),
			state("Ordered", "1", "Purchase User", "Primary"),
			state("Received", "1", "Lab Incharge", "Success"),
			state("Closed", "1", MGR, "Success"),
			state("Rejected", "1", "HOD", "Danger"),
		],
		"transitions": [
			transition("Draft", "Submit", "Submitted", "Lab Incharge"),
			transition("Submitted", "Approve", "HOD Approved", "HOD"),
			transition("Submitted", "Reject", "Rejected", "HOD"),
			transition("HOD Approved", "Check Budget", "Budget Checked", "Accounts User"),
			transition("HOD Approved", "Reject", "Rejected", "Accounts User"),
			transition("Budget Checked", "Raise Material Request", "Material Requested",
			           "Purchase User"),
			transition("Material Requested", "Mark Ordered", "Ordered", "Purchase User"),
			transition("Ordered", "Mark Received", "Received", "Lab Incharge"),
			transition("Received", "Close", "Closed", MGR),
		],
	},
	# ---------------------------------------------------------- certificates
	{
		"workflow_name": "Certificate Request Approval",
		"document_type": "Certificate Request",
		"send_email_alert": 1,
		"states": [
			state("Draft", "0", "Certificate Officer", "", only_owner=1),
			state("Submitted", "1", "Certificate Officer", "Warning"),
			state("Under Verification", "1", "Certificate Officer", "Info"),
			state("Approved", "1", "Certificate Officer", "Info"),
			state("Issued", "1", "Certificate Officer", "Success"),
			state("Rejected", "1", "Certificate Officer", "Danger"),
		],
		"transitions": [
			transition("Draft", "Submit", "Submitted", "Certificate Officer"),
			transition("Submitted", "Start Verification", "Under Verification",
			           "Certificate Officer"),
			transition("Under Verification", "Approve", "Approved", "HOD"),
			transition("Under Verification", "Approve", "Approved", "Certificate Officer"),
			transition("Under Verification", "Reject", "Rejected", "Certificate Officer"),
			transition("Approved", "Issue", "Issued", "Certificate Officer"),
		],
	},
	# -------------------------------------------------------- CAS promotion
	{
		"workflow_name": "CAS Promotion Approval",
		"document_type": "CAS Promotion Application",
		"send_email_alert": 1,
		"states": [
			state("Draft", "0", "Instructor", "", only_owner=1),
			state("Submitted", "1", "Instructor", "Warning"),
			state("HOD Recommended", "1", "HOD", "Info"),
			state("Screening Committee", "1", MGR, "Info"),
			state("Selection Committee", "1", "Principal", "Info"),
			state("Approved", "1", "Principal", "Success"),
			state("Deferred", "1", "Principal", "Warning"),
			state("Rejected", "1", "Principal", "Danger"),
		],
		"transitions": [
			transition("Draft", "Submit", "Submitted", "Instructor"),
			transition("Submitted", "Recommend", "HOD Recommended", "HOD"),
			transition("Submitted", "Reject", "Rejected", "HOD"),
			transition("HOD Recommended", "Send to Screening", "Screening Committee", MGR),
			transition("Screening Committee", "Send to Selection", "Selection Committee",
			           "Principal"),
			transition("Screening Committee", "Defer", "Deferred", MGR),
			transition("Selection Committee", "Approve", "Approved", "Principal"),
			transition("Selection Committee", "Reject", "Rejected", "Principal"),
		],
	},
	# --------------------------------------------------------- substitution
	{
		"workflow_name": "Substitution Request Approval",
		"document_type": "Substitution Request",
		"send_email_alert": 1,
		"states": [
			state("Draft", "0", "Instructor", "", only_owner=1),
			state("Submitted", "1", "Instructor", "Warning"),
			state("Substitute Accepted", "1", "Instructor", "Info"),
			state("Approved", "1", "Timetable Coordinator", "Success"),
			state("Rejected", "1", "Timetable Coordinator", "Danger"),
		],
		"transitions": [
			transition("Draft", "Submit", "Submitted", "Instructor"),
			transition("Submitted", "Accept", "Substitute Accepted", "Instructor"),
			transition("Submitted", "Reject", "Rejected", "Instructor"),
			transition("Substitute Accepted", "Approve", "Approved", "Timetable Coordinator"),
			transition("Substitute Accepted", "Approve", "Approved", "HOD"),
			transition("Substitute Accepted", "Reject", "Rejected", "Timetable Coordinator"),
		],
	},
	# --------------------------------------------------------- fee refunds
	{
		"workflow_name": "Fee Refund Approval",
		"document_type": "Fee Refund Request",
		"send_email_alert": 1,
		"states": [
			state("Draft", "0", "Fee Officer", "", only_owner=1),
			state("Submitted", "1", "Fee Officer", "Warning"),
			state("No Dues Verified", "1", "Fee Officer", "Info"),
			state("Accounts Approved", "1", "Accounts Manager", "Info"),
			state("Approved", "1", "Principal", "Success"),
			state("Paid", "1", "Accounts Manager", "Success"),
			state("Rejected", "1", "Principal", "Danger"),
		],
		"transitions": [
			transition("Draft", "Submit", "Submitted", "Fee Officer"),
			transition("Submitted", "Verify No Dues", "No Dues Verified", "Fee Officer"),
			transition("No Dues Verified", "Approve", "Accounts Approved", "Accounts Manager"),
			transition("No Dues Verified", "Reject", "Rejected", "Accounts Manager"),
			transition("Accounts Approved", "Approve", "Approved", "Principal"),
			transition("Accounts Approved", "Reject", "Rejected", "Principal"),
			transition("Approved", "Mark Paid", "Paid", "Accounts Manager"),
		],
	},
	# ----------------------------------------------------- reschedule request
	{
		"workflow_name": "Instalment Reschedule Approval",
		"document_type": "Instalment Reschedule Request",
		"send_email_alert": 1,
		"states": [
			state("Draft", "0", "Fee Officer", "", only_owner=1),
			state("Submitted", "1", "Fee Officer", "Warning"),
			state("Approved", "1", MGR, "Success"),
			state("Rejected", "1", MGR, "Danger"),
		],
		"transitions": [
			transition("Draft", "Submit", "Submitted", "Fee Officer"),
			transition("Submitted", "Approve", "Approved", MGR),
			transition("Submitted", "Approve", "Approved", "Principal"),
			transition("Submitted", "Reject", "Rejected", MGR),
		],
	},
]
