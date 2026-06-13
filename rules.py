import config
from paho.mqtt import client as mqtt_client
import json

# Broker variables

broker = config.BROKER_HOST
port = config.BROKER_PORT
topic = f"{config.TOPIC_NAME}/+"
client_id = f'ruler-{config.RULER_ID}'
# username = 'emqx"
# password = 'public'

def connect_mqtt():
    
    def on_connect(client, userdata, flags, reason_code, properties):
        if reason_code == 0: 
            print("Connected to MQTT Broker !")
            client.subscribe(topic, 1)
        else:
            print(f'Failed to connect, return code {reason_code}')
            
    def on_message(client, userdata, msg): 
        
        display_string = None
        zone = msg.topic.split('/')[1]
        
        if str(zone) != "status": 
            data = json.loads(msg.payload.decode()) 
            temperature = data["temperature"]
            humidity = data["humidity"]
            
            if temperature > config.MAX_TEMPERATURE : 
                publish(client, zone, "VENTILATE_ON")
            if humidity < config.MIN_HUMIDITY: 
                publish(client, zone, "WATER_ON")
              
            display_string = f"[{zone}] temperature: {temperature} | humidity: {humidity}"
            
        else:     
            display_string = msg.payload.decode()
        
        
        print(display_string)
        
    client = mqtt_client.Client(
        client_id=client_id, 
        callback_api_version=mqtt_client.CallbackAPIVersion.VERSION2, 
        clean_session=True
    )  
    
    client.will_set(f'{config.TOPIC_NAME}/status', 'Ruler down', 0, False)
    client.on_connect = on_connect
    client.connect(broker, port)
    client.on_message = on_message
    return client 

def publish(client, zone, command_string): 
    
    result = client.publish(f'{config.TOPIC_NAME}/{zone}/command', command_string, 1)
    
if __name__ == '__main__': 
    try: 
        client = connect_mqtt()
        client.loop_forever()
    except KeyboardInterrupt: 
        print('Interrupted')
    finally: 
        client.loop_stop()
        client.disconnect()