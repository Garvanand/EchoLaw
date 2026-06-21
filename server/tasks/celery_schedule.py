"""
EchoLaw: Celery Beat Schedule
Defines the continuous monitoring cadence for all regulatory sources.
"""

CELERY_BEAT_SCHEDULE = {
    # Clean APIs can be polled daily/hourly without risk
    'ingest_rbi_circulars': {
        'task': 'echolaw.tasks.ingest_rbi',
        'schedule': 86400, # Daily
    },
    'ingest_gst_council_notifications': {
        'task': 'echolaw.tasks.ingest_gst',
        'schedule': 86400, # Daily
    },
    'ingest_gazette_notifications': {
        'task': 'echolaw.tasks.ingest_data_gov_in',
        'schedule': 43200, # Twice Daily via DATA_GOV_IN_API_KEY
    },
    # Scraped sources must be rate-limited and run during off-peak hours
    'scrape_sebi_mca': {
        'task': 'echolaw.tasks.scrape_sebi_mca',
        'schedule': 172800, # Every 48 hours to avoid IP bans
    }
}
