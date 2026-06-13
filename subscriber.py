import config
from paho.mqtt import client as mqtt_client
import json 
import influxdb_client
from influxdb_client.client.write_api import SYNCHRONOUS
from dotenv import load_dotenv
load_dotenv()

# Broker variables

broker = config.BROKER_HOST
port = config.BROKER_PORT
topic = f"{config.TOPIC_NAME}/#"
client_id = f'subscribe-{config.SUBSCRIBER_ID}'
# username = 'emqx"
# password = 'public'

# Influx DB variables
bucket = config.INFLUX_BUCKET # DOCKER_INFLUXDB_INIT_BUCKET
org = config.INFLUX_ORG # DOCKER_INFLUXDB_INIT_ORG
token = config.INFLUXDB_INIT_ADMIN_TOKEN # DOCKER_INFLUXDB_INIT_ADMIN_TOKEN
url = f'http://{config.INFLUX_DB_HOST}:{config.INFLUX_DB_PORT}'

influx_client = influxdb_client.InfluxDBClient(
    url=url, 
    token=token, 
    org=org
)

write_api = influx_client.write_api(write_options=SYNCHRONOUS)


def connect_mqtt(): 
    
    def on_connect(client, userdata, flags, reason_code, properties): 
        if reason_code == 0: 
            print("Connected to MQTT Broker !")
            client.subscribe(topic, 1)
             
        else:
            print(f"Failed to connect, return code {reason_code}")
    
    def on_message(client, userdata, msg):
        
        display_string = None
        
        message = msg.payload.decode()
        
        zone = msg.topic.split('/')[1]
        
        parts = msg.topic.split('/')
        command = parts[2] if len(parts) > 2 else ""
          
        if str(zone) != "status": 
            
            if command != "": 
                display_string = message
                
            else:
            
                data = json.loads(msg.payload.decode())
                
                rec  = influxdb_client.Point("greenhouse") \
                    .tag("zone", zone) \
                    .field("temperature", data["temperature"]) \
                    .field("humidity", data["humidity"])
                
                write_api.write(bucket=bucket, org=org, record=rec)
                
                display_string = f"[{zone}] temperature: {data['temperature']} | humidity: {data['humidity']}"
            
        else: 
            display_string = msg.payload.decode()
              
        print(display_string)
           
    client = mqtt_client.Client(
        client_id=client_id, 
        callback_api_version=mqtt_client.CallbackAPIVersion.VERSION2, 
        clean_session=True
    )
    
    client.on_connect = on_connect
    client.connect(broker, port)
    client.on_message = on_message
    return client


if __name__ == '__main__' : 
    try: 
        client = connect_mqtt()
        client.loop_forever()
    except KeyboardInterrupt: 
        print('Interrupted')
    finally: 
        client.loop_stop()
        client.disconnect()