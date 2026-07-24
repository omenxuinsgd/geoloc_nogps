import subprocess as sp
import re
import time

wt = 5  # Wait time
accuracy = 3  # Starting desired accuracy
iterations = 100

total_lat = 0
total_long = 0
total_radius = 0

for i in range(iterations):
    time.sleep(wt)
    pshellcomm = ['powershell']
    pshellcomm.append('add-type -assemblyname system.device; '
                      '$loc = new-object system.device.location.geocoordinatewatcher;'
                      '$loc.start(); '
                      'while(($loc.status -ne "Ready") -and ($loc.permission -ne "Denied")) '
                      '{start-sleep -milliseconds 100}; '
                      '$acc = %d; '
                      'while($loc.position.location.horizontalaccuracy -gt $acc) '
                      '{start-sleep -milliseconds 100; $acc = [math]::Round($acc*1.5)}; '
                      '$loc.position.location.latitude; '
                      '$loc.position.location.longitude; '
                      '$loc.position.location.horizontalaccuracy; '
                      '$loc.stop()' % (accuracy))

    p = sp.Popen(pshellcomm, stdin=sp.PIPE, stdout=sp.PIPE, stderr=sp.STDOUT, text=True)
    (out, err) = p.communicate()
    out = re.split('\n', out)
    
    try:
        lat = float(out[0])
        long = float(out[1])
        radius = int(out[2])
    except (ValueError, IndexError):
        print(f"Iteration {i+1}: Failed to retrieve GPS data.")
        continue

    total_lat += lat
    total_long += long
    total_radius += radius
    
    print(f"Iteration {i+1}: {lat}, {long}, {radius}")

# Calculate and print averages
avg_lat = total_lat / iterations
avg_long = total_long / iterations
avg_radius = total_radius / iterations

print("\nAverage Results:")
print(f"Latitude: {avg_lat}")
print(f"Longitude: {avg_long}")
print(f"Accuracy Radius: {avg_radius}")