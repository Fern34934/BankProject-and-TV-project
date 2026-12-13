class Television:
    """TV model with power, mute, channel, and volume"""

    MIN_VOLUME = 0
    MAX_VOLUME = 10
    MIN_CHANNEL = 0
    MAX_CHANNEL = 3

    def __init__(self) -> None:
        """Set default TV values"""
        self.__status = False
        self.__muted = False
        self.__volume = Television.MIN_VOLUME
        self.__channel = Television.MIN_CHANNEL

    def power(self) -> None:
        """Turn TV on or off"""
        self.__status = not self.__status

    def mute(self) -> None:
        """Mute or unmute TV"""
        if self.__status:
            self.__muted = not self.__muted

    def channel_up(self) -> None:
        """Go up one channel"""
        if self.__status:
            if self.__channel < Television.MAX_CHANNEL:
                self.__channel += 1
            else:
                self.__channel = Television.MIN_CHANNEL

    def channel_down(self) -> None:
        """Go down one channel"""
        if self.__status:
            if self.__channel > Television.MIN_CHANNEL:
                self.__channel -= 1
            else:
                self.__channel = Television.MAX_CHANNEL

    def set_channel(self, channel: int) -> None:
        """Set channel directly"""
        if self.__status:
            if channel >= Television.MIN_CHANNEL and channel <= Television.MAX_CHANNEL:
                self.__channel = channel

    def volume_up(self) -> None:
        """Turn volume up by 1"""
        if self.__status:
            self.__muted = False
            if self.__volume < Television.MAX_VOLUME:
                self.__volume += 1

    def volume_down(self) -> None:
        """Turn volume down by 1"""
        if self.__status:
            self.__muted = False
            if self.__volume > Television.MIN_VOLUME:
                self.__volume -= 1

    def set_volume(self, volume: int) -> None:
        """Set volume directly"""
        if self.__status:
            if volume >= Television.MIN_VOLUME and volume <= Television.MAX_VOLUME:
                self.__muted = False
                self.__volume = volume

    def get_status(self) -> bool:
        """Return power state"""
        return self.__status

    def get_channel(self) -> int:
        """Return current channel"""
        return self.__channel

    def get_volume(self) -> int:
        """Return current volume"""
        return self.__volume

    def get_muted(self) -> bool:
        """Return mute state"""
        return self.__muted

    def __str__(self) -> str:
        """Return TV state as text"""
        if self.__muted:
            displayed_volume = 0
        else:
            displayed_volume = self.__volume

        return f"Power = {self.__status}, Channel = {self.__channel}, Volume = {displayed_volume}"