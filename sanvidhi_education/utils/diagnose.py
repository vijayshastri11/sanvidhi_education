# Copyright (c) 2026, Sanvidhi Tech Pvt. Ltd. and contributors
# For license information, please see license.txt

"""Post-install self-check.

Run from the bench when the app is installed but something is not showing up:

    bench --site <site> execute sanvidhi_education.utils.diagnose.run
"""

import frappe


def run():
	checks = [
		("App installed", lambda: "sanvidhi_education" in frappe.get_installed_apps()),
		("Module Def exists", lambda: frappe.db.exists("Module Def", "Sanvidhi Education")),
		(
			"Module Def points at this app",
			lambda: frappe.db.get_value("Module Def", "Sanvidhi Education", "app_name")
			== "sanvidhi_education",
		),
		("Workspace exists", lambda: frappe.db.exists("Workspace", "Sanvidhi Education")),
		(
			"Workspace is public",
			lambda: frappe.db.get_value("Workspace", "Sanvidhi Education", "public") == 1,
		),
		(
			"Workspace bound to app",
			lambda: frappe.db.get_value("Workspace", "Sanvidhi Education", "app")
			== "sanvidhi_education",
		),
		(
			"Logo asset built",
			lambda: bool(
				frappe.utils.get_files_path()
				and __import__("os").path.exists(
					frappe.get_app_path("sanvidhi_education", "public", "images", "logo.svg")
				)
			),
		),
		(
			"add_to_apps_screen declared",
			lambda: bool(frappe.get_hooks("add_to_apps_screen", app_name="sanvidhi_education")),
		),
		("DocTypes installed", lambda: frappe.db.count("DocType", {"module": "Sanvidhi Education"})),
		("Roles created", lambda: frappe.db.exists("Role", "Sanvidhi Education Manager")),
		("Settings record", lambda: frappe.db.exists("Sanvidhi Education Settings", "Sanvidhi Education Settings")),
	]

	print("\nSanvidhi Education — installation check\n" + "-" * 46)
	failed = 0
	for label, check in checks:
		try:
			result = check()
		except Exception as exc:
			result = False
			label = f"{label}  ({exc})"
		mark = "OK  " if result else "FAIL"
		if not result:
			failed += 1
		print(f"  [{mark}] {label}" + (f"  -> {result}" if result and result is not True else ""))

	print("-" * 46)
	if failed:
		print(f"{failed} check(s) failed.\n")
		print("Most common fixes:")
		print("  bench --site <site> migrate")
		print("  bench build --app sanvidhi_education")
		print("  bench --site <site> clear-cache")
		print("  bench restart")
	else:
		print("All checks passed. The app tile should be visible at /apps.\n")
	return failed == 0


def show_home_page_config():
	"""Prints everything that can redirect the site root, in resolution order.

	Use this if the ERP root URL is landing somewhere unexpected.
	"""
	print("\nHome page resolution\n" + "-" * 46)
	print("  Website Settings -> home_page      :", frappe.db.get_single_value("Website Settings", "home_page"))
	print("  Website Settings -> role_home_page :", frappe.db.get_single_value("Website Settings", "role_home_page"))
	for role in frappe.get_all("Role", filters={"home_page": ("!=", "")}, fields=["name", "home_page"]):
		print(f"  Role {role.name!r} home_page      : {role.home_page}")
	for app in frappe.get_installed_apps():
		for hook in ("home_page", "app_home", "role_home_page", "get_website_user_home_page"):
			value = frappe.get_hooks(hook, app_name=app)
			if value:
				print(f"  hook {hook} [{app}] : {value}")
	print("-" * 46 + "\n")
