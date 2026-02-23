import logging
import subprocess
import os

logger = logging.getLogger("jarvis.app_launcher")



class AppLauncher:


    def __init__(self, config: dict):

        self.apps = config.get("apps", [])

        logger.info(f"AppLauncher initialized with {len(self.apps)} app(s).")




    def launch_all(self) -> list[dict]:

        results = []

        enabled_apps = [app for app in self.apps if app.get("enabled", False)]


        if not enabled_apps:

            logger.info("No enabled apps to launch.")

            return results


        logger.info(f"Launching {len(enabled_apps)} enabled app(s)...")


        for app in enabled_apps:

            result = self._launch_app(app)

            results.append(result)


        return results




    def _launch_app(self, app: dict) -> dict:

        name = app.get("name", "Unknown")

        path = app.get("path", "")

        result = {"name": name, "path": path, "success": False, "error": None}


        if not path:

            result["error"] = "No path specified"

            logger.warning(f"[{name}] No path specified, skipping.")

            return result


        if not os.path.exists(path):

            result["error"] = f"Path not found: {path}"

            logger.warning(f"[{name}] Path not found: {path}")

            return result


        try:

            subprocess.Popen(
                [path],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NO_WINDOW,
            )

            result["success"] = True

            logger.info(f"[{name}] Launched successfully.")

        except Exception as e:

            result["error"] = str(e)

            logger.error(f"[{name}] Failed to launch: {e}")


        return result




    def get_enabled_app_names(self) -> list[str]:

        return [app["name"] for app in self.apps if app.get("enabled", False)]




    def launch_by_name(self, name: str) -> dict:

        for app in self.apps:

            if app.get("name", "").lower() == name.lower():

                return self._launch_app(app)

        logger.warning(f"App '{name}' not found in config.")

        return {"name": name, "success": False, "error": "App not found in config"}
