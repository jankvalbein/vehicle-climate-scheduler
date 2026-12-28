"""Runtime safety inhibition; not evidence of safe parking."""
from dataclasses import dataclass

@dataclass
class SafetyControl:
    """A new runtime starts inhibited until a valid stored preference is loaded."""
    inhibited: bool = True
    generation: int = 0

    def set_inhibited(self, inhibited: bool):
        if type(inhibited) is not bool:
            raise ValueError("Expected a boolean inhibit state")
        if self.inhibited != inhibited:
            self.inhibited = inhibited
            self.generation += 1

    def permits(self, generation=None):
        return not self.inhibited and (generation is None or generation == self.generation)


def guard_permits(hass, entity_id):
    """An optional external restriction; missing configured state fails closed."""
    if not entity_id:
        return True
    if not isinstance(entity_id, str) or not entity_id.startswith("binary_sensor."):
        return False
    state = hass.states.get(entity_id)
    return state is not None and state.state == "off"
