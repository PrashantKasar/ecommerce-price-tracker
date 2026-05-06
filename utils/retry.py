import time

def retry_request(func, retries=3):
    for i in range(retries):
        try:
            return func()
        except Exception as e:
            print(f"Retry {i+1} Failes:", e)
            time.sleep(2 ** i)
    
    return []
