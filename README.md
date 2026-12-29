An automated weather agent for campers at Upper Pines Campground in Yosemite Valley that pairs rule-based safety alerts with daily forecast briefings to help plan trips and gear.
A daily timer runs the code on a scheduled computer to save history to the notebook/state log, trigger alerts when rules fire, and publish updates for the read-only dashboard to display.
AI writes the daily forecast briefing, rule-based thresholds handle safety alerts and Discord notifications, and the current version runs in demo mode when no AI API key is available.
A limitation is that briefings can go stale during workflow or AI outages, and a realistic next improvement is adding an automated freshness check that flags or hides expired forecast_date values.
