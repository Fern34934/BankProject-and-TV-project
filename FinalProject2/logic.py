from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QMainWindow
from gui import Ui_MainWindow
from television import Television


class Logic(QMainWindow, Ui_MainWindow):
    """GUI controller for the TV remote"""

    def __init__(self) -> None:
        """Set up window and connect controls"""
        super().__init__()
        self.setupUi(self)
        self.setFixedSize(self.size())

        self.__tv = Television()

        # connect remote buttons
        self.button_power.clicked.connect(self.toggle_power)
        self.button_mute.clicked.connect(self.toggle_mute)
        self.button_ch_up.clicked.connect(self.channel_up)
        self.button_ch_down.clicked.connect(self.channel_down)
        self.button_vol_up.clicked.connect(self.volume_up)
        self.button_vol_down.clicked.connect(self.volume_down)

        self.slider_volume.sliderMoved.connect(self.slider_changed)

        # channel shortcut buttons
        self.button_ch_0.clicked.connect(self.jump_channel_0)
        self.button_ch_1.clicked.connect(self.jump_channel_1)
        self.button_ch_2.clicked.connect(self.jump_channel_2)
        self.button_ch_3.clicked.connect(self.jump_channel_3)

        self.update_display()

    def toggle_power(self) -> None:
        """Toggle TV power"""
        self.__tv.power()
        self.update_display()

    def toggle_mute(self) -> None:
        """Toggle TV mute"""
        self.__tv.mute()
        self.update_display()

    def channel_up(self) -> None:
        """Next channel"""
        self.__tv.channel_up()
        self.update_display()

    def channel_down(self) -> None:
        """Previous channel"""
        self.__tv.channel_down()
        self.update_display()

    def jump_channel(self, channel: int) -> None:
        """Go to a specific channel"""
        self.__tv.set_channel(channel)
        self.update_display()

    def jump_channel_0(self) -> None:
        """Go to channel 0"""
        self.jump_channel(0)

    def jump_channel_1(self) -> None:
        """Go to channel 1"""
        self.jump_channel(1)

    def jump_channel_2(self) -> None:
        """Go to channel 2"""
        self.jump_channel(2)

    def jump_channel_3(self) -> None:
        """Go to channel 3"""
        self.jump_channel(3)

    def volume_up(self) -> None:
        """Volume up"""
        self.__tv.volume_up()
        self.update_display()

    def volume_down(self) -> None:
        """Volume down"""
        self.__tv.volume_down()
        self.update_display()

    def slider_changed(self, value: int) -> None:
        """Update volume from slider"""
        self.__tv.set_volume(value)
        volume = self.__tv.get_volume()
        self.label_volume.setText(f"Volume: {volume}")
        self.progress_volume.setValue(volume)

    def update_display(self) -> None:
        """Update screen and controls"""
        if not self.__tv.get_status():
            # disable volume controls while TV is off
            self.label_screen.clear()
            self.label_screen.setStyleSheet("background-color: black; color: white;")
            self.label_channel.setText("TV Off")
            self.label_status.clear()
            self.label_volume.setText("Volume: 0")
            self.slider_volume.setValue(0)
            self.slider_volume.setEnabled(False)
            self.progress_volume.setValue(0)
            self.progress_volume.setEnabled(False)
            self.button_vol_up.setEnabled(False)
            self.button_vol_down.setEnabled(False)
            return

        channel = self.__tv.get_channel()
        self.label_channel.setText(f"Channel: {channel}")
        self.load_channel_image(channel)

        if self.__tv.get_muted():
            self.label_volume.setText("Volume: 0")
            self.slider_volume.setValue(0)
            self.slider_volume.setEnabled(False)
            self.progress_volume.setValue(0)
            self.progress_volume.setEnabled(False)
            self.button_vol_up.setEnabled(True)
            self.button_vol_down.setEnabled(True)
            self.label_status.setStyleSheet("color: red;")
            self.label_status.setText("Muted")
        else:
            volume = self.__tv.get_volume()
            self.label_volume.setText(f"Volume: {volume}")
            self.slider_volume.setEnabled(True)
            self.slider_volume.setValue(volume)
            self.progress_volume.setEnabled(True)
            self.progress_volume.setValue(volume)
            self.button_vol_up.setEnabled(True)
            self.button_vol_down.setEnabled(True)
            self.label_status.clear()

    def load_channel_image(self, channel: int) -> None:
        """Show image for current channel"""
        image_file = f"channel{channel}.png"
        try:
            pixmap = QPixmap(image_file)
            if pixmap.isNull():
                self.label_screen.clear()
                self.label_screen.setText(f"Image missing: {image_file}")
                return
            self.label_screen.setPixmap(pixmap)
        except Exception:
            self.label_screen.clear()
            self.label_screen.setText(f"Error loading: {image_file}")