"""One 175 kW orbital inference system versus equal work on Earth.

Run with Python 3.8 or newer, no dependencies. Amounts are constant US dollars.
See METHODS.md for assumptions, omissions and sources.
"""

from argparse import ArgumentDefaultsHelpFormatter, ArgumentParser
from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Site:
    facility_per_mw: float
    electricity_per_kwh: float
    pue: float
    operations_per_mw_year: float


SITES = {
    "cheap": Site(8e6, .045, 1.10, 100_000),
    "reference": Site(11.3e6, .07, 1.15, 200_000),
    "constrained": Site(15e6, .14, 1.30, 300_000),
}


def factor(years, rate, retention=1.0):
    """Present value of a year-end stream starting at 1 in year one."""
    return sum(retention**t / (1 + rate)**(t + 1) for t in range(years))


@dataclass(frozen=True)
class Case:
    launch: float = 200               # delivered dollars per kg
    mass: float = 3325                # kg including the computer
    build: float = 1_050_000          # dollars excluding the computer and launch
    computer: float = 4_375_000       # installed compute cost on each side
    premium: float = 0                # extra flight hardware cost for the computer
    years: int = 5
    ground_years: int = 5
    loss: float = 0                   # permanent output loss at each year end
    utilization: float = .8           # billed share of surviving orbital capacity
    ground_utilization: float = .8
    price: float = 3.50               # net per billed equivalent GPU-hour in year one
    decline: float = 0                # annual decline in the realized selling price
    rate: float = .10
    mw: float = .175
    gpus: int = 72
    orbital_ops: float = 35_000       # fixed dollars per spacecraft-year
    ground_capacity_kw: Optional[float] = None  # construction only, defaults to average IT load

    def evaluate(self, site):
        a = factor(self.years, self.rate)
        h = 8760 * self.gpus
        capacity = self.mw if self.ground_capacity_kw is None else self.ground_capacity_kw / 1000
        if capacity < self.mw:
            raise ValueError("Ground capacity must cover the average IT load")
        ground_annual = (
            self.computer / factor(self.ground_years, self.rate)
            + capacity * site.facility_per_mw / factor(15, self.rate)
            + self.mw * (site.operations_per_mw_year
                         + 8_760_000 * site.pue * site.electricity_per_kwh)
        )
        ground = ground_annual / (h * self.ground_utilization)
        first_hours = h * self.utilization
        hours = first_hours * factor(self.years, self.rate, 1 - self.loss)
        priced_hours = first_hours * factor(
            self.years, self.rate, (1 - self.loss) * (1 - self.decline))
        fixed = self.computer + self.premium + self.orbital_ops * a
        delivery = self.mass * self.launch
        total = fixed + self.build + delivery
        extra = total - ground * hours
        return dict(
            ground=ground,
            space=total / hours,
            build_limit=ground * hours - fixed - delivery,
            launch_limit=(ground * hours - fixed - self.build) / self.mass,
            flat_price_gap=extra / hours,
            # Charge the ground cost in every year plus a one-year premium.
            early_premium=max(0., extra * (1 + self.rate) / first_hours),
            first_price=total / priced_hours,
            net_present_value=self.price * priced_hours - total,
        )


def main():
    parser = ArgumentParser(description=__doc__, formatter_class=ArgumentDefaultsHelpFormatter)
    defaults = Case()
    parser.add_argument("--ground-capacity-kw", type=float, default=defaults.mw * 1000,
                        help="reserved ground IT capacity in kW for construction")
    options = {
        "launch": "dollars per kg delivered to orbit",
        "mass": "total launch mass in kg",
        "build": "spacecraft dollars excluding computer and launch",
        "computer": "installed computer cost in dollars on each side",
        "premium": "additional dollars to fly the computer",
        "years": "service life in orbit",
        "ground_years": "ground computer service life in years",
        "loss": "fraction of remaining output lost at each year end",
        "utilization": "fraction of surviving orbital hours sold",
        "ground_utilization": "fraction of ground hours sold",
        "price": "net dollars per billed orbital hour in year one",
        "decline": "fractional price decrease each year",
        "rate": "real annual discount rate as a fraction",
        "orbital_ops": "fixed orbital operating expense in dollars per year",
    }
    for name, description in options.items():
        parser.add_argument("--" + name.replace("_", "-"), default=getattr(defaults, name),
                            type=int if name.endswith("years") else float,
                            help=description)
    args = vars(parser.parse_args())
    if args["ground_capacity_kw"] < defaults.mw * 1000:
        parser.error("ground capacity must cover the average IT load")
    for key, value in args.items():
        if not 0 <= value < float("inf"):
            parser.error(f"{key} must be nonnegative and finite")
        if key in ("loss", "decline", "utilization", "ground_utilization") and value > 1:
            parser.error(f"{key} is a fraction from 0 to 1")
        if key in ("years", "ground_years", "mass", "utilization", "ground_utilization") and not value:
            parser.error(f"{key} must be positive")
    case = Case(**args)
    print(f"175 kW mean load, {case.ground_capacity_kw:g} kW ground capacity. "
          "Rates in dollars per equivalent GPU-hour.")
    print("Ground site     Ground    Orbit    Max build   Max $/kg    Extra in year 1")
    for name, site in SITES.items():
        result = case.evaluate(site)
        print(f"{name:14} {result['ground']:7.3f} {result['space']:8.3f}"
              f" {result['build_limit']:12,.0f} {result['launch_limit']:10.1f}"
              f" {result['early_premium']:17.3f}")
    print("Each maximum holds the other inputs fixed. Negative means parity fails even at zero.")
    print(f"Break-even year-one rate with {case.decline:.1%} annual price decline"
          f" = {result['first_price']:.3f}")
    print(f"Orbital net present value at {case.price:.2f} in year one"
          f" = {result['net_present_value']:,.0f}")


if __name__ == "__main__":
    main()
