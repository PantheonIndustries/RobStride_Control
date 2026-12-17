from python.ik import Leg


class Legs:
    """Defines a set of four legs and provides locomotion methods for them."""
    def __init__(self, front_right: Leg, back_right: Leg, back_left: Leg, front_left: Leg):
        self.front_right: Leg = front_right
        self.back_right: Leg = back_right
        self.back_left: Leg = back_left
        self.front_left: Leg = front_left

    #TODO: Create some sort of keyframe system to move the legs between certain positions.