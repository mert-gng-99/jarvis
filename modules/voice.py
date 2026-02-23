import asyncio
import os
import tempfile
import logging
import threading

logger = logging.getLogger("jarvis.voice")



class VoiceEngine:


    def __init__(self, config: dict):

        self.config = config.get("tts", {})

        self.engine_type = self.config.get("engine", "piper")


        self.piper_model = self.config.get("piper_model", "models/jarvis-medium.onnx")

        self.piper_config = self.config.get("piper_config", "models/jarvis-medium.onnx.json")


        self.voice = self.config.get("voice", "en-US-GuyNeural")

        self.rate = self.config.get("rate", "+0%")

        self.volume = self.config.get("volume", "+0%")

        self.pitch = self.config.get("pitch", "-10Hz")


        self.pyttsx3_rate = self.config.get("pyttsx3_rate", 160)

        self.pyttsx3_volume = self.config.get("pyttsx3_volume", 1.0)


        try:

            import pygame

            pygame.mixer.init()

            self._pygame_available = True

            logger.info("Pygame mixer initialized for audio playback.")

        except Exception as e:

            self._pygame_available = False

            logger.warning(f"Pygame mixer init failed: {e}")


        self._speech_lock = threading.Lock()


        logger.info(f"VoiceEngine initialized with engine='{self.engine_type}', voice='{self.voice}'")




    def speak(self, text: str):

        with self._speech_lock:

            logger.info(f"Speaking: {text}")

            try:

                if self.engine_type == "piper":

                    self._speak_piper(text)

                elif self.engine_type == "edge-tts":

                    self._speak_edge_tts(text)

                else:

                    self._speak_pyttsx3(text)

            except Exception as e:

                logger.warning(f"Primary TTS failed ({e}), trying fallback...")

                try:

                    self._speak_edge_tts(text)

                except Exception as e2:

                    logger.error(f"Fallback TTS failed: {e2}")




    def _speak_piper(self, text: str):

        try:

            from piper import PiperVoice

            import wave

            import pygame

        except ImportError as e:

            logger.error(f"Piper/pygame not installed: {e}")

            raise


        if not os.path.exists(self.piper_model) or not os.path.exists(self.piper_config):

            logger.error(f"Piper model or config not found at {self.piper_model}")

            raise FileNotFoundError("Piper model files missing. Download jarvis-medium.onnx")


        voice = PiperVoice.load(self.piper_model, config_path=self.piper_config)


        tmp_file = os.path.join(tempfile.gettempdir(), "jarvis_piper_output.wav")


        with wave.open(tmp_file, "wb") as wav_file:

            wav_file.setnchannels(1)

            wav_file.setsampwidth(2)

            wav_file.setframerate(voice.config.sample_rate)

            voice.synthesize(text, wav_file)


        if self._pygame_available:

            pygame.mixer.music.load(tmp_file)

            pygame.mixer.music.play()

            while pygame.mixer.music.get_busy():

                time.sleep(0.1)

            pygame.mixer.music.unload()

        else:

            os.startfile(tmp_file)

            time.sleep(len(text) * 0.1)


        try:

            if os.path.exists(tmp_file):

                os.remove(tmp_file)

        except OSError:

            pass




    def _speak_edge_tts(self, text: str):

        import edge_tts


        async def _generate_and_play():

            tmp_file = os.path.join(tempfile.gettempdir(), "jarvis_tts_output.mp3")

            try:

                communicate = edge_tts.Communicate(
                    text=text,
                    voice=self.voice,
                    rate=self.rate,
                    volume=self.volume,
                    pitch=self.pitch,
                )

                await communicate.save(tmp_file)


                if self._pygame_available:

                    import pygame

                    pygame.mixer.music.load(tmp_file)

                    pygame.mixer.music.play()

                    while pygame.mixer.music.get_busy():

                        await asyncio.sleep(0.1)

                    pygame.mixer.music.unload()

                else:

                    os.startfile(tmp_file)

                    import time

                    time.sleep(3)

            finally:

                try:

                    if os.path.exists(tmp_file):

                        os.remove(tmp_file)

                except OSError:

                    pass


        loop = asyncio.new_event_loop()

        try:

            loop.run_until_complete(_generate_and_play())

        finally:

            loop.close()




    def _speak_pyttsx3(self, text: str):

        import pyttsx3

        engine = pyttsx3.init()

        engine.setProperty("rate", self.pyttsx3_rate)

        engine.setProperty("volume", self.pyttsx3_volume)


        voices = engine.getProperty("voices")

        for v in voices:

            if "male" in v.name.lower() or "david" in v.name.lower():

                engine.setProperty("voice", v.id)

                break


        engine.say(text)

        engine.runAndWait()

        engine.stop()




    def cleanup(self):

        try:

            if self._pygame_available:

                import pygame

                pygame.mixer.quit()

        except Exception:

            pass

        logger.info("VoiceEngine cleaned up.")
