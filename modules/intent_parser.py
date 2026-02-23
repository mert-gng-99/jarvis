import logging
import re
from rapidfuzz import fuzz

logger = logging.getLogger("jarvis.intent_parser")



class IntentParser:


    def __init__(self, config: dict):

        self.config = config

        self.apps = self.config.get("apps", [])

        self.games = self.config.get("games", [])




    def detect_language(self, text: str) -> str:

        text = text.lower()


        turkish_chars = set("çğıöşü")

        if any(c in turkish_chars for c in text):

            return "tr"


        turkish_words = ["gorev", "yapilacak", "hatirlat", "saat", "kapat",
                        "vazgec", "oyun", "baslat", "ac", "ekle", "oku", "ne", "var",
                        "ayarlar", "ayar", "ekran", "pencere", "gunu", "uygulamalari",
                        "tamamla", "bitir", "yapildi", "bosver", "birak", "mod",
                        "bana", "gunu", "baslat"]

        words = text.split()

        for word in words:

            for tw in turkish_words:

                if fuzz.partial_ratio(word, tw) >= 70:

                    return "tr"


        return "en"




    def _fuzzy_match(self, text: str, phrases: list, threshold: int = 75) -> bool:

        for phrase in phrases:

            if fuzz.partial_ratio(text, phrase) > threshold:

                return True

        return False




    def parse(self, text: str) -> dict:

        text = text.lower().strip()


        if not text:

            return {"action": "none", "language": "en"}


        lang = self.detect_language(text)

        logger.info(f"Parsing intent for: '{text}' (detected: {lang})")


        if lang == "tr":


            if self._fuzzy_match(text, [
                "ayarlar", "ayarlari", "ayar", "ayarlari ac", "ayar ac",
                "ekran", "ekrani", "ekrani ac", "ekran ac",
                "pencere", "penceresi", "pencerayi ac", "pencere ac",
                "ayarlari"
            ], threshold=85):

                return {"action": "open_settings", "language": "tr"}


            if self._fuzzy_match(text, [
                "gorevlerim", "gorevleri oku", "yapilacaklar",
                "gorevler ne", "gorevlerimi oku", "gorevlerim ne"
            ], threshold=80):

                return {"action": "read_todos", "language": "tr"}


            if self._fuzzy_match(text, [
                "gorev tamamla", "gorev bitir", "yapildi",
                "tamamlandi", "bitirdim", "gorev hazir"
            ], threshold=80):

                task_name = text

                for phrase in ["gorev tamamla", "gorev bitir", "yapildi", "tamamlandi", "bitirdim", "gorev hazir"]:

                    task_name = task_name.replace(phrase, "").strip()

                return {"action": "complete_todo", "payload": task_name, "language": "tr"}


            if self._fuzzy_match(text, [
                "gorev ekle", "yapilacak ekle", "hatirlat",
                "bana hatirlat", "unutma", "gorev yap", "yeni gorev"
            ], threshold=80):

                task_name = text

                for phrase in ["gorev ekle", "yapilacak ekle", "hatirlat", "bana hatirlat", "unutma", "gorev yap", "yeni gorev"]:

                    task_name = task_name.replace(phrase, "").strip()

                return {"action": "add_todo", "payload": task_name, "language": "tr"}


            if self._fuzzy_match(text, [
                "saat kac", "saat kacta", "saat kac oldu",
                "ne zaman", "zaman kac"
            ], threshold=80):

                return {"action": "read_time", "language": "tr"}


            if text.strip() == "saat":

                return {"action": "read_time", "language": "tr"}


            if self._fuzzy_match(text, [
                "oyun modu", "oyun ac", "oyun oyna"
            ], threshold=80):

                target = text

                for phrase in ["oyun modu", "oyun ac", "oyun oyna"]:

                    target = target.replace(phrase, "").strip()

                return {"action": "game_mode", "payload": target, "language": "tr"}


            if self._fuzzy_match(text, ["oyun"], threshold=90):

                target = text.replace("oyun", "").strip()

                return {"action": "game_mode", "payload": target, "language": "tr"}


            if self._fuzzy_match(text, [
                "gunu baslat", "uygulamalarim", "uygulamalari ac",
                "gunaydin", "her seyi ac"
            ], threshold=85):

                return {"action": "launch_apps", "language": "tr"}


            if text.strip() == "baslat":

                return {"action": "launch_apps", "language": "tr"}


            if self._fuzzy_match(text, [
                "kapat", "uygulamayi kapat", "programi kapat",
                "pencerayi kapat", "kapa"
            ], threshold=85):

                target = text

                for phrase in ["kapat", "uygulamayi kapat", "programi kapat", "pencerayi kapat", "kapa"]:

                    target = target.replace(phrase, "").strip()

                return {"action": "close_app", "payload": target, "language": "tr"}


            if self._fuzzy_match(text, [
                "roast", "roast mode", "roast modu", "laf sok", "ti ye"
            ], threshold=85):

                target = text

                for phrase in ["roast mode", "roast modu", "laf sok", "ti ye", "roast"]:

                    target = target.replace(phrase, "").strip()

                return {"action": "roast_mode", "payload": target, "language": "tr"}


            if self._fuzzy_match(text, [
                "vazgec", "iptal", "bosver", "gerekyok",
                "hic", "birak"
            ], threshold=85):

                return {"action": "cancel", "language": "tr"}


        complete_matches = ["complete to do", "complete todo", "complete task", "finish task"]

        for match in complete_matches:

            if text.startswith(match) or match in text or fuzz.partial_ratio(text, match) >= 80:

                task_name = text.replace(match, "").strip()

                if task_name or text == match:

                    return {"action": "complete_todo", "payload": task_name, "language": "en"}


        add_matches = ["add to do", "add todo", "remind me to", "new task"]

        for match in add_matches:

            if text.startswith(match) or fuzz.partial_ratio(text, match) >= 80:

                task_name = text.replace(match, "").strip()

                return {"action": "add_todo", "payload": task_name, "language": "en"}


        if self._fuzzy_match(text, ["read my tasks", "what are my tasks", "read to do", "read todo", "my tasks"]):

            return {"action": "read_todos", "language": "en"}


        if self._fuzzy_match(text, ["time is it", "what time", "tell me the time", "time"]):

            return {"action": "read_time", "language": "en"}


        game_matches = ["game mode", "play", "launch game", "open the game", "start the game"]

        if self._fuzzy_match(text, game_matches, threshold=92):

            target = text

            for phrase in game_matches:

                target = target.replace(phrase, "").strip()

            return {"action": "game_mode", "payload": target, "language": "en"}


        open_matches = ["open the app", "open app", "launch the app", "launch app", "open ", "launch ", "start "]


        if self._fuzzy_match(text, ["open the screen", "open screen", "open the settings", "open settings", "open setting", "settings", "screen"], threshold=88):

            return {"action": "open_settings", "language": "en"}


        for match in open_matches:

            if text.startswith(match):

                target = text.replace(match, "").strip()

                if target and target not in ["my apps", "day", "my day"]:

                    return {"action": "open_specific", "payload": target, "language": "en"}


        if self._fuzzy_match(text, ["start my day", "launch my apps", "open my apps", "start day"], threshold=90):

            return {"action": "launch_apps", "language": "en"}


        roast_matches = ["roast mode", "roast", "burn", "destroy"]

        if self._fuzzy_match(text, roast_matches, threshold=90):

            target = text

            for phrase in roast_matches:

                target = target.replace(phrase, "").strip()

            return {"action": "roast_mode", "payload": target, "language": "en"}


        if self._fuzzy_match(text, ["close app", "close program", "close the app", "quit"]):

            target = text

            for phrase in ["close app", "close program", "close the app", "quit"]:

                target = target.replace(phrase, "").strip()

            return {"action": "close_app", "payload": target, "language": "en"}


        if self._fuzzy_match(text, ["never mind", "nevermind", "cancel", "stop", "go to sleep", "forget it"]):

            return {"action": "cancel", "language": "en"}


        return {"action": "unknown", "payload": text, "language": lang}
