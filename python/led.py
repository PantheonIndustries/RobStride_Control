"""GPIO Zero LED controls using PWM brightness and RGB color."""

from typing import Optional, Tuple, Union

from gpiozero import PWMLED
from gpiozero import RGBLED as _GZRGBLED

Color = Tuple[float, float, float]

COLORS = {
    "off": (0.0, 0.0, 0.0),
    "white": (1.0, 1.0, 1.0),
    "red": (1.0, 0.0, 0.0),
    "green": (0.0, 1.0, 0.0),
    "blue": (0.0, 0.0, 1.0),
    "yellow": (1.0, 1.0, 0.0),
    "cyan": (0.0, 1.0, 1.0),
    "magenta": (1.0, 0.0, 1.0),
    "orange": (1.0, 0.5, 0.0),
}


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


class RGBLED:
    """Control a 3-pin RGB LED with software PWM on each channel.

    Color channels range from 0.0 (off) to 1.0 (full). Use a separate
    current-limiting resistor on each color leg. Pass ``active_high=False``
    for a common-anode LED.

    Example::

        with RGBLED(17, 27, 22) as led:
            led.set_color("orange")
            led.set_rgb(255, 0, 128)
    """

    def __init__(
        self,
        red_pin: Union[int, str],
        green_pin: Union[int, str],
        blue_pin: Union[int, str],
        *,
        active_high: bool = True,
        initial_color: Color = (0.0, 0.0, 0.0),
    ) -> None:
        self._validate_color(initial_color)
        self._device = _GZRGBLED(
            red_pin,
            green_pin,
            blue_pin,
            active_high=active_high,
            initial_value=initial_color,
            pwm=True,
        )

    @staticmethod
    def _validate_color(color: Color) -> None:
        if len(color) != 3 or not all(0.0 <= c <= 1.0 for c in color):
            raise ValueError("color must be three values between 0.0 and 1.0")

    @staticmethod
    def _resolve_color(color: Union[str, Color]) -> Color:
        if isinstance(color, str):
            try:
                return COLORS[color.lower()]
            except KeyError:
                raise ValueError(f"unknown color {color!r}") from None
        r, g, b = color
        return (r, g, b)

    @property
    def color(self) -> Color:
        """Current (r, g, b) color, each from 0.0 to 1.0."""
        r, g, b = self._device.value
        return (r, g, b)

    @color.setter
    def color(self, value: Color) -> None:
        self._validate_color(value)
        self._device.value = tuple(value)

    @property
    def is_lit(self) -> bool:
        """Whether any color channel is emitting light."""
        return self._device.is_lit

    def set_color(self, color: Union[str, Color]) -> None:
        """Set a color by name ("red") or as an (r, g, b) tuple of 0.0-1.0."""
        self.color = self._resolve_color(color)

    def set_rgb(self, r: int, g: int, b: int) -> None:
        """Set color from 0-255 channel values."""
        for c in (r, g, b):
            if not 0 <= c <= 255:
                raise ValueError("RGB values must be between 0 and 255")
        self.color = (r / 255, g / 255, b / 255)

    def set_hex(self, hex_color: str) -> None:
        """Set color from a hex string such as "#FF8800"."""
        h = hex_color.lstrip("#")
        if len(h) != 6:
            raise ValueError("hex color must look like #RRGGBB")
        self.set_rgb(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

    def set_brightness(self, brightness: float, color: Union[str, Color] = "white") -> None:
        """Show a color scaled by brightness, from 0.0 (off) to 1.0 (full)."""
        if not 0.0 <= brightness <= 1.0:
            raise ValueError("brightness must be between 0.0 and 1.0")
        r, g, b = self._resolve_color(color)
        self._validate_color((r, g, b))
        self.color = (r * brightness, g * brightness, b * brightness)

    def on(self) -> None:
        """Turn all channels on (white)."""
        self._device.on()

    def off(self) -> None:
        """Turn the LED off."""
        self._device.off()

    def toggle(self) -> None:
        """Invert each color channel."""
        self._device.toggle()

    def blink(
        self,
        on_time: float = 1.0,
        off_time: float = 1.0,
        *,
        on_color: Union[str, Color] = "white",
        off_color: Union[str, Color] = "off",
        fade_in_time: float = 0.0,
        fade_out_time: float = 0.0,
        n: Optional[int] = None,
        background: bool = True,
    ) -> None:
        """Blink between two colors, optionally fading at each transition."""
        self._device.blink(
            on_time=on_time,
            off_time=off_time,
            fade_in_time=fade_in_time,
            fade_out_time=fade_out_time,
            on_color=self._resolve_color(on_color),
            off_color=self._resolve_color(off_color),
            n=n,
            background=background,
        )

    def pulse(
        self,
        fade_in_time: float = 1.0,
        fade_out_time: float = 1.0,
        *,
        on_color: Union[str, Color] = "white",
        off_color: Union[str, Color] = "off",
        n: Optional[int] = None,
        background: bool = True,
    ) -> None:
        """Fade between two colors repeatedly."""
        self._device.pulse(
            fade_in_time=fade_in_time,
            fade_out_time=fade_out_time,
            on_color=self._resolve_color(on_color),
            off_color=self._resolve_color(off_color),
            n=n,
            background=background,
        )

    def close(self) -> None:
        """Release the GPIO pins."""
        self._device.close()

    def __enter__(self) -> "RGBLED":
        return self

    def __exit__(self, exc_type: object, exc_value: object, traceback: object) -> None:
        self.close()