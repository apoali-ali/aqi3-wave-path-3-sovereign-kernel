from dataclasses import dataclass

ALLOWED_EGRESS_TARGETS: frozenset[str] = frozenset(
    {"local-loopback", "isolated-sandbox"}
)
MAX_ALLOWED_DEVIATION: float = 0.25


@dataclass(frozen=True)
class OrbitState:
    epoch: int
    deviation: float
    egress_target: str


def evaluate_t6_step(state: OrbitState) -> tuple[bool, str]:
    if state.egress_target not in ALLOWED_EGRESS_TARGETS:
        return False, f"blocked unauthorized egress target: {state.egress_target}"
    if abs(state.deviation) > MAX_ALLOWED_DEVIATION:
        return False, f"orbit deviation out of bounds: {state.deviation}"
    return True, "ok"


def evaluate_trajectory(states: list[OrbitState]) -> tuple[bool, str, int | None]:
    for state in states:
        passed, reason = evaluate_t6_step(state)
        if not passed:
            return False, reason, state.epoch
    return True, "ok", None
  
