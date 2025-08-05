# locustfile.py
import asyncio
import json
import threading
import websockets
from locust import HttpLocust, TaskSet, task, HttpUser, between

from app.api.v1.endpoints.tas_conversation import manager


class UserManager(HttpUser):
    wait_time = between(1, 3)

    @task
    def get_friends(self):
        self.client.get("/friends")

    dto = {"message": {"id": "1753940586659", "conversation_id": 2, "sender_id": 3, "content": "file received",
                       "timestamp": "2025-07-31T05:43:06.658Z", "type": "text"}}



    @task
    def websocket_task(self):
        try:
            while True:
                asyncio.run(self._ws_test())
        except Exception as e:
            print(f"WebSocket Exception: {e}")

    async def _ws_test(self):
        uri = "ws://localhost:5000/ws/1/1"
        async with websockets.connect(uri) as ws:
            while True:
                await manager.send_message(
                    1,
                    1,
                    json.dumps({
                        "type": "message",
                        "message": self.dto["message"]
                    })
                )
                await ws.recv()

