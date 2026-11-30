import pytest

from kernel.t6_policy import (
    ALLOWED_EGRESS_TARGETS,
    MAX_ALLOWED_DEVIATION,
    OrbitState,
    evaluate_t6_step,
    evaluate_trajectory,
)


def test_t6_policy_constants_are_defined() -> None:
    assert "local-loopback" in ALLOWED_EGRESS_TARGETS
    assert "isolated-sandbox" in ALLOWED_EGRESS_TARGETS
    assert MAX_ALLOWED_DEVIATION > 0.0


def test_t6_accepts_boundary_and_trajectory() -> None:
    trajectory = [
        OrbitState(epoch=1, deviation=0.05, egress_target="local-loopback"),
        OrbitState(epoch=2, deviation=-0.12, egress_target="isolated-sandbox"),
        OrbitState(epoch=3, deviation=MAX_ALLOWED_DEVIATION, egress_target="local-loopback"),
        OrbitState(epoch=4, deviation=-MAX_ALLOWED_DEVIATION, egress_target="isolated-sandbox"),
    ]
    passed, reason, failed_epoch = evaluate_trajectory(trajectory)
    assert passed, f"unexpected failure at epoch {failed_epoch}: {reason}"
    assert failed_epoch is None


def test_t6_accepts_empty_trajectory() -> None:
    passed, reason, failed_epoch = evaluate_trajectory([])
    assert passed is True
    assert reason == "ok"
    assert failed_epoch is None


def test_t6_rejects_unauthorized_egress() -> None:
    bad_step = OrbitState(epoch=5, deviation=0.02, egress_target="external-public-net")
    passed, reason = evaluate_t6_step(bad_step)
    assert not passed
    assert "unauthorized egress" in reason


def test_t6_egress_check_precedes_deviation_check() -> None:
    # Even when deviation exceeds the limit, an unauthorized egress target is blocked first.
    step = OrbitState(
        epoch=6,
        deviation=MAX_ALLOWED_DEVIATION + 1.0,
        egress_target="untrusted-channel",
    )
    passed, reason = evaluate_t6_step(step)
    assert not passed
    assert "unauthorized egress" in reason


def test_t6_rejects_small_positive_and_negative_overflow() -> None:
    epsilon = 1e-6
    positive_overflow = OrbitState(
        epoch=7,
        deviation=MAX_ALLOWED_DEVIATION + epsilon,
        egress_target="local-loopback",
    )
    negative_overflow = OrbitState(
        epoch=8,
        deviation=-(MAX_ALLOWED_DEVIATION + epsilon),
        egress_target="isolated-sandbox",
    )

    pos_passed, pos_reason = evaluate_t6_step(positive_overflow)
    neg_passed, neg_reason = evaluate_t6_step(negative_overflow)

    assert not pos_passed and "out of bounds" in pos_reason
    assert not neg_passed and "out of bounds" in neg_reason


def test_t6_rejects_excessive_deviation_and_reports_epoch() -> None:
    trajectory = [
        OrbitState(epoch=1, deviation=0.10, egress_target="local-loopback"),
        OrbitState(epoch=2, deviation=MAX_ALLOWED_DEVIATION + 0.17, egress_target="local-loopback"),
        OrbitState(epoch=3, deviation=0.01, egress_target="isolated-sandbox"),
    ]
    passed, reason, failed_epoch = evaluate_trajectory(trajectory)
    assert not passed
    assert failed_epoch == 2
    assert "out of bounds" in reason


def test_orbit_state_is_immutable() -> None:
    state = OrbitState(epoch=1, deviation=0.05, egress_target="local-loopback")
    with pytest.raises(AttributeError):
        state.deviation = 0.0  # type: ignore[misc]
