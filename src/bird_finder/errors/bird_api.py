from bird_finder.errors.base import BirdFinderError


class BirdAPIError(BirdFinderError):
    """Raised when there is an issue with the Bird API communication."""
