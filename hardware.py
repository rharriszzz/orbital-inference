"""Break-even prices for alternative computers at the same 175 kW IT load."""

from argparse import ArgumentDefaultsHelpFormatter, ArgumentParser
from dataclasses import dataclass
from math import isfinite

from economics import Case, SITES, factor
from power import Satellite


def panel_area(panel_c):
    """Right-size a two-sided radiator for the full-load orbit of part 2."""
    sat = Satellite(solar_kw=250, panel_c=panel_c)
    if sat.rejection_wm2 <= 0:
        raise ValueError("The radiator must reject more heat than it absorbs")
    return sat.balance()["required_heat_kw"] * 1000 / sat.rejection_wm2


@dataclass(frozen=True)
class Design:
    """Price change excludes any savings from resizing the radiator."""

    speed: float = .95           # fraction of initial useful throughput
    loss: float = 0              # permanent annual loss of remaining capacity
    panel_c: float = 80          # effective radiator surface temperature
    premium: float = 100_000     # dollars per spacecraft, can be negative
    cool_share: float = 0        # fraction of heat that still needs a 60 C panel

    def __post_init__(self):
        if not all(isfinite(x) for x in vars(self).values()):
            raise ValueError("Use finite inputs")
        if self.speed <= 0 or not 0 <= self.loss <= 1:
            raise ValueError("Use positive speed and a loss fraction from 0 to 1")
        if not 0 <= self.cool_share <= 1:
            raise ValueError("Use a cool share from 0 to 1")
        panel_area(self.panel_c)

    @property
    def area(self):
        return (self.cool_share * panel_area(STANDARD.panel_c)
                + (1 - self.cool_share) * panel_area(self.panel_c))


STANDARD = Design(1, .03, 60, 0)
SELECTIVE = Design(.99, .01, 60, 50_000)


@dataclass(frozen=True)
class Study:
    standard_loss: float = STANDARD.loss
    per_m2: float = 2_000        # marginal installed cost including launch

    def __post_init__(self):
        if not 0 <= self.standard_loss <= 1:
            raise ValueError("Use a standard loss fraction from 0 to 1")
        if not isfinite(self.per_m2) or self.per_m2 < 0:
            raise ValueError("Use nonnegative finite savings per square metre")

    @property
    def cost(self):
        """Full baseline present cost, already including the 60 C radiator."""
        case = Case()
        return (case.computer + case.build + case.mass * case.launch
                + case.orbital_ops * factor(case.years, case.rate))

    def hours(self, design):
        case = Case()
        annual = 8760 * case.gpus * case.utilization * design.speed
        return annual * factor(case.years, case.rate, 1 - design.loss)

    def savings(self, design):
        return self.per_m2 * (STANDARD.area - design.area)

    def rate(self, design):
        if design.premium < -Case().computer:
            raise ValueError("The computer cannot have a negative price")
        saved = self.savings(design)
        case = Case()
        if saved > case.build + case.mass * case.launch:
            raise ValueError("Savings exceed all non-computer construction and launch costs")
        return (self.cost + design.premium - saved) / self.hours(design)

    def alternatives(self):
        site = SITES["reference"]
        return {
            "Standard in orbit": Case(loss=self.standard_loss).evaluate(site)["space"],
            "Selective protection": self.rate(SELECTIVE),
            "Earth, 175 kW": Case(ground_capacity_kw=175).evaluate(site)["ground"],
            "Earth, 250 kW": Case(ground_capacity_kw=250).evaluate(site)["ground"],
        }

    def limits(self, design, target_rate):
        """Solve equal unit cost for premium, speed and maximum annual loss."""
        rate = self.rate(design)
        premium = target_rate * self.hours(design) - self.cost + self.savings(design)
        speed = design.speed * rate / target_rate
        # More attrition always raises the cost of a useful hour. A complete
        # loss after the first year still leaves year one's output.
        case = Case()
        minimum_factor = factor(case.years, case.rate, 1 - design.loss) * rate / target_rate
        if minimum_factor > factor(case.years, case.rate) + 1e-12:
            loss = None
        elif minimum_factor <= 1 / (1 + case.rate):
            loss = 1.
        else:
            lo, hi = 0., 1.
            for _ in range(52):
                mid = (lo + hi) / 2
                if factor(case.years, case.rate, 1 - mid) >= minimum_factor:
                    lo = mid
                else:
                    hi = mid
            loss = lo
        return dict(premium=premium, speed=speed, loss=loss)


def main():
    parser = ArgumentParser(description=__doc__, formatter_class=ArgumentDefaultsHelpFormatter)
    defaults = Design()
    study = Study()
    for key, default, description in (
        ("speed", defaults.speed, "initial useful throughput relative to standard"),
        ("loss", defaults.loss, "fraction of remaining output lost each year"),
        ("panel-c", defaults.panel_c, "effective panel temperature in Celsius"),
        ("premium", defaults.premium, "extra dollars per computer before cooling savings"),
        ("cool-share", defaults.cool_share, "fraction of heat kept on a separate 60 C panel"),
        ("standard-loss", study.standard_loss, "annual permanent loss on standard hardware"),
        ("per-m2", study.per_m2, "dollars saved per square metre removed, including launch"),
    ):
        parser.add_argument("--" + key, type=float, default=default, help=description)
    args = parser.parse_args()
    try:
        candidate = Design(args.speed, args.loss, args.panel_c, args.premium, args.cool_share)
        study = Study(args.standard_loss, args.per_m2)
        rate = study.rate(candidate)
    except ValueError as error:
        parser.error(str(error))
    print(f"Standard orbital cost ${study.cost:,.0f} in present dollars")
    print(f"Radiator footprint {STANDARD.area:.2f} to "
          f"{candidate.area:.2f} m², savings ${study.savings(candidate):,.0f}")
    print(f"Candidate cost per equivalent GPU-hour ${rate:.5f}")
    print("Alternative             $/hour     Max premium    Min speed   Max annual loss")
    for label, target in study.alternatives().items():
        caps = study.limits(candidate, target)
        loss = "unreachable" if caps["loss"] is None else f"{caps['loss']:.3%}"
        print(f"{label:22} {target:8.5f} {caps['premium']:15,.0f}"
              f" {caps['speed']:12.2%} {loss:>17}")
    print("Vary one input at a time. A negative premium requires a price cut.")
    print("Unreachable means even zero permanent loss costs more at this price and speed.")


if __name__ == "__main__":
    main()
