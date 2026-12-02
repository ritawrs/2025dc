import asyncio, subprocess, uuid

async def start_base():
    while True:
        try:
            train_id = f"train_{uuid.uuid4().hex[:8]}"
            subprocess.run(["podman", "run", "-d", "--init", "--name", train_id,
                            "localhost/train-base:2611", "sleep", "infinity"], check=True)
            return train_id
        except subprocess.CalledProcessError:
            await asyncio.sleep(1)

async def start_iptables():
    while True:
        try:
            train_id = f"train_{uuid.uuid4().hex[:8]}"
            subprocess.run(["podman", "run", "-d", "--init", "--name", train_id, "--cap-add=NET_ADMIN", "--cap-add=NET_RAW",
                            "localhost/train-base:2611", "sh", "-c", f"nginx; sleep infinity"], check=True)
            return train_id
        except subprocess.CalledProcessError:
            await asyncio.sleep(1)
