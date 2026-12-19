from dataclasses import dataclass

from pydantic import ConfigDict

@dataclass
class CategorySummary:
    total_category : int
    inactive_category : int
    active_category : int

