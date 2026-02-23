import json
import logging
import queue
import time

logger = logging.getLogger("jarvis.command_listener")


class CommandListener:


    def __init__(self, config: dict):

        ww_config = config.get("wake_word", {})

        self.model_path = ww_config.get("vosk_model_path", "models/vosk-model-small-en-us-0.15")


        try:

            from vosk import Model

            logger.info("Loading Command Listener Vosk Model...")

            self.model = Model(self.model_path)

        except Exception as e:

            logger.error(f"Failed to load Vosk model for CommandListener: {e}")

            self.model = None




    def listen_for_command(self, timeout_seconds=7) -> str:

        if not self.model:

            return ""


        import sounddevice as sd

        from vosk import KaldiRecognizer

        recognizer = KaldiRecognizer(self.model, 16000)

        audio_queue = queue.Queue()


        def audio_callback(indata, frames, time_info, status):

            if status:

                logger.debug(f"Command Audio status: {status}")

            audio_queue.put(bytes(indata))


        start_time = time.time()

        logger.info(f"Listening for command (timeout={timeout_seconds}s)...")


        detected_text = ""


        try:

            with sd.RawInputStream(
                samplerate=16000,
                blocksize=8000,
                dtype="int16",
                channels=1,
                callback=audio_callback,
            ):

                while time.time() - start_time < timeout_seconds:

                    try:

                        data = audio_queue.get(timeout=0.5)

                    except queue.Empty:

                        continue


                    if recognizer.AcceptWaveform(data):

                        result = json.loads(recognizer.Result())

                        text = result.get("text", "").strip()

                        if text:

                            detected_text = text

                            break

                    else:

                        partial = json.loads(recognizer.PartialResult())

                        partial_text = partial.get("partial", "").strip()

                        if partial_text:

                            start_time = time.time()


        except Exception as e:

            logger.error(f"Command listener error: {e}")


        if not detected_text:

            final = json.loads(recognizer.FinalResult())

            detected_text = final.get("text", "").strip()


        logger.info(f"Command heard: '{detected_text}'")

        return detected_text
