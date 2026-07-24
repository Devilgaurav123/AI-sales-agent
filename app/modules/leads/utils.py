"""
Custom exceptions for the leads module (no separate exceptions.py in this
module's given layout, so they live here instead of adding an extra file).
"""
from fastapi import HTTPException, status


class LeadNotFoundError(HTTPException):
    def __init__(self) -> None:
        super().__init__(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found")