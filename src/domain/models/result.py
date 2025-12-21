"""
Result domain model.

This module provides a Result type for representing success or failure
of operations, following the functional programming Either pattern.

Used throughout the application for error handling without exceptions.
"""

from dataclasses import dataclass
from typing import Generic, TypeVar, Optional, Union


T = TypeVar('T')  # Success type
E = TypeVar('E')  # Error type


@dataclass(frozen=True)
class Success(Generic[T]):
    """
    Represents a successful operation result.

    Attributes:
        value: The success value
    """
    value: T

    def is_success(self) -> bool:
        """Check if result is success."""
        return True

    def is_failure(self) -> bool:
        """Check if result is failure."""
        return False


@dataclass(frozen=True)
class Failure(Generic[E]):
    """
    Represents a failed operation result.

    Attributes:
        error: The error value/message
    """
    error: E

    def is_success(self) -> bool:
        """Check if result is success."""
        return False

    def is_failure(self) -> bool:
        """Check if result is failure."""
        return True


# Type alias for Result
Result = Union[Success[T], Failure[E]]


def success(value: T) -> Success[T]:
    """
    Create a Success result.

    Args:
        value: The success value

    Returns:
        Success instance
    """
    return Success(value)


def failure(error: E) -> Failure[E]:
    """
    Create a Failure result.

    Args:
        error: The error value/message

    Returns:
        Failure instance
    """
    return Failure(error)
