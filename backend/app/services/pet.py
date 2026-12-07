from dataclasses import dataclass


@dataclass(frozen=True)
class PetStage:
    level: int
    name: str
    min_points: int
    next_points: int | None


PET_STAGES: tuple[PetStage, ...] = (
    PetStage(level=1, name="幼崽", min_points=0, next_points=30),
    PetStage(level=2, name="少年", min_points=30, next_points=70),
    PetStage(level=3, name="青年", min_points=70, next_points=110),
    PetStage(level=4, name="成年", min_points=110, next_points=None),
)


def stage_for(points: int) -> PetStage:
    if points >= 110:
        return PET_STAGES[3]
    if points >= 70:
        return PET_STAGES[2]
    if points >= 30:
        return PET_STAGES[1]
    return PET_STAGES[0]
