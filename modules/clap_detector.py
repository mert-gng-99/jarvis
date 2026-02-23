import logging
import threading
import time
import os

logger = logging.getLogger("jarvis.clap_detector")


class ClapDetector:


    def __init__(self, config: dict, on_clap_detected: callable):

        clap_config = config.get("clap_detection", {})

        self.enabled = clap_config.get("enabled", True)


        self.inputDevice = clap_config.get("inputDevice", "fifine")

        self.thresholdBias = clap_config.get("thresholdBias", 500)

        self.lowcut = clap_config.get("lowcut", 50)

        self.highcut = clap_config.get("highcut", 5000)


        self.callback = on_clap_detected

        self._running = False

        self._thread = None

        self._stop_event = threading.Event()

        self._clap_detector = None


        if self.enabled:

            logger.info(f"ClapDetector initialized. Device: {self.inputDevice}, Threshold: {self.thresholdBias}, Lowcut: {self.lowcut}, Highcut: {self.highcut}")




    def start(self):

        if not self.enabled:

            logger.info("Clap detection is disabled")

            return

        if self._running:

            logger.warning("Clap detector is already running.")

            return


        try:

            from clapDetector import ClapDetector as ClapDet

            self._clap_detector = ClapDet(inputDevice=self.inputDevice, logLevel=20)

            self._clap_detector.initAudio()

        except Exception as e:

            logger.error(f"Failed to initialize clap detector: {e}")

            return


        self._stop_event.clear()

        self._running = True

        self._thread = threading.Thread(target=self._listen_loop, daemon=True)

        self._thread.start()

        logger.info("Clap detection started.")




    def stop(self, wait=True):

        self._stop_event.set()

        self._running = False


        if self._clap_detector:

            try:

                self._clap_detector.stop()

            except:

                pass


        if wait and self._thread and self._thread.is_alive():

            if threading.current_thread() != self._thread:

                self._thread.join(timeout=2)

        logger.info("Clap detection stopped.")




    def _listen_loop(self):

        try:

            while not self._stop_event.is_set():

                try:

                    audioData = self._clap_detector.getAudio()

                    result = self._clap_detector.run(
                        thresholdBias=self.thresholdBias,
                        lowcut=self.lowcut,
                        highcut=self.highcut,
                        audioData=audioData
                    )


                    resultLength = len(result)


                    if resultLength >= 2:

                        logger.info(f">>> DOUBLE CLAP DETECTED! (pattern: {resultLength} claps) <<<")

                        self.callback()

                        time.sleep(1)


                except Exception as e:

                    logger.debug(f"Clap detection error: {e}")


                time.sleep(1/60)


        except Exception as e:

            logger.error(f"Clap detector loop error: {e}", exc_info=True)

        finally:

            self._running = False




    def needs_training(self) -> bool:

        return False




    def get_training_count(self) -> int:

        return 0




    def cleanup(self):

        self.stop()

        logger.info("ClapDetector cleaned up.")
