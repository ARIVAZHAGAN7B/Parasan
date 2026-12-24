DIRECTOR_EMAIL = "parasan@parasanmachineries.in"


def get_website_user_home_page(user: str) -> str | None:
	"""Route only the director email to the custom dashboard; others fall back to default Desk."""
	if user == DIRECTOR_EMAIL:
		return "desk/parasan-dashboard"
	return None
