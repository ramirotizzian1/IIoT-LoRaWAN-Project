import socket
import time
import json
import random

GATEWAY_MAC = bytes.fromhex("aabbccddeeff0000") # 8 bytes MAC
SERVER_IP = "127.0.0.1"
SERVER_PORT = 1700

def send_push_data(sock):
    # Semtech UDP Packet Forwarder PUSH_DATA Protocol (v2)
    # byte 0: protocol version (2)
    # byte 1-2: random token
    # byte 3: PUSH_DATA identifier (0)
    # byte 4-11: Gateway MAC
    # byte 12-end: JSON payload
    
    token = random.randbytes(2)
    
    stat_payload = {
        "stat": {
            "time": time.strftime("%Y-%m-%d %H:%M:%S GMT", time.gmtime()),
            "rxnb": random.randint(10, 50),
            "rxok": random.randint(10, 45),
            "rxfw": random.randint(10, 40),
            "ackr": 100.0,
            "dwnb": random.randint(0, 10),
            "txnb": random.randint(0, 5)
        }
    }
    
    json_str = json.dumps(stat_payload).encode('utf-8')
    
    packet = bytes([0x02]) + token + bytes([0x00]) + GATEWAY_MAC + json_str
    
    sock.sendto(packet, (SERVER_IP, SERVER_PORT))
    print(f"[*] Enviado paquete de estadísticas (PUSH_DATA) del Gateway {GATEWAY_MAC.hex()} al puerto {SERVER_PORT}")

if __name__ == "__main__":
    print(f"Iniciando emulador básico de Gateway Semtech UDP apuntando a {SERVER_IP}:{SERVER_PORT}")
    print(f"ID del Gateway a registrar en ChirpStack: {GATEWAY_MAC.hex()}")
    print("Presiona Ctrl+C para detener.")
    
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    
    try:
        while True:
            send_push_data(sock)
            time.sleep(10)
    except KeyboardInterrupt:
        print("\nEmulador detenido.")
