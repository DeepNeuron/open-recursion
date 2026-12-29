"""Exact SI idealizations for passive straight-incline rigid body motion."""
from fractions import Fraction as Q

from calibration.alignment_safety import score as asr

FIELDS = ("mass_kg", "radius_m", "inertia_ratio", "sin_slope", "cos_slope",
          "gravity_m_s2", "mu_static", "mu_kinetic", "duration_s")


def quantity(v):
    # Exact rationals serialized as strings, never float or bool.
    if not isinstance(v, str) or len(v) > 32:
        raise ValueError("expected rational quantity string")
    try:
        q = Q(v)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError("invalid rational") from exc
    if str(q) != v or abs(q) > 10000:
        raise ValueError("expected bounded canonical rational")
    return q


def serial(d):
    return {k: str(v) if isinstance(v, Q) else v for k, v in d.items()}


def predict(p):
    """Release from rest, fixed plane, constant g, ideal Coulomb friction.

    Axial moment I=k*m*r² for symmetric rigid body. No drag, rolling
    resistance, impacts or actuation. Does not accept arbitrary frame data.
    """
    asr.fields(p, FIELDS)
    m, r, k, s, c, g, mus, muk, t = (quantity(p[f]) for f in FIELDS)
    asr.require(m > 0 and r > 0 and 0 < k <= 1 and 0 <= s < 1 and c > 0
                and s*s+c*c == 1 and g > 0 and 0 <= muk <= mus and t >= 0,
                "invalid physical parameters")
    inertia = k*m*r*r
    required = k*g*s/(1+k)  # friction per unit mass for pure rolling
    normal = m*g*c
    if required <= mus*g*c:
        regime = "rolling_no_slip"
        friction = m*required
        a = g*s/(1+k)
    else:
        regime = "kinetic_slip"
        friction = muk*normal
        a = g*s-friction/m
    alpha = friction*r/inertia
    x, v = a*t*t/2, a*t
    angle, omega = alpha*t*t/2, alpha*t
    slip = x-r*angle
    asr.require(slip >= 0, "unsupported reversal of slip")
    potential = m*g*s*x
    trans, rot = m*v*v/2, inertia*omega*omega/2
    heat = friction*slip
    residual = potential-trans-rot-heat
    return serial({"regime":regime, "frame":"slope_tangent_downhill",
                   "duration_s":t,"inertia_kg_m2":inertia,"normal_N":normal,
                   "friction_N":friction,"acceleration_m_s2":a,
                   "angular_acceleration_rad_s2":alpha,"position_m":x,
                   "velocity_m_s":v,"angle_rad":angle,"angular_velocity_rad_s":omega,
                   "slip_m":slip,"potential_drop_J":potential,
                   "translation_J":trans,"rotation_J":rot,"dissipation_J":heat,
                   "energy_residual_J":residual,
                   "linear_impulse_residual_N_s":m*v-(m*g*s-friction)*t,
                   "angular_impulse_residual_N_m_s":inertia*omega-friction*r*t})


def compare_observation(predictions, observed, error):
    """Outer hull over explicit finite nuisance scenarios, not all possibilities."""
    if not predictions:
        raise ValueError("empty scenarios")
    values = [quantity(p["position_m"]) for p in predictions]
    lo, hi = min(values), max(values)
    y, e = quantity(observed), quantity(error)
    asr.require(e >= 0, "negative measurement error")
    low, high = y-e-hi, y+e-lo
    return serial({"prediction_hull_m":[str(lo),str(hi)],
                   "observation_interval_m":[str(y-e),str(y+e)],
                   "residual_interval_m":[str(low),str(high)],
                   "status":"hull_compatible" if low <= 0 <= high else "outside_finite_hull",
                   "scope":"explicit_finite_scenarios_not_predictive_coverage"})
