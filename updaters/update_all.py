import subprocess
import sys

print("Updating Formula 1...")
subprocess.run([sys.executable, "updaters/update_f1.py"], check=True)

print("\nUpdating Football...")
subprocess.run([sys.executable, "updaters/update_football.py"], check=True)

print("\nAll sports updated successfully.")