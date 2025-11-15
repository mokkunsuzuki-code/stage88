# Stage87 → Stage88: UDP + ACK + メッセージID付き 量子鍵セキュア通信

## 概要

このステージでは、QKD（量子鍵配送）で生成した最終鍵 `final_key.bin` を使って、

- UDP 通信
- ACK による到達確認
- **メッセージID（連番）による順番保証**

を組み合わせた、**簡易プロトコルレベルのセキュア通信**を実装しています。

暗号そのものは XOR 方式ですが、鍵は QKD 由来の乱数鍵を利用することで、
**「量子鍵を使った安全な通信プロトコル」**のミニ版になっています。

---

## フォルダ構成

```text
stage88/
├── crypto_utils.py      # XOR暗号ユーティリティ（Stage86からコピー）
├── final_key.bin        # QKDで生成した最終鍵（Stage86からコピー）
├── qkd88_client.py      # 送信側（Alice）
├── qkd88_server.py      # 受信側（Bob）
└── README.md
仕組み
1. メッセージID付き平文
クライアント側では、平文を以下の形式にしてから暗号化します。

text
コードをコピーする
msg_id:本文

例）"1:This is message #1 from Alice (Stage88)."
msg_id は 1, 2, 3, ... の連番

受信側は : で分割して ID と内容を取り出します。

2. 暗号化と復号
crypto_utils.py に定義された xor_bytes を使用

鍵は final_key.bin から読み込み

python
コードをコピーする
from crypto_utils import xor_bytes

encrypted = xor_bytes(plain_bytes, key)
decrypted = xor_bytes(encrypted, key)  # 同じ関数で復号
3. ACK による到達確認
サーバーはメッセージ受信後、同じ鍵で暗号化した ACK:msg_id を返信

クライアントは復号して ACK:{msg_id} と一致するかチェック

タイムアウトした場合は再送（最大3回）

これにより、

パケットが落ちた場合 → 再送

同じメッセージが重複して届いた場合 → サーバー側で ID を見て重複を無視

最後に、ID順にソートしてメッセージを表示

することで「順番の保証」まで実現しています。

実行方法
1. 前提
crypto_utils.py と final_key.bin を Stage86 からコピーしておく

Python 3.10 以上がインストール済み

2. サーバー起動（Bob側）
ターミナル1（または VSCode のターミナル1）で：

bash
コードをコピーする
cd ~/Desktop/test/stage88
python qkd88_server.py
[Bob] Listening on UDP port 5000 ... と表示されたら待ち受けOKです。

3. クライアント起動（Alice側）
別のターミナル（タブ2など）で：

bash
コードをコピーする
cd ~/Desktop/test/stage88
python qkd88_client.py
コンソールにはおおよそ次のような流れが表示されます。

Alice側：

Sending #1 (try 1) ...

ACK for #1 received.

Bob側：

Received #1: This is message #1 from Alice (Stage88).

Sent ACK for #1

最後に Bob 側で受信結果が ID 順に表示されます。

学習ポイント
UDP の上に 「自分で作った信頼性プロトコル」 を載せる感覚

QKD の鍵を 実際のメッセージプロトコルに統合する 方法

メッセージID・ACK・再送・順序保証など、実用システムの最小構成

Stage86, 87 で作った基礎を土台に、
Stage88 では 「プロトコルとしての形」 が見え始めるステージになっています。