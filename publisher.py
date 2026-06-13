import time
import random 
import json
from paho.mqtt import client as mqtt_client 
import config

broker = 'localhost'
port = 1883
topic_zone1 = f'{config.TOPIC_NAME}/zone1'
topic_zone2 = f'{config.TOPIC_NAME}/zone2'
client_id = f'publish-{config.PUBLISHER_ID}'

def read_result(result, topic):
    status = result[0]
    if status == 0: 
        print(f"Sent data to topic `{topic}`")
    else:
        print(f"Failed to send message to topic {topic}")
        
def generate_data(): 
    data = {"temperature": round(random.uniform(18.0, 40.0), 2), 
            "humidity": round(random.uniform(30.0, 90.0), 2)
    }
    return data

'''

'''


def connect_mqtt(): 
    def on_connect(client, userdata, flags, reason_code, properties):
        if reason_code == 0: 
            print("Connected to MQTT Broker!")
        else: 
            print(f"Failed to connect, return code {reason_code}")
            
    client = mqtt_client.Client(
        client_id=client_id, 
        callback_api_version=mqtt_client.CallbackAPIVersion.VERSION2, 
        
    )
    
    client.will_set(f'{config.TOPIC_NAME}/status', 'Publisher down', 0, False)
    client.on_connect = on_connect
    client.connect(broker, port)
    return client

def publish(client): 
    while True:
        
        time.sleep(2)
        
        data_zone1 = json.dumps(generate_data())
        result_zone1 = client.publish(topic_zone1, data_zone1, 1, retain=True)
        read_result(result_zone1, topic_zone1)
        data_zone2 = json.dumps(generate_data())
        result_zone2 = client.publish(topic_zone2, data_zone2, 1, retain=True)
        read_result(result_zone2, topic_zone2)
        
        
    
if __name__ == '__main__': 
    try: 
        client = connect_mqtt()
        client.loop_start()
        publish(client)
    except KeyboardInterrupt: 
        print('Interrupted')
    finally: 
        client.loop_stop()
        client.disconnect()