"""Data model for parcels (Phase 1 - data design)."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Parcel:
    """A single parcel.

    id        : unique parcel id (e.g. 'P01')
    dest      : delivery point = node number in the road graph
    weight    : integer weight in kg (knapsack 'weight')
    priority  : 1 (low) .. 5 (urgent)
    deadline  : delivery deadline in hours from now (smaller = more urgent)
    """
    id: str
    dest: int
    weight: int
    priority: int
    deadline: int

    @property
    def value(self) -> int:
        """Knapsack 'value': how valuable it is to put this parcel on the van.

        Higher priority and tighter deadline => higher value.
        value = 10 * priority + max(0, 12 - deadline)
        """
        return 10 * self.priority + max(0, 12 - self.deadline)

    @staticmethod
    def sort_key(p):
        """Ordering: earliest deadline first, then higher priority, then id."""
        return (p.deadline, -p.priority, p.id)
