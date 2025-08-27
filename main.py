import os
import subprocess
import sys
from pathlib import Path

# --- Paths ---
BASE_DIR = Path(__file__).resolve().parent
COMMANDS_DIR = BASE_DIR / "commands"

def list_commands():
    files = [f for f in os.listdir(COMMANDS_DIR) if f.endswith(".py")]
    return sorted(files)

def run_command(file):
    script_path = COMMANDS_DIR / file

    # Clone current env and inject project root into PYTHONPATH
    env = os.environ.copy()
    pythonpath = str(BASE_DIR)
    if "PYTHONPATH" in env:
        env["PYTHONPATH"] = pythonpath + os.pathsep + env["PYTHONPATH"]
    else:
        env["PYTHONPATH"] = pythonpath

    try:
        subprocess.run(
            [sys.executable, str(script_path)],
            check=True,
            env=env
        )
    except subprocess.CalledProcessError as e:
        print(f"Error while running {file}: {e}")

def main():
    while True:
        commands = list_commands()
        if not commands:
            print("No commands found in 'commands/'")
            return
        
        print("\nAvailable commands:")
        for i, cmd in enumerate(commands, 1):
            print(f"{i}. {cmd}")
        print("0. Exit")

        choice = input("Select a command: ").strip()
        if choice == "0":
            break

        try:
            index = int(choice) - 1
            if 0 <= index < len(commands):
                run_command(commands[index])
            else:
                print("Invalid choice.")
        except ValueError:
            print("Please enter a number.")

if __name__ == "__main__":
    main()