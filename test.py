# test.py
import time
import config
from wifi import connect_wifi
from mqtt_con import MQTTHandler
from device_controller import DeviceController

def main():
    device = DeviceController(ir_pin=config.PIN_IR, relay_pin=config.PIN_RELAY)

    def handle_mqtt_command(cmd):
        cmd_upper = cmd.upper()
        if cmd_upper in ("AUTO", "MANUAL"):
            device.set_mode(cmd_upper)
        elif cmd_upper in ("ON", "OFF"):
            device.manual_control(cmd_upper)
        else:
            print("ไม่รู้จักคำสั่ง:", cmd)

    mac = connect_wifi(config.WIFI_SSID, config.WIFI_PASS)
    
    mqtt = MQTTHandler(
        board_name=config.BOARD_NAME,
        mac=mac,
        broker=config.MQTT_BROKER,
        port=config.MQTT_PORT,
        command_callback=handle_mqtt_command
    )
    mqtt.connect()
    
    while True:
        try:
            mqtt.check_msg()   # เช็กคำสั่งจาก MQTT
            device.update()    # อัปเดตการทำงาน (ทำงานเฉพาะตอนเป็น AUTO)
            time.sleep_ms(50)
        except OSError as e:
            print("การเชื่อมต่อหลุด:", e)
            time.sleep(2)

main()
