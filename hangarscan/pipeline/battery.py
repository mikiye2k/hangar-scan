"""Battery state of charge for battery-powered devices (rule 3).

Linear model from the datasheet figures: a device in a given mode drains its
full battery in `life_h` hours, and charges from empty to full in `charge_h`
hours. The pipeline uses the same model to decide when the rover must go back
to its dock and charge before the next station.
"""


class Battery:
    def __init__(self, name, life_h, charge_h, idle_life_h=None, soc=1.0):
        self.name = name
        self.rate = {"active": 1.0 / (life_h * 3600.0),
                     "idle": 1.0 / ((idle_life_h or life_h) * 3600.0)}
        self.charge_rate = 1.0 / (charge_h * 3600.0)
        self.soc = soc
        self.log = []  # (t, soc, event)

    def drain(self, t_end, seconds, mode="active", event=None):
        self.soc = max(0.0, self.soc - seconds * self.rate[mode])
        self.log.append((round(t_end, 1), round(self.soc, 4), event or mode))
        if self.soc <= 0.0:
            raise RuntimeError(f"{self.name}: battery empty at t={t_end:.0f} s")

    def need(self, seconds, mode="active"):
        return seconds * self.rate[mode]

    def time_to_full(self):
        return (1.0 - self.soc) / self.charge_rate

    def charge_full(self, t_end):
        self.soc = 1.0
        self.log.append((round(t_end, 1), 1.0, "charged"))

    def as_list(self):
        return [{"t": t, "soc": s, "event": e} for t, s, e in self.log]
