# client_simple.py
import asyncio
import websockets
import zipfile
import io
import os

async def send_folder(ws, folder_path):
    """
    Отправляет папку на сервер.
    folder_path - путь к папке, которую нужно отправить.
    """
    if not os.path.isdir(folder_path):
        print(f"Ошибка: '{folder_path}' не является папкой.")
        return

    folder_name = os.path.basename(os.path.normpath(folder_path))

    # Архивируем папку в памяти
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(folder_path):
            for file in files:
                full_path = os.path.join(root, file)
                arcname = os.path.relpath(full_path, start=folder_path)
                zf.write(full_path, arcname)
    zip_bytes = zip_buffer.getvalue()
    print(f"Папка '{folder_name}' упакована, размер архива: {len(zip_bytes)} байт")

    # Отправляем команду с именем папки
    await ws.send(f"FOLDER:{folder_name}")
    # Отправляем бинарные данные архива
    await ws.send(zip_bytes)
    print(f"Папка '{folder_name}' отправлена, ожидание ответа...")
    # Получаем подтверждение от сервера
    response = await ws.recv()
    print(f"Ответ сервера: {response}")

async def main():
    SERVER_IP = "192.168.0.107"   # замените на нужный IP
    PORT = 12345
    uri = f"ws://{SERVER_IP}:{PORT}/ws"

    try:
        async with websockets.connect(uri) as ws:
            print(f"Подключены к {uri}. Команды: send <путь> | любое сообщение | exit")
            loop = asyncio.get_event_loop()
            while True:
                message = await loop.run_in_executor(None, input, "> ")
                if message.lower() == "exit":
                    break
                elif message.lower().startswith("send "):
                    folder_to_send = message[5:].strip()
                    await send_folder(ws, folder_to_send)
                else:
                    await ws.send(message)
    except Exception as e:
        print(f"Ошибка: {e}")

if __name__ == "__main__":
    asyncio.run(main())