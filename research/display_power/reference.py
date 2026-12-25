"""Display-only investment power for validated prebattle snapshots.
Never used by damage, RNG, AI, or matchmaking as the sole criterion.
"""
from dataclasses import dataclass

POINT_VALUE = 10
TIER_LEVELS = (1, 30, 60, 90, 120, 150)

@dataclass(frozen=True)
class Power:
    owner: str
    unit_id: str
    level: int
    tier: int
    vitality: int
    attack: int
    external_defense: int
    internal_defense: int
    evasion: int
    accuracy: int
    inactive_attack_points: int
    potential_power: int
    equipment_power: int

    @property
    def total(self):
        return self.potential_power + self.equipment_power

def _points(values):
    values = tuple(values)
    if len(values) != 7 or any(type(v) is not int or v < 0 for v in values):
        raise ValueError("expected 7 nonnegative integer points")
    return values

def unit_power(snapshot, damage_type):
    # Snapshot must already have passed the integration model's ownership,
    # equipment, allocation, level and branch checks.
    if damage_type not in ("external", "internal"):
        raise ValueError("unknown damage type")
    if type(snapshot.level) is not int or not 1 <= snapshot.level <= 150:
        raise ValueError("invalid level")
    if not isinstance(snapshot.owner, str) or not snapshot.owner or not isinstance(snapshot.id, str) or not snapshot.id:
        raise ValueError("invalid identity")
    p, e, points = map(_points, (snapshot.potential, snapshot.equipment, snapshot.points))
    if points != tuple(x+y for x,y in zip(p,e)):
        raise ValueError("snapshot source mismatch")
    atk = 1 if damage_type == "external" else 2
    inactive = 3-atk
    fields = (points[0],points[atk],points[3],points[4],points[5],points[6])
    if sum(fields) != snapshot.structural_power:
        raise ValueError("structural power mismatch")
    return Power(snapshot.owner,snapshot.id,snapshot.level,
                 sum(snapshot.level >= level for level in TIER_LEVELS),
                 *(x*POINT_VALUE for x in fields), points[inactive],
                 (sum(p)-p[inactive])*POINT_VALUE,
                 (sum(e)-e[inactive])*POINT_VALUE)

def team_power(snapshots_with_damage_type):
    pairs = tuple(snapshots_with_damage_type)
    if not 1 <= len(pairs) <= 5:
        raise ValueError("team size must be 1..5")
    ids = [(s.owner,s.id) for s,_ in pairs]
    gear_ids = [uid for s,_ in pairs for uid in s.gear_ids]
    if len(set(ids)) != len(ids) or len(set(gear_ids)) != len(gear_ids):
        raise ValueError("duplicate unit or equipment")
    # Composition rules are enforced by existing core.formation; not reimplemented.
    return sum(unit_power(s, kind).total for s,kind in pairs)
