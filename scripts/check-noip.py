from gpiozero import TonalBuzzer
from gpiozero.tones import Tone
import time
import re
import subprocess
import sys
import argparse

parser = argparse.ArgumentParser(description="Check if public IP address agrees with current IP address")
parser.add_argument("-i", "--ip", type=int, default=0, help="choose cv7b or yky")
parser.add_argument("-v", "--verbose", action="store_true")
args = parser.parse_args()

my_IP = ""
if args.ip == 1:
	my_IP = 'cv7b.myddns.me'
elif args.ip == 2:
	my_IP = 'yky.myddns.me'
else:
	with open("default-IP.txt", "r", encoding="utf-8") as file:
		my_IP = file.read()

if args.verbose:
	print("my IP =", my_IP)

# Ping my IP address
def try_ping(ip):
	global args
	result = subprocess.run(['ping', '-c', '1', ip], capture_output=True, text=True, timeout=5)
	if args.verbose: print(">", result.stdout)
	pattern = rf"PING \b{re.escape(ip)}\b \(([0-9]+\.[0-9]+\.[0-9]+\.[0-9]+)\)"
	ip0 = re.match(pattern, result.stdout)
	return ip0

ip0 = try_ping(my_IP)

if ip0 is None:
	if my_IP == 'yky.myddns.me':
		my_IP = 'cv7b.myddns.me'
	else:
		my_IP = 'yky.myddns.me'
	if args.verbose: print("*** Trying the other IP:", my_IP)
	ip0 = try_ping(my_IP)

if ip0 is not None:
	ip1 = ip0.group(1)
else:
	ip1 = '** FAIL **'
if args.verbose: print("PING", my_IP, ip1)

# check if it is same as ifconfig.me
result2 = subprocess.run(['curl', 'ifconfig.me'], capture_output=True, text=True, timeout=5)
ip2 = result2.stdout
if args.verbose: print("curl ifconfig.me =", ip2)

def sweep(freq1, freq2, duration, steps):
	for i in range(0,steps):
		freq = freq1 + (freq2 - freq1) * i/steps
		b.play(freq)
		time.sleep(duration / steps)

if ip1 == ip2:
	b = TonalBuzzer(22)
	for i in [1,2,3,4,5]:
		b.play(880.0)
		time.sleep(0.05)
		b.play(220.0)
		time.sleep(0.05)
	b.stop()
else:
	b = TonalBuzzer(22)
	for i in [1,2,3,4,5]:
		sweep(400,800,0.3,30)
		sweep(800,400,0.3,30)
	b.stop()
 
