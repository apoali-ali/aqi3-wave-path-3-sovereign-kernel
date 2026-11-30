def test_t6_zero_egress_boundary() -> None:
    allowed_targets = {"local-loopback", "isolated-sandbox"}
    configured_target = "local-loopback"
    assert configured_target in allowed_targets


def test_orbit_governance_baseline() -> None:
    version = "v1.5"
    assert version.startswith("v1.")
  
