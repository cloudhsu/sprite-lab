"""Declared pixel-center transforms; no returned-bbox or landmark fitting."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Viewport:
    origin: tuple[float, float]
    side: float

    def native_to_canonical(self, point, native_side):
        if native_side <= 0:
            raise ValueError("Positive native side required")
        return [self.origin[i] + (point[i] + 0.5) * self.side / native_side - 0.5 for i in range(2)]

    def canonical_to_native(self, point, native_side):
        if native_side <= 0:
            raise ValueError("Positive native side required")
        return [(point[i] - self.origin[i] + 0.5) * native_side / self.side - 0.5 for i in range(2)]

    def radius_to_canonical(self, radius, native_side):
        if radius < 0 or native_side <= 0:
            raise ValueError("Nonnegative radius and positive native side required")
        return radius * self.side / native_side
