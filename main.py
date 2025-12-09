#!/usr/bin/env pybricks-micropython

from pybricks import ev3brick as brick
from pybricks.ev3devices import (Motor, TouchSensor, ColorSensor,
                                 InfraredSensor, UltrasonicSensor, GyroSensor)
from pybricks.parameters import (Port, Stop, Direction, Button, Color,
                                 SoundFile, ImageFile, Align)
from pybricks.tools import print, wait, StopWatch
from pybricks.robotics import DriveBase

from umqtt.robust import MQTTClient
import time
import os
from pybricks.hubs import EV3Brick
from pybricks.ev3devices import (Motor, TouchSensor, ColorSensor, InfraredSensor, UltrasonicSensor, GyroSensor)
from pybricks.parameters import Port, Stop, Direction, Button, Color
from pybricks.tools import wait, StopWatch, DataLog
from pybricks.robotics import DriveBase
from pybricks.media.ev3dev import SoundFile, ImageFile
import sys
from RobotController import RobotController
from DistanceSensor import DistanceSensor
from ColorSensor import ColorSensor
from DisplayLcd import DisplayLcd
from RobotState import RobotState
import time
from RobotState import RobotState
from logger import Logger
from Gyrosensor import Gyrosensor

os.system('hostname > /dev/shm/hostname.txt')
file = open('/dev/shm/hostname.txt', 'r')
MQTT_ClientID = file.readline().rstrip('\n')
file.close()
os.system('rm /dev/shm/hostname.txt')

MQTT_Broker = '192.168.0.100'


can_drive = True
zone_actuelle = None
slow_time = 5000
slow_speed = 25

def getmessages(topic, msg):

    if topic == b'zone/A':
        if msg == "rouge" and zone_actuelle == "A":
            can_drive = False
    if topic == b"zone/B" :
        if msg == "rouge" and zone_actuelle == "B":
            can_drive = False
    
            
        

client = MQTTClient(MQTT_ClientID, MQTT_Broker)
client.connect()



client.set_callback(getmessages)


ev3 = EV3Brick()

ev3.speaker.beep()

robot_controller = RobotController()

distance_sensor = DistanceSensor()
color_sensor = ColorSensor()

robot_state = RobotState()
gyrosensor = Gyrosensor()

logger=Logger()

mid_val = 50


max_time = 15
delta = 10

start = time.time()

k_p = 1.3
tau = 0.1
k_i = 1
k_d = 0.10

sum_e = 0
e_t = 0

t = 0



while(True):

    if color_sensor.get_color() == Color.RED or color_sensor.get_color() == Color.ORANGE:
        zone_actuelle = "A"
    if color_sensor.get_color() == Color.YELLOW or color_sensor.get_color() == Color.BROWN:
        zone_actuelle = "B"

    


    

    speed = 220

    x_c = mid_val
    x_t = color_sensor.get_reflection()

    e_t_minus_1 = e_t  
    e_t = x_t - x_c

    sum_e += e_t

    delta = k_p*e_t + k_i*tau*sum_e + k_d/tau*(e_t-e_t_minus_1)

    if distance_sensor.get_distance() < 50:
        delta = 0
        speed = 0
        sum_e = 0

    

    robot_controller.drive_base.drive(speed,delta)
    giroscope = gyrosensor.get_GiroAngle()



    t += 0.1
    time.sleep(tau)



print("Message sent")

client.disconnect()
