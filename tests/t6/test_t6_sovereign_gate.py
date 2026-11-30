from dataclasses import dataclass


@dataclass(frozen=True)
class OrbitState:
    epoch: int
    deviation: float
    egress_target: str


ALLOWED_EGRESS_TARGETS = {"local-loopback", "isolated-sandbox"}
MAX_ALLOWED_DEVIATION = 0.25


def evaluate_t6_step(state: OrbitState) -> tuple[bool, str]:
    if state.egress_target not in ALLOWED_EGRESS_TARGETS:
        return False, f"blocked unauthorized egress target: {state.egress_target}"
    if abs(state.deviation) > MAX_ALLOWED_DEVIATION:
        return False, f"orbit deviation out of bounds: {state.deviation}"
    return True, "ok"


def test_t6_nominal_and_bounded_drift() -> None:
    trajectory = [
        OrbitState(epoch=1, deviation=0.05, egress_target="local-loopback"),
        OrbitState(epoch=2, deviation=-0.12, egress_target="isolated-sandbox"),
        OrbitState(epoch=3, deviation=0.25, egress_target="local-loopback"),
    ]
    for step in trajectory:
        passed, reason = evaluate_t6_step(step)
        assert passed, f"unexpected failure at epoch {step.epoch}: {reason}"


def test_t6_rejects_unauthorized_egress() -> None:
    bad_step = OrbitState(epoch=4, deviation=0.02, egress_target="external-public-net")
    passed, reason = evaluate_t6_step(bad_step)
    assert not passed
    assert "unauthorized egress" in reason


def test_t6_rejects_excessive_deviation() -> None:
    unstable_step = OrbitState(epoch=5, deviation=0.42, egress_target="local-loopback")
    passed, reason = evaluate_t6_step(unstable_step)
    assert not passed
    assert "out of bounds" in reason
  
