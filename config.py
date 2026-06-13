import os 
from dotenv import load_dotenv
load_dotenv()

# Tresholds 
MAX_TEMPERATURE = 35
MIN_HUMIDITY = 40

# Broker config
TOPIC_NAME = "greenhouse"
SUBSCRIBER_ID = 11
PUBLISHER_ID = 2 
RULER_ID = 3
BROKER_HOST = os.getenv("MQTT_HOST", "localhost")
BROKER_PORT = int(os.getenv("MQTT_PORT", 1883))
MQTT_USER = os.getenv("MQTT_USER")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD")

# Influx config
INFLUX_BUCKET="greenhouse_bucket"
INFLUX_ORG="river_org"
INFLUXDB_INIT_ADMIN_TOKEN=os.getenv("INFLUXDB_INIT_ADMIN_TOKEN")
INFLUX_DB_HOST = os.getenv("INFLUX_DB_HOST", "localhost")
INFLUX_DB_PORT = int(os.getenv("INFLUX_DB_PORT", "8086"))