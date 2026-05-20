# server_simple.py
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
import uvicorn
import zipfile
import io
import os
from datetime import datetime

app = FastAPI()

UPLOAD_ROOT = "received_folders"
os.makedirs(UPLOAD_ROOT, exist_ok=True)

@app.websocket("/ws")
async def receiver(websocket: WebSocket):
    await websocket.accept()
    print("Клиент подключился")
    try:
        while True:
            # Ожидаем текстовое сообщение с именем папки
            text_data = await websocket.receive_text()
            if text_data.startswith("FOLDER:"):
                folder_name = text_data[7:].strip()
                if not folder_name:
                    folder_name = f"upload_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                print(f"Получена команда на приём папки: {folder_name}")

                # Принимаем бинарные данные архива
                binary_data = await websocket.receive_bytes()
                print(f"Получен архив размером {len(binary_data)} байт")

                # Сохраняем архив во временный файл
                temp_zip = f"temp_{folder_name}.zip"
                with open(temp_zip, "wb") as f:
                    f.write(binary_data)

                # Распаковываем в целевую папку
                target_dir = os.path.join(UPLOAD_ROOT, folder_name)
                os.makedirs(target_dir, exist_ok=True)
                with zipfile.ZipFile(temp_zip, 'r') as zip_ref:
                    zip_ref.extractall(target_dir)

                # Удаляем временный файл
                os.remove(temp_zip)
                print(f"Папка '{folder_name}' сохранена в {target_dir}")
                await websocket.send_text(f"Папка '{folder_name}' успешно получена.")
            else:
                # Обычное текстовое сообщение (для совместимости)
                print(f"Текстовое сообщение: {text_data}")
    except WebSocketDisconnect:
        print("Клиент отключился")
    except Exception as e:
        print(f"Ошибка при приёме папки: {e}")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=12345)