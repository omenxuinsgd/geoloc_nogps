import time
import paho.mqtt.client as mqtt

def on_publish(client, userdata, mid, reason_code, properties):
    try:
        userdata.remove(mid)
    except KeyError:
        print("Warning: MID not found in unacked_publish. Possible race condition.")

unacked_publish = set()
mqttc = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
mqttc.on_publish = on_publish
mqttc.user_data_set(unacked_publish)

mqttc.connect("mqtt.eclipseprojects.io")
mqttc.loop_start()

try:
    while True:
        message = input("Enter message to publish (or type 'exit' to quit): ")
        if message.lower() == 'exit':
            break
        topic = input("Enter topic (default 'paho/test/topic'): ") or "paho/test/topic"
        qos = int(input("Enter QoS level (0, 1, or 2, default 1): ") or 1)

        msg_info = mqttc.publish(topic, message, qos=qos)
        unacked_publish.add(msg_info.mid)
        msg_info.wait_for_publish()
        print(f"Message '{message}' published to {topic} with QoS {qos}")

except KeyboardInterrupt:
    print("\nExiting...")

# Ensure all messages are published before exiting
while len(unacked_publish):
    time.sleep(0.1)

mqttc.disconnect()
mqttc.loop_stop()
