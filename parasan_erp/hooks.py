app_name = "parasan_erp"
app_title = "parasan"
app_publisher = "parasan"
app_description = "parasan"
app_email = "parasan@gmail.com"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "parasan_erp",
# 		"logo": "/assets/parasan_erp/logo.png",
# 		"title": "parasan",
# 		"route": "/parasan_erp",
# 		"has_permission": "parasan_erp.api.permission.has_app_permission",
# 	}
# ]

# The dock, the rail down the left of the desk, is a document rather than a hook. Author it in
# Manage Dock on a developer-mode site and press Export to App, and it is written to
# `parasan_erp/dock/parasan_erp/parasan_erp.json` for git to carry. An app that ships none has no
# rail: its sidebar gets a switcher in the header instead.
#
# A companion app, one that extends a host app rather than standing on its own, says so with
# `mount_on` on that same record, and its entries are appended to the host's rail. Mounting keeps
# the companion off the apps screen, so it takes precedence over any add_to_apps_screen above.

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/parasan_erp/css/parasan_erp.css"
# app_include_js = "/assets/parasan_erp/js/parasan_erp.js"

# include js, css files in header of web template
# web_include_css = "/assets/parasan_erp/css/parasan_erp.css"
# web_include_js = "/assets/parasan_erp/js/parasan_erp.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "parasan_erp/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
doctype_js = {"Quotation": "public/js/quotation.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_kanban_js = {"doctype" : "public/js/doctype_kanban.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "parasan_erp/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by user email)
get_website_user_home_page = "parasan_erp.utils.home_page.get_website_user_home_page"

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# automatically load and sync documents of this doctype from downstream apps
# importable_doctypes = [doctype_1]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "parasan_erp.utils.jinja_methods",
# 	"filters": "parasan_erp.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "parasan_erp.install.before_install"
# after_install = "parasan_erp.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "parasan_erp.uninstall.before_uninstall"
# after_uninstall = "parasan_erp.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "parasan_erp.utils.before_app_install"
# after_app_install = "parasan_erp.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "parasan_erp.utils.before_app_uninstall"
# after_app_uninstall = "parasan_erp.utils.after_app_uninstall"

# Build
# ------------------
# To hook into the build process

# after_build = "parasan_erp.build.after_build"

# To hook into the build process of other apps
# The list of apps being built is passed as an argument

# after_app_build = "parasan_erp.build.after_app_build"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "parasan_erp.notifications.get_notification_config"

# Awesome Bar
# -----------
# Extra search results: list of dicts with label, description, route, index.
# route: ["List", "ToDo"], "/desk/docs/some/page", or "https://example.com"
# awesomebar_search = ["parasan_erp.search.awesomebar_results"]

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# Document Events
# ---------------
# Hook on document methods and events

doc_events = {
	"Employee": {
		"autoname": "parasan_erp.doc_events.employee.autoname_by_employee_number",
	},
	"Purchase Order": {
		"onload": "parasan_erp.doc_events.stock_confidentiality.strip_financial_onload_data",
		"before_submit": "parasan_erp.doc_events.purchase_order.validate_director_approval_before_submit",
	},
	"Supplier Quotation": {
		"onload": "parasan_erp.doc_events.stock_confidentiality.strip_financial_onload_data",
	},
	"Sales Order": {
		"onload": "parasan_erp.doc_events.stock_confidentiality.strip_financial_onload_data",
	},
	"Quotation": {
		"before_print": "parasan_erp.doc_events.quotation.block_unapproved_print",
	},
	"Purchase Receipt": {
		"onload": "parasan_erp.doc_events.stock_confidentiality.strip_financial_onload_data",
	},
	"Delivery Note": {
		"onload": "parasan_erp.doc_events.stock_confidentiality.strip_financial_onload_data",
	},
	"Stock Entry": {
		"onload": "parasan_erp.doc_events.stock_confidentiality.strip_financial_onload_data",
	},
	"Stock Reconciliation": {
		"onload": "parasan_erp.doc_events.stock_confidentiality.strip_financial_onload_data",
	},
}

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"parasan_erp.tasks.all"
# 	],
# 	"daily": [
# 		"parasan_erp.tasks.daily"
# 	],
# 	"hourly": [
# 		"parasan_erp.tasks.hourly"
# 	],
# 	"weekly": [
# 		"parasan_erp.tasks.weekly"
# 	],
# 	"monthly": [
# 		"parasan_erp.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "parasan_erp.install.before_tests"

# Extend DocType Class
# ------------------------------
#
# Specify custom mixins to extend the standard doctype controller.
# extend_doctype_class = {
# 	"Task": "parasan_erp.custom.task.CustomTaskMixin"
# }

# Overriding Methods
# ------------------------------
#
override_whitelisted_methods = {
	"frappe.desk.query_report.run": "parasan_erp.utils.report_security.run_report",
	"frappe.desk.query_report.export_query": "parasan_erp.utils.report_security.export_report",
}
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "parasan_erp.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["parasan_erp.utils.before_request"]
# after_request = ["parasan_erp.utils.after_request"]

# Job Events
# ----------
# before_job = ["parasan_erp.utils.before_job"]
# after_job = ["parasan_erp.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"parasan_erp.auth.validate"
# ]

# on_social_login = "parasan_erp.auth.on_social_login"

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []

