"""GPIO Zero LED controls using PWM brightness."""

from typing import Optional, Union

from gpiozero import PWMLED


class LED:
    """Control an LED connected to a GPIO pin with software PWM.

    Brightness values range from 0.0 (off) to 1.0 (full brightness). Wire
    the LED with a current-limiting resistor.

    Example::

        with LED(17) as led:
            led.set_brightness(0.5)
    """

    def __init__(
        self,
        pin: Union[int, str],
        *,
        active_high: bool = True,
        frequency: int = 100,
        initial_brightness: float = 0.0,
    ) -> None:
        self._validate_brightness(initial_brightness)
        self._device = PWMLED(
            pin,
            active_high=active_high,
            initial_value=initial_brightness,
            frequency=frequency,
        )

    @staticmethod
    def _validate_brightness(value: float) -> None:
        if not 0.0 <= value <= 1.0:
            raise ValueError("brightness must be between 0.0 and 1.0")

    @property
    def brightness(self) -> float:
        """Current brightness, from 0.0 (off) to 1.0 (full)."""
        return self._device.value

    @brightness.setter
    def brightness(self, value: float) -> None:
        self._validate_brightness(value)
        self._device.value = value

    @property
    def is_lit(self) -> bool:
        """Whether the LED is currently emitting light."""
        return self._device.is_lit

    def set_brightness(self, value: float) -> None:
        """Set brightness from 0.0 (off) to 1.0 (full)."""
        self.brightness = value

    def on(self) -> None:
        """Turn the LED on at full brightness."""
        self._device.on()

    def off(self) -> None:
        """Turn the LED off."""
        self._device.off()

    def toggle(self) -> None:
        """Switch between off and full brightness."""
        self._device.toggle()

    def blink(
        self,
        on_time: float = 1.0,
        off_time: float = 1.0,
        *,
        fade_in_time: float = 0.0,
        fade_out_time: float = 0.0,
        n: Optional[int] = None,
        background: bool = True,
    ) -> None:
        """Blink repeatedly, optionally fading at each transition."""
        self._device.blink(
            on_time=on_time,
            off_time=off_time,
            fade_in_time=fade_in_time,
            fade_out_time=fade_out_time,
            n=n,
            background=background,
        )

    def pulse(
        self,
        fade_in_time: float = 1.0,
        fade_out_time: float = 1.0,
        *,
        n: Optional[int] = None,
        background: bool = True,
    ) -> None:
        """Fade brightness in and out repeatedly."""
        self._device.pulse(
            fade_in_time=fade_in_time,
            fade_out_time=fade_out_time,
            n=n,
            background=background,
        )

    def close(self) -> None:
        """Release the GPIO pin."""
        self._device.close()

    def __enter__(self) -> "LED":
        return self

    def __exit__(self, exc_type: object, exc_value: object, traceback: object) -> None:
        self.close()