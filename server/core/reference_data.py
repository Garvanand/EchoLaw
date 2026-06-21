"""
EchoLaw: Reference Data Loader
Tracks versioned definitions of regulatory thresholds, like MSME limits,
which change over time.
"""

MSME_THRESHOLDS = {
    "v2020_onwards": {
        "Micro": {"investment_cr": 1.0, "turnover_cr": 5.0},
        "Small": {"investment_cr": 10.0, "turnover_cr": 50.0},
        "Medium": {"investment_cr": 50.0, "turnover_cr": 250.0}
    }
}

ACTIVE_VERSION = "v2020_onwards"

def get_msme_threshold(version=None):
    if version is None:
        version = ACTIVE_VERSION
    return MSME_THRESHOLDS.get(version, MSME_THRESHOLDS["v2020_onwards"])

def get_active_version() -> str:
    return ACTIVE_VERSION

def apply_new_threshold_version(version_tag: str, thresholds: dict):
    """
    Called after human review to commit a new active threshold version.
    """
    global ACTIVE_VERSION
    MSME_THRESHOLDS[version_tag] = thresholds
    ACTIVE_VERSION = version_tag
