import miniupnpc

def open_port(local_ip, port):
    """Пробрасывает порт на роутере с помощью UPnP"""
    u = miniupnpc.UPnP()
    u.discoverdelay = 200
    u.discover()
    u.selectigd()
    u.addportmapping(port, 'TCP', local_ip, port, 'MyMessenger', '')
    print(f"Порт {port} проброшен на {local_ip}")

if __name__ == "__main__":
    # Замени на свой локальный IP
    LOCAL_IP = "192.168.0.107"
    PORT = 12345
    open_port(LOCAL_IP, PORT)