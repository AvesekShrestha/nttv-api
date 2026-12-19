from dataclasses import dataclass

from pydantic import ConfigDict

@dataclass
class UserSummary:
    total_user: int
    total_admin: int
    total_agent: int
    total_customer: int
