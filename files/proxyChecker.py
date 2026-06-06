import threading
import queue
import requests

q = queue.Queue()
valid_proxies_q = queue.Queue()
lock = threading.Lock()

with open("proxies.txt", "r") as f:
    for p in f.read().splitlines():
        if p:
            q.put(p)

def checkProxies():
    while True:
        try:
            proxy = q.get_nowait()
        except queue.Empty:
            return

        try:
            res = requests.get(
                "http://ipinfo.io/json",
                proxies={"http": proxy, "https": proxy},
                timeout=5
            )

            if res.status_code == 200:
                with lock:
                    valid_proxies_q.put(proxy)
                print(proxy)

        except requests.RequestException:
            pass
        finally:
            q.task_done()

threads = []
for _ in range(10):
    t = threading.Thread(target=checkProxies)
    t.start()
    threads.append(t)

q.join()
for t in threads:
    t.join()
