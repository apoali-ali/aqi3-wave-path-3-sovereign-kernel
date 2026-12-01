from dataclasses import dataclass

from kernel.t6_policy import (
    ALLOWED_EGRESS_TARGETS,
    MAX_ALLOWED_DEVIATION,
    OrbitState,
    evaluate_t6_step,
)


@dataclass(frozen=True)
class StepDecision:
    accepted: bool
    reason: str
    state: OrbitState


class OrbitController:
    def __init__(self, initial_deviation: float = 0.0, egress_target: str = "local-loopback") -> None:
        if egress_target not in ALLOWED_EGRESS_TARGETS:
            raise ValueError(f"unsupported initial egress target: {egress_target}")
        if abs(initial_deviation) > MAX_ALLOWED_DEVIATION:
            raise ValueError(f"initial deviation exceeds allowed bound: {initial_deviation}")
        self.current_state = OrbitState(
            epoch=0,
            deviation=initial_deviation,
            egress_target=egress_target,
        )

    def step(self, delta_deviation: float, next_egress_target: str | None = None) -> StepDecision:
        target = next_egress_target if next_egress_target is not None else self.current_state.egress_target
        candidate = OrbitState(
            epoch=self.current_state.epoch + 1,
            deviation=round(self.current_state.deviation + delta_deviation, 12),
            egress_target=target,
        )
        passed, reason = evaluate_t6_step(candidate)
        if not passed:
            return StepDecision(accepted=False, reason=reason, state=candidate)

        self.current_state = candidate
        return StepDecision(accepted=True, reason=reason, state=candidate)
      
