"""Compare independent requests, weight refreshes and synchronized updates."""

from argparse import ArgumentDefaultsHelpFormatter, ArgumentParser
from dataclasses import dataclass
from math import isfinite

from economics import Case, SITES


def positive(value):
    if not isfinite(value) or value <= 0:
        raise ValueError("Use positive finite inputs")
    return value


@dataclass(frozen=True)
class Training:
    replicas: int = 200
    billion_params: float = 70
    million_tokens: float = 4
    petaflops: float = 36

    def __post_init__(self):
        if not isinstance(self.replicas, int) or self.replicas < 2:
            raise ValueError("The ring needs at least two replicas")
        for value in (self.billion_params, self.million_tokens, self.petaflops):
            positive(value)

    @property
    def model_gb(self):
        return 2 * self.billion_params  # two bytes per parameter or gradient

    @property
    def sent_gb(self):
        return 2 * (self.replicas - 1) / self.replicas * self.model_gb

    @property
    def compute_s(self):
        # 10^9 parameters × 10^6 tokens cancels 10^15 operations per second.
        return 6 * self.billion_params * self.million_tokens / (self.replicas * self.petaflops)

    @property
    def equal_time_tbps(self):
        return self.sent_gb * 8 / 1000 / self.compute_s

    def step(self, tbps):
        """Usable outgoing rate, with simultaneous reception at the same rate."""
        send_s = self.sent_gb * 8 / (1000 * positive(tbps))
        serial = self.compute_s + send_s
        ideal = max(self.compute_s, send_s)
        return dict(send_s=send_s, serial_s=serial, ideal_s=ideal,
                    serial_fraction=self.compute_s / serial,
                    ideal_fraction=self.compute_s / ideal)

    def refresh_s(self, gbps):
        return self.model_gb * 8 / positive(gbps)


def request_mbps(requests_per_s, kilobytes):
    """One direction, decimal units, payload only."""
    return positive(requests_per_s) * positive(kilobytes) * 8 / 1000


def max_pause(ground_capacity_kw, interval_s):
    """Seconds per interval available for additional orbital stalls at parity."""
    case = Case(ground_capacity_kw=ground_capacity_kw)
    costs = case.evaluate(SITES["reference"])
    return positive(interval_s) * (1 - costs["space"] / costs["ground"])


def cost_with_pauses(pause_s, interval_s):
    """Fixed discounted cost shared by the remaining billable hours."""
    fraction = pause_s / positive(interval_s)
    if not 0 <= fraction < 1:
        raise ValueError("Pauses must leave some billable time")
    return Case().evaluate(SITES["reference"])["space"] / (1 - fraction)


def main():
    parser = ArgumentParser(description=__doc__, formatter_class=ArgumentDefaultsHelpFormatter)
    parser.add_argument("--replicas", type=int, default=200, help="one training replica per satellite")
    parser.add_argument("--billion-params", type=float, default=70, help="dense parameters in billions")
    parser.add_argument("--million-tokens", type=float, default=4, help="global tokens per step in millions")
    parser.add_argument("--petaflops", type=float, default=36, help="sustained per replica during computation")
    parser.add_argument("--tbps", type=float, nargs="+", default=[.8, 1, 10, 40],
                        help="usable outbound training rates per replica in Tb/s")
    parser.add_argument("--refresh-gbps", type=float, default=100, help="model delivery rate per receiver")
    parser.add_argument("--interval", type=float, default=600, help="seconds between refresh starts")
    parser.add_argument("--requests", type=float, default=100, help="independent requests per second")
    parser.add_argument("--input-kb", type=float, default=8, help="input kB per request")
    parser.add_argument("--output-kb", type=float, default=4, help="output kB per request")
    args = parser.parse_args()
    try:
        ring = Training(args.replicas, args.billion_params, args.million_tokens, args.petaflops)
        arrival = request_mbps(args.requests, args.input_kb)
        departure = request_mbps(args.requests, args.output_kb)
        refresh = ring.refresh_s(args.refresh_gbps)
        budget = max_pause(250, args.interval)
        steps = [(rate, ring.step(rate)) for rate in args.tbps]
    except ValueError as error:
        parser.error(str(error))
    print(f"Request payloads in Mb/s, up {arrival:g}, down {departure:g}")
    print(f"Model {ring.model_gb:g} GB, full refresh per receiver {refresh:.2f} s")
    print(f"Blocking refresh takes {refresh / args.interval:.2%} of the interval")
    if refresh < args.interval:
        print(f"At baseline costs, hourly rate after pauses = ${cost_with_pauses(refresh, args.interval):.4f}")
    else:
        print("No billable time remains between blocking refreshes.")
    print(f"With 250 kW reserved on Earth, maximum extra pause at parity {budget:.2f} s")
    print(f"Minimum time between refresh starts at parity {refresh / max_pause(250, 1):.2f} s")
    print(f"Ring sends {ring.sent_gb:g} GB per replica per step, compute {ring.compute_s:.4f} s")
    print(f"Equal compute and transfer durations at {ring.equal_time_tbps:.3f} Tb/s")
    print("Outbound Tb/s   Transfer s   Compute share, serial   With ideal overlap")
    for rate, values in steps:
        print(f"{rate:13g} {values['send_s']:12.5f}"
              f" {values['serial_fraction']:23.2%} {values['ideal_fraction']:20.2%}")


if __name__ == "__main__":
    main()
