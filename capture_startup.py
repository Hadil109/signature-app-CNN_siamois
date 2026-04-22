import subprocess
import sys
import time

# Start Flask app
proc = subprocess.Popen(
    [sys.executable, 'app.py'],
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True,
    bufsize=1,
    cwd='.'
)

# Capture first 15 seconds of output
start = time.time()
output_lines = []
while time.time() - start < 15:
    try:
        line = proc.stdout.readline()
        if line:
            print(line.rstrip())
            output_lines.append(line)
        else:
            time.sleep(0.1)
    except:
        break

# Save output to file
with open('startup_output.txt', 'w') as f:
    f.writelines(output_lines)

# Terminate process
proc.terminate()
proc.wait(timeout=2)

