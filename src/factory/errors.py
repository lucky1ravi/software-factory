"""Errors that carry a message a person can act on."""


class FactoryError(Exception):
    """Base class for everything that the factory refuses to do."""


class ConfigError(FactoryError):
    """A settings file is missing or wrong."""


class NotAllowedError(FactoryError):
    """The person or the moment is wrong for this action."""


class RecordError(FactoryError):
    """A run record is missing, damaged or out of date."""


class ServerBusyError(RecordError):
    """A server that the app's packages come from stayed busy."""


class LimitReachedError(FactoryError):
    """The run has no money or time left for another step."""
