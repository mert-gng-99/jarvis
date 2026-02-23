"""
JARVIS Windows Auto-Start Setup
Run this script to add or remove JARVIS from Windows Startup.
"""

import os
import sys
import winreg
import argparse

def set_startup(enable: bool):
    """Enable or disable JARVIS starting with Windows."""
    # We use the Registry for Startup (HKCU\Software\Microsoft\Windows\CurrentVersion\Run)
    app_name = "JARVIS_Assistant"
    
    # Path to a batch file that runs JARVIS hidden
    base_dir = os.path.dirname(os.path.abspath(__file__))
    bat_path = os.path.join(base_dir, "run_jarvis_hidden.vbs")
    
    key = winreg.HKEY_CURRENT_USER
    key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
    
    try:
        registry_key = winreg.OpenKey(key, key_path, 0, winreg.KEY_ALL_ACCESS)
        
        if enable:
            # First create the VBS wrapper to run totally hidden (no console pop-up)
            create_vbs_wrapper(base_dir, bat_path)
            
            # Add to registry
            command = f'wscript.exe "{bat_path}"'
            winreg.SetValueEx(registry_key, app_name, 0, winreg.REG_SZ, command)
            print(f"✅ Added {app_name} to Windows Startup.")
            print(f"JARVIS will start automatically on next login.")
        else:
            # Remove from registry
            try:
                winreg.DeleteValue(registry_key, app_name)
                print(f"❌ Removed {app_name} from Windows Startup.")
            except FileNotFoundError:
                print(f"{app_name} is not in Windows Startup.")
                
        winreg.CloseKey(registry_key)
        
    except Exception as e:
        print(f"Failed to modify registry: {e}")
        
def create_vbs_wrapper(base_dir, bat_path):
    """Create a VBScript that runs Python script silently without a console window."""
    script_path = os.path.join(base_dir, "main.py")
    venv_python = os.path.join(base_dir, "venv", "Scripts", "pythonw.exe")
    
    # If not using venv, fallback to system pythonw
    if not os.path.exists(venv_python):
        venv_python = "pythonw.exe"
        
    vbs_content = f"""Set WshShell = CreateObject("WScript.Shell")
WshShell.CurrentDirectory = "{base_dir}"
WshShell.Run chr(34) & "{venv_python}" & chr(34) & " " & chr(34) & "{script_path}" & chr(34), 0
Set WshShell = Nothing
"""
    with open(bat_path, "w", encoding="utf-8") as f:
        f.write(vbs_content)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Configure JARVIS Windows Startup")
    parser.add_argument("--remove", action="store_true", help="Remove JARVIS from startup")
    args = parser.parse_args()
    
    if args.remove:
        set_startup(False)
    else:
        set_startup(True)
