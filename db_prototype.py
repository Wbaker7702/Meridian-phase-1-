import psycopg2, json, threading, time, redis
from datetime import datetime, timezone

url = input("\nPaste your exact Upstash rediss:// URL:\n> ").strip()
redis_client = redis.Redis.from_url(url, decode_responses=True)

def generate_sap_payload(event):
    rev = 0.008 * min(float(event['stream_duration']) / 180, 1.0)
    return {"d": {"TrackID": event['track_id'], "LabelShare": str(round(rev * 0.5, 5)), "TransactionDate": datetime.now(timezone.utc).isoformat()}}

def save_log_locally(payload):
    with open("sap_integration_logs.json", "a") as f:
        f.write(json.dumps(payload) + "\n")

def producer():
    print("\n[Producer] Firing 100 concurrent streams...")
    # Pipeline batches commands to stress-test the network concurrently
    pipe = redis_client.pipeline()
    for i in range(100):
        pipe.xadd("playback-events", {"track_id": f"trk_10{i}", "user_tier": "premium", "stream_duration": "145"})
    pipe.execute()
    print("[Producer] Batch routed successfully.")

def consumer():
    print("[Consumer] Listening for edge streams...")
    last_id = "$"
    count = 0
    
    # Keep listening until we catch all 100 streams
    while count < 100:
        streams = redis_client.xread({"playback-events": last_id}, block=5000)
        if not streams:
            break # Exit if the queue goes quiet for 5 seconds
            
        for stream_name, messages in streams:
            for message_id, event_dict in messages:
                save_log_locally(generate_sap_payload(event_dict))
                last_id = message_id # Update the tracker
                count += 1
                
    print(f"[Consumer] Processed {count} streams. Logs appended to sap_integration_logs.json")

if __name__ == '__main__':
    threading.Thread(target=consumer).start()
    time.sleep(1)
    threading.Thread(target=producer).start()
