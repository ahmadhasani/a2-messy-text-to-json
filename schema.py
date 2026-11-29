
from typing import Optional
from pydantic import BaseModel


class Extracted(BaseModel):
    title: Optional[str] = None
    company: Optional[str] = None
    location: Optional[str] = None
    salary: Optional[str] = None
    skills: Optional[list[str]] = None
    employment_type: Optional[str] = None
    experience: Optional[str] = None
