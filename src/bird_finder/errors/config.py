from bird_finder.errors.base import BirdFinderError


class ConfigurationError(BirdFinderError):
    """Raised when there is an issue with the application's configuration."""
