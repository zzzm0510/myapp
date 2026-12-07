export interface PetStage {
  stage: number
  name: string
  min: number
  next: number | null
}

export const PET_STAGES: PetStage[] = [
  { stage: 1, name: '幼崽', min: 0, next: 30 },
  { stage: 2, name: '少年', min: 30, next: 70 },
  { stage: 3, name: '青年', min: 70, next: 110 },
  { stage: 4, name: '成年', min: 110, next: null }
]

export function getPetStage(points: number): PetStage {
  if (points >= 110) {
    return PET_STAGES[3]
  }
  if (points >= 70) {
    return PET_STAGES[2]
  }
  if (points >= 30) {
    return PET_STAGES[1]
  }
  return PET_STAGES[0]
}
