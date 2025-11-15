# qkd88_server.py
# Stage88: UDP + ACK + メッセージID付き 量子鍵セキュア通信（受信側）

import socket
from crypto_utils import xor_bytes as xor_decrypt

KEY_FILE = "final_key.bin"
HOST = "0.0.0.0"
PORT = 5000
BUFFER_SIZE = 4096

# 何件受信したら終了するか（デモ用）
TOTAL_MESSAGES = 3


def load_key() -> bytes:
    """QKDで生成した最終鍵を読み込む"""
    with open(KEY_FILE, "rb") as f:
        return f.read()


def main():
    key = load_key()

    # UDPソケット作成 & 待ち受け開始
    server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server.bind((HOST, PORT))
    print(f"[Bob] Listening on UDP port {PORT} ...")

    # 受信したメッセージを {msg_id: text} で保存
    received_messages = {}

    try:
        while len(received_messages) < TOTAL_MESSAGES:
            # 暗号化されたデータを受信
            data, addr = server.recvfrom(BUFFER_SIZE)

            # 復号
            decrypted = xor_decrypt(data, key)

            try:
                decoded = decrypted.decode("utf-8")
            except UnicodeDecodeError:
                print("[Bob] ⚠ 復号したけど文字として読めません（鍵/データ不整合の可能性）")
                continue

            # "msg_id:本文" の形式をパース
            if ":" not in decoded:
                print(f"[Bob] ⚠ 不正な形式のメッセージ: {decoded!r}")
                continue

            msg_id_str, msg_text = decoded.split(":", 1)

            try:
                msg_id = int(msg_id_str)
            except ValueError:
                print(f"[Bob] ⚠ msg_id が数値ではありません: {msg_id_str!r}")
                continue

            print(f"[Bob] Received #{msg_id}: {msg_text} from {addr}")

            # まだ保存していないIDだけ保存（重複受信は無視）
            if msg_id not in received_messages:
                received_messages[msg_id] = msg_text
            else:
                print(f"[Bob] （情報）#{msg_id} はすでに受信済みのため保存しません")

            # ACK を返す
            ack_plain = f"ACK:{msg_id}".encode("utf-8")
            ack_encrypted = xor_decrypt(ack_plain, key)
            server.sendto(ack_encrypted, addr)
            print(f"[Bob] Sent ACK for #{msg_id}")

        # ここまで来たら、全部そろったので順番に表示
        print("\n[Bob] ✅ All messages received. Ordered result:")
        for mid in sorted(received_messages.keys()):
            print(f"  #{mid}: {received_messages[mid]}")

    except KeyboardInterrupt:
        print("\n[Bob] KeyboardInterrupt: shutting down server...")
    finally:
        server.close()


if __name__ == "__main__":
    main()
