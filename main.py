import json
import logging
import os
import sys
import time
import threading
from datetime import datetime


os.chdir(os.path.dirname(os.path.abspath(__file__)))


from modules.voice import VoiceEngine
from modules.wake_word import WakeWordDetector
from modules.clap_detector import ClapDetector
from modules.app_launcher import AppLauncher
from modules.todo_reader import TodoReader
from modules.tray import TrayIcon
from modules.ui import JARVISOverlay
from modules.command_listener import CommandListener
from modules.intent_parser import IntentParser
from modules.settings_ui import JARVISSettingsUI
from modules.roast import get_roast, get_multiple_roasts
import subprocess



class JarvisAssistant:


    def __init__(self):

        self.config = self._load_config()


        self._setup_logging()

        self.logger = logging.getLogger("jarvis.main")

        self.logger.info("=" * 60)

        self.logger.info("JARVIS Assistant starting up...")

        self.logger.info("=" * 60)


        self._activation_lock = threading.Lock()

        self._is_activating = False


        self._shutdown_event = threading.Event()


        self.voice = VoiceEngine(self.config)

        self.todo_reader = TodoReader(self.config)

        self.app_launcher = AppLauncher(self.config)


        self.tray = TrayIcon(
            on_activate=self._on_activation,
            on_quit=self._on_quit,
        )


        self.ui = JARVISOverlay()


        self.command_listener = CommandListener(config=self.config)

        self.intent_parser = IntentParser(config=self.config)


        self.wake_detector = WakeWordDetector(
            config=self.config,
            on_wake_word_detected=self._on_activation,
        )


        self.clap_detector = ClapDetector(
            config=self.config,
            on_clap_detected=self._on_activation,
        )


        self.logger.info("All modules initialized successfully.")




    def _load_config(self) -> dict:

        config_path = "config.json"

        try:

            with open(config_path, "r", encoding="utf-8") as f:

                return json.load(f)

        except FileNotFoundError:

            print(f"[ERROR] Config file not found: {config_path}")

            print("Please create config.json. See README.md for details.")

            sys.exit(1)

        except json.JSONDecodeError as e:

            print(f"[ERROR] Invalid JSON in config file: {e}")

            sys.exit(1)




    def _setup_logging(self):

        log_config = self.config.get("logging", {})

        log_file = log_config.get("log_file", "jarvis.log")

        log_level = log_config.get("level", "INFO")


        formatter = logging.Formatter(
            "%(asctime)s | %(name)-25s | %(levelname)-7s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )


        root_logger = logging.getLogger()

        root_logger.setLevel(getattr(logging, log_level.upper(), logging.INFO))


        file_handler = logging.FileHandler(log_file, encoding="utf-8")

        file_handler.setFormatter(formatter)

        root_logger.addHandler(file_handler)


        console_handler = logging.StreamHandler(sys.stdout)

        console_handler.setFormatter(formatter)

        root_logger.addHandler(console_handler)




    def _on_activation(self):

        with self._activation_lock:

            if self._is_activating:

                self.logger.info("Activation already in progress, skipping.")

                return

            self._is_activating = True


        try:

            self.logger.info("🚀 ACTIVATION SEQUENCE STARTED")

            self.tray.update_title("JARVIS — Activating...")


            self.ui.show(text_datetime="", text_todos="", text_status="LISTENING...")


            self._greet_user()


            self.wake_detector.stop(wait=False)

            self.clap_detector.stop(wait=False)

            time.sleep(0.5)


            try:

                command_text = self.command_listener.listen_for_command()

                self.ui.update(text_status=f"Intent: {command_text.upper()}" if command_text else "THINKING...")


                intent = self.intent_parser.parse(command_text)

                self.logger.info(f"Parsed intent: {intent}")


                self._execute_intent(intent):


            finally:

                self.wake_detector.start()


            time.sleep(4)

            self.ui.hide()


            self.logger.info("✅ ACTIVATION SEQUENCE COMPLETE")

            self.tray.update_title("JARVIS Assistant — Listening...")


        except Exception as e:

            self.logger.error(f"Activation sequence error: {e}", exc_info=True)

            self.ui.hide()

        finally:

            with self._activation_lock:

                self._is_activating = False




    def _execute_intent(self, intent: dict):

        action = intent.get("action")

        payload = intent.get("payload")

        language = intent.get("language", "en")


        if action == "add_todo":

            self._add_todo(payload)

        elif action == "complete_todo":

            self._complete_todo(payload)

        elif action == "read_todos":

            self._read_todos()

        elif action == "read_time":

            self._announce_datetime()

        elif action == "launch_apps":

            self._launch_apps()

        elif action == "game_mode":

            self._launch_game(payload)

        elif action == "close_app":

            self._close_app(payload)

        elif action == "open_settings":

            self._open_settings(language)

        elif action == "open_specific":

            self._launch_app_by_name(payload)

        elif action == "roast_mode":

            self._roast_target(payload)

        elif action == "cancel":

            self.voice.speak("Returning to standby.")

        else:

            self.voice.speak("I didn't quite catch that, Sir.")

            self.ui.update(text_status="COMMAND NOT RECOGNIZED")




    def _add_todo(self, title: str):

        if not title:

            self.voice.speak("Task name cannot be empty.")

            return


        success = self.todo_reader.add_todo(title)

        if success:

            self.voice.speak(f"Task '{title}' has been added to your list.")

            self._update_todo_ui()

        else:

            self.voice.speak("I encountered an error adding the task.")




    def _complete_todo(self, title: str):

        if not title:

            self.voice.speak("Which task would you like to complete?")

            return


        pending = self.todo_reader.get_pending_todos()


        matched_id = None

        for t in pending:

            if title.lower() in t.get("title", "").lower() or t.get("title", "").lower() in title.lower():

                matched_id = t.get("id")

                matched_title = t.get("title")

                break


        if matched_id:

            if self.todo_reader.complete_todo(matched_id):

                self.voice.speak(f"Task '{matched_title}' marked as complete.")

                self._update_todo_ui()

        else:

            self.voice.speak(f"I couldn't find a pending task matching '{title}'.")




    def _update_todo_ui(self):

        pending = self.todo_reader.get_pending_todos()

        if not pending:

            ui_text = "Task List: Clear"

        else:

            ui_text = "Pending Tasks:\n" + "\n".join([f"- {t.get('title')}" for t in pending])

        self.ui.update(text_todos=ui_text)




    def _launch_game(self, game_name: str):

        if not game_name:

            self.voice.speak("Which game would you like me to launch?")

            return


        games = self.config.get("games", [])

        for g in games:

            if game_name.lower() in g.get("name", "").lower():


                import subprocess

                try:

                    subprocess.Popen(
                        g.get("path"),
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NO_WINDOW
                    )

                    self.ui.update(text_status=f"GAMING PROTOCOL: {g.get('name').upper()}")

                    self.voice.speak(f"Game mode activated. Launching {g.get('name')}, enjoy your match Sir.")

                except Exception as e:

                    self.logger.error(f"Failed to launch game: {e}")

                    self.voice.speak(f"I was unable to launch {g.get('name')}.")

                return


        self.voice.speak(f"I don't have {game_name} in my gaming database, Sir.")




    def _close_app(self, app_name: str):

        if not app_name:

            self.voice.speak("Which application should I close?")

            return


        import psutil


        exe_map = {
            "chrome": "chrome.exe",
            "browser": "chrome.exe",
            "code": "OpenCode.exe",
            "open code": "OpenCode.exe",
            "spotify": "Spotify.exe",
            "valorant": "VALORANT-Win64-Shipping.exe",
            "game": "VALORANT-Win64-Shipping.exe",
            "client": "RiotClientServices.exe"
        }


        target_exe = exe_map.get(app_name.lower())

        closed_count = 0


        for proc in psutil.process_iter(['pid', 'name']):

            try:

                proc_name = proc.info.get('name')

                if not proc_name:

                    continue


                target_matches = False


                if target_exe and proc_name.lower() == target_exe.lower():

                    target_matches = True

                elif app_name.lower() in proc_name.lower():

                    target_matches = True


                if target_matches:

                    psutil.Process(proc.info['pid']).terminate()

                    closed_count += 1

            except (psutil.NoSuchProcess, psutil.AccessDenied):

                pass


        if closed_count > 0:

            self.voice.speak(f"Closed {app_name}, Sir.")

            self.ui.update(text_status=f"TERMINATED: {app_name.upper()}")

        else:

            self.voice.speak(f"I couldn't find any running process for {app_name}.")




    def _open_settings(self, language="en"):

        if language == "tr":

            self.voice.speak("Ayarlar arayüzü açılıyor, efendim.")

        else:

            self.voice.speak("Opening the settings interface, Sir.")

        self.ui.hide()


        self.wake_detector.stop(wait=False)


        self.logger.info(f"Launching Settings UI (language: {language})...")

        try:

            settings_script = os.path.join("modules", "settings_ui.py")

            subprocess.run([sys.executable, settings_script, "--lang", language], check=True)

            self.logger.info("Settings closed, reloading config...")

        except Exception as e:

            self.logger.error(f"Failed to run Settings UI: {e}")


        self.config = self._load_config()

        self.app_launcher = AppLauncher(config=self.config)

        self.todo_reader = TodoReader(config=self.config)


        self.wake_detector.start()

        self.clap_detector.start()




    def _greet_user(self):

        mp3_path = "JARVIS_-_Welcome_Back_Sir_Fullmp3_KLICKAUD.mp3"

        greeting = self.config.get("greeting", {})

        welcome_msg = greeting.get("welcome_message", "Yes, Sir?")


        self.logger.info(f"Greeting user...")


        if os.path.exists(mp3_path) and getattr(self.voice, '_pygame_available', False):

            import pygame

            try:

                pygame.mixer.music.load(mp3_path)

                pygame.mixer.music.set_volume(0.10)

                pygame.mixer.music.play()


                while pygame.mixer.music.get_busy():

                    time.sleep(0.1)


                pygame.mixer.music.unload()

            except Exception as e:

                self.logger.error(f"Failed to play MP3 greeting: {e}")

                self.voice.speak(welcome_msg)

        else:

            self.voice.speak(welcome_msg)




    def _announce_datetime(self):

        now = datetime.now()

        day_name = now.strftime("%A")

        month_name = now.strftime("%B")

        day_num = now.day

        year = now.year

        hour = now.strftime("%I").lstrip("0")

        minute = now.strftime("%M")

        ampm = now.strftime("%p").replace("AM", "A M").replace("PM", "P M")


        suffix = "th"

        if day_num in (1, 21, 31):

            suffix = "st"

        elif day_num in (2, 22):

            suffix = "nd"

        elif day_num in (3, 23):

            suffix = "rd"


        if minute == "00":

            time_str = f"{hour} {ampm}"

        else:

            time_str = f"{hour}:{minute} {ampm}"


        text = f"Today is {day_name}, {month_name} {day_num}{suffix}, {year}.\nThe time is {time_str}."


        self.ui.update(text_datetime=text)


        spoken_text = text.replace('\n', ' ')

        self.logger.info(f"DateTime: {spoken_text}")

        self.voice.speak(spoken_text)




    def _read_todos(self) -> str:

        summary = self.todo_reader.get_summary_text()


        pending = self.todo_reader.get_pending_todos()

        self._update_todo_ui()


        self.logger.info(f"Todos: {summary}")

        self.voice.speak(summary)

        return summary




    def _launch_apps(self):

        enabled_names = self.app_launcher.get_enabled_app_names()

        if not enabled_names:

            self.logger.info("No apps to launch.")

            self.ui.update(text_status="NO APPS CONFIGURED")

            return


        app_list = ", ".join(enabled_names)

        announce_text = f"Launching {app_list} for you, Sir."

        self.logger.info(f"Apps: {announce_text}")


        self.ui.update(text_status=f"LAUNCHING: {app_list.upper()}")

        self.voice.speak(announce_text)


        results = self.app_launcher.launch_all()


        failures = [r for r in results if not r["success"]]

        if failures:

            for f in failures:

                self.logger.warning(f"Failed to launch {f['name']}: {f['error']}")

                self.voice.speak(f"I was unable to launch {f['name']}, Sir.")




    def _launch_app_by_name(self, app_name: str):

        if not app_name:

            self.voice.speak("Which application should I open?")

            return


        self.logger.info(f"Attempting to launch specific app: {app_name}")

        result = self.app_launcher.launch_by_name(app_name)


        if result["success"]:

            self.voice.speak(f"Opening {app_name} for you, Sir.")

            self.ui.update(text_status=f"OPENING: {app_name.upper()}")

        else:

            self.logger.warning(f"Failed to launch {app_name}: {result.get('error')}")

            self.voice.speak(f"I don't have {app_name} in my configuration, Sir.")




    def _roast_target(self, target_name: str):

        if not target_name:

            self.voice.speak("Kimi roast edeyim, efendim?")

            return


        self.logger.info(f"🔥 ROAST MODE ACTIVATED for: {target_name}")

        self.ui.update(text_status=f"🔥 ROAST MODE: {target_name.upper()}")


        self.voice.speak(f"Roast modu aktif. Hedef: {target_name}. Hazır ol.")


        import time

        time.sleep(0.5)


        roasts = get_multiple_roasts(target_name, count=3)

        for i, roast in enumerate(roasts, 1):

            self.ui.update(text_status=f"🔥 ROAST {i}/3: {target_name.upper()}")

            self.voice.speak(roast)

            time.sleep(0.3)


        self.ui.update(text_status=f"🔥 ROAST COMPLETE — {target_name.upper()} DESTROYED")

        self.voice.speak("Roast tamamlandı. İyi günler, efendim.")




    def _on_quit(self):

        self.logger.info("Shutdown requested.")

        self._shutdown_event.set()




    def run(self):

        print()

        print("╔══════════════════════════════════════════════════╗")

        print("║           JARVIS Desktop Assistant               ║")

        print("║   System tray active — Listening for wake word   ║")

        print("║   Say: \"Hey Jarvis\" OR double clap               ║")

        print("╚══════════════════════════════════════════════════╝")

        print()


        self.tray.start()


        self.wake_detector.start()

        self.clap_detector.start()


        self.logger.info("JARVIS is now running. Waiting for wake word or double clap...")


        try:

            while not self._shutdown_event.is_set():

                self._shutdown_event.wait(timeout=1.0)

        except KeyboardInterrupt:

            self.logger.info("KeyboardInterrupt received.")


        self._cleanup()




    def _cleanup(self):

        self.logger.info("Cleaning up...")

        self.wake_detector.cleanup()

        self.clap_detector.cleanup()

        self.voice.cleanup()

        self.tray.cleanup()

        self.logger.info("JARVIS shut down gracefully. Goodbye, Sir.")




def main():

    assistant = JarvisAssistant()

    assistant.run()




if __name__ == "__main__":

    main()
