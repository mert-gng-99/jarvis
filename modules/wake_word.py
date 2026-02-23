import json
import logging
import threading
import queue

logger = logging.getLogger("jarvis.wake_word")



class WakeWordDetector:


    def __init__(self, config: dict, on_wake_word_detected: callable):

        ww_config = config.get("wake_word", {})

        self.wake_phrase = ww_config.get("phrase", "wake up daddy's home").lower()

        self.model_path = ww_config.get("vosk_model_path", "models/vosk-model-small-en-us-0.15")

        self.sensitivity = ww_config.get("sensitivity", 0.6)

        self.callback = on_wake_word_detected

        self._running = False

        self._thread = None

        self._stop_event = threading.Event()


        logger.info(f"WakeWordDetector initialized. Phrase: '{self.wake_phrase}'")




    def start(self):

        if self._running:

            logger.warning("Wake word detector is already running.")

            return


        self._stop_event.clear()

        self._running = True

        self._thread = threading.Thread(target=self._listen_loop, daemon=True)

        self._thread.start()

        logger.info("Wake word detection started.")




    def stop(self, wait=True):

        self._stop_event.set()

        self._running = False

        if wait and self._thread and self._thread.is_alive():

            if threading.current_thread() != self._thread:

                self._thread.join(timeout=3)

        logger.info("Wake word detection stopped.")




    def _listen_loop(self):

        try:

            import sounddevice as sd

            from vosk import Model, KaldiRecognizer


            logger.info(f"Loading Vosk model from: {self.model_path}")

            model = Model(self.model_path)

            recognizer = KaldiRecognizer(model, 16000)


            audio_queue = queue.Queue()


            def audio_callback(indata, frames, time_info, status):

                if status:

                    logger.debug(f"Audio status: {status}")

                audio_queue.put(bytes(indata))


            with sd.RawInputStream(
                samplerate=16000,
                blocksize=8000,
                dtype="int16",
                channels=1,
                callback=audio_callback,
            ):

                logger.info("Microphone stream active. Listening for wake word...")


                recent_text = ""


                while not self._stop_event.is_set():

                    try:

                        data = audio_queue.get(timeout=0.5)

                    except queue.Empty:

                        continue


                    if recognizer.AcceptWaveform(data):

                        result = json.loads(recognizer.Result())

                        text = result.get("text", "").lower()

                        if text:

                            logger.debug(f"Recognized: '{text}'")

                            recent_text = text

                            if self._check_wake_phrase(recent_text):

                                logger.info(">>> WAKE WORD DETECTED! <<<")

                                self.callback()

                                recent_text = ""

                    else:

                        partial = json.loads(recognizer.PartialResult())

                        partial_text = partial.get("partial", "").lower()

                        if partial_text:

                            combined = f"{recent_text} {partial_text}".strip()

                            if self._check_wake_phrase(combined):

                                logger.info(">>> WAKE WORD DETECTED (partial)! <<<")

                                self.callback()

                                recent_text = ""

                                recognizer = KaldiRecognizer(model, 16000)


        except Exception as e:

            logger.error(f"Wake word listener error: {e}", exc_info=True)

            self._running = False




    def _check_wake_phrase(self, text: str) -> bool:

        text = " ".join(text.lower().split())

        phrase = " ".join(self.wake_phrase.lower().split())


        if phrase in text:

            return True


        phrase_words = phrase.split()

        text_words = text.split()

        if len(phrase_words) == 0:

            return False


        matches = sum(1 for w in phrase_words if w in text_words)

        ratio = matches / len(phrase_words)


        if ratio >= self.sensitivity:

            logger.debug(f"Fuzzy match ratio: {ratio:.2f} (threshold: {self.sensitivity})")

            return True


        return False




    def cleanup(self):

        self.stop()

        logger.info("WakeWordDetector cleaned up.")
