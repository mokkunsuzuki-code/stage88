# qkd88_client.py
# Stage88: UDP + ACK + メッセージID付き 量子鍵セキュア通信（送信側）

import socket
import time
from crypto_utils import xor_bytes as xor_encrypt

KEY_FILE = "final_key.bin"
HOST = "127.0.0.1"
PORT = 5000

TIMEOUT = 2.0        # ACK を待つ秒数
RETRY_LIMIT = 3      # 再送回数の上限


def load_key() -> bytes:
    """QKDで生成した最終鍵を読み込む"""
    with open(KEY_FILE, "rb") as f:
        return f.read()


def main():
    key = load_key()

    # 送信するメッセージ一覧
    messages = [
        "This is message #1 from Alice (Stage88).",
        "This is message #2 from Alice (Stage88).",
        "This is message #3 from Alice (Stage88).",
    ]

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(TIMEOUT)

    try:
        for msg_id, text in enumerate(messages, start=1):
            # "msg_id:本文" という形式で組み立て
            plain = f"{msg_id}:{text}".encode("utf-8")
            encrypted = xor_encrypt(plain, key)

            delivered = False

            for attempt in range(1, RETRY_LIMIT + 1):
                # 送信
                print(f"[Alice] Sending #{msg_id} (try {attempt}) ...")
                sock.sendto(encrypted, (HOST, PORT))

                try:
                    # ACK待ち
                    ack_data, _ = sock.recvfrom(1024)
                    ack_plain = xor_encrypt(ack_data, key)

                    try:
                        ack_text = ack_plain.decode("utf-8")
                    except UnicodeDecodeError:
                        print("[Alice] ⚠ ACKの復号に失敗しました（文字として読めない）")
                        continue

                    expected_ack = f"ACK:{msg_id}"
                    if ack_text == expected_ack:
                        print(f"[Alice] ✅ ACK for #{msg_id} received.")
                        delivered = True
                        break
                    else:
                        print(f"[Alice] ⚠ 予期しないACK: {ack_text!r}")
                        # もう一度送ってみる
                except socket.timeout:
                    print(f"[Alice] ⏱ Timeout waiting ACK for #{msg_id} (try {attempt})")
                    time.sleep(1)

            if not delivered:
                print(f"[Alice] ❌ Failed to deliver message #{msg_id} after {RETRY_LIMIT} tries")

        print("\n[Alice] Finished sending all messages.")

    finally:
        sock.close()


if __name__ == "__main__":
    main()
