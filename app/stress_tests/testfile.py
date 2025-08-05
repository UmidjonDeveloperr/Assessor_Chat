import asyncio
from random import randint

import websockets
import json
import time

CONCURRENCY = 2
MESSAGES = 1000
URI = "ws://localhost:8093/ws/{conversation_id}/{user_id}"

set_counter = 0

def build_message(user_id, convo_id, i):
    return {
        "type": "message",
        "message": {
            "id": str(int(time.time() * 1000)) + str(i),
            "conversation_id": convo_id,
            "sender_id": user_id,
            "content": f"user {user_id} message {i}",
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime()),
            "type": "text"
        }
    }


async def simulate_user(user_id):
    conversation_id = 4
    uri = URI.format(conversation_id=conversation_id, user_id=user_id)

    try:
        async with websockets.connect(uri) as ws:
            for i in range(MESSAGES):
                global set_counter
                set_counter += 1
                msg = json.dumps(build_message(user_id, conversation_id, set_counter))
                await ws.send(msg)

                try:
                    await ws.recv()
                    # print(f"[User {user_id}] Response: {response}")
                except asyncio.TimeoutError:
                    print(f"[User {user_id}] Timeout waiting for response")

                #await asyncio.sleep(0.2)  # small delay between messages
            await ws.close()

    except Exception as e:
        print(f"[User {user_id}] Error: {e}")


async def main():
    print("Starting 10 users...\n")
    tasks = [simulate_user(uid) for uid in range(1, CONCURRENCY + 1)]
    await asyncio.gather(*tasks)
    print("\nDone.")


if __name__ == "__main__":
    asyncio.run(main())
