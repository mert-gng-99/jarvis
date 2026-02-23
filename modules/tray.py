import logging
import threading

logger = logging.getLogger("jarvis.tray")



class TrayIcon:


    def __init__(self, on_activate: callable = None, on_quit: callable = None):

        self.on_activate = on_activate

        self.on_quit = on_quit

        self._icon = None

        self._thread = None

        logger.info("TrayIcon initialized.")




    def _create_icon_image(self):

        from PIL import Image, ImageDraw, ImageFont


        size = 64

        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))

        draw = ImageDraw.Draw(img)


        draw.ellipse([2, 2, size - 2, size - 2], fill=(20, 30, 50, 255))


        draw.ellipse([8, 8, size - 8, size - 8], fill=(30, 60, 120, 255))


        draw.ellipse([18, 18, size - 18, size - 18], fill=(0, 150, 255, 255))


        try:

            font = ImageFont.truetype("arial.ttf", 22)

        except OSError:

            font = ImageFont.load_default()


        text = "J"

        bbox = draw.textbbox((0, 0), text, font=font)

        text_w = bbox[2] - bbox[0]

        text_h = bbox[3] - bbox[1]

        text_x = (size - text_w) // 2

        text_y = (size - text_h) // 2 - 2

        draw.text((text_x, text_y), text, fill=(255, 255, 255, 255), font=font)


        return img




    def start(self):

        import pystray

        image = self._create_icon_image()


        menu = pystray.Menu(
            pystray.MenuItem("🤖 JARVIS Assistant", None, enabled=False),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("⚡ Activate Now", self._on_activate_clicked),
            pystray.MenuItem("❌ Quit", self._on_quit_clicked),
        )


        self._icon = pystray.Icon(
            name="JARVIS",
            icon=image,
            title="JARVIS Assistant — Listening...",
            menu=menu,
        )


        self._thread = threading.Thread(target=self._icon.run, daemon=True)

        self._thread.start()

        logger.info("System tray icon started.")




    def _on_activate_clicked(self, icon, item):

        logger.info("Manual activation triggered from tray.")

        if self.on_activate:

            threading.Thread(target=self.on_activate, daemon=True).start()




    def _on_quit_clicked(self, icon, item):

        logger.info("Quit requested from tray.")

        if self._icon:

            self._icon.stop()

        if self.on_quit:

            self.on_quit()




    def update_title(self, title: str):

        if self._icon:

            self._icon.title = title




    def stop(self):

        if self._icon:

            try:

                self._icon.stop()

            except Exception:

                pass

        logger.info("System tray icon stopped.")




    def cleanup(self):

        self.stop()

        logger.info("TrayIcon cleaned up.")
