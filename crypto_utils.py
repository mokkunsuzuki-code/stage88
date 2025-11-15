# -*- coding: utf-8 -*-
"""
Stage86 共通関数:
- final_key.bin から暗号鍵・MAC鍵を導出
- XOR 暗号
- HMAC-SHA256 でメッセージ認証
"""
from pathlib import Path
from hashlib import sha256
import hmac

def load_key_auto():
    """
    final_key.bin を探してロード
    優先順位:
      1) ./final_key.bin
      2) ../stage83/final_key.bin
    """
    candidates = [Path("final_key.bin"), Path("../stage83/final_key.bin")]
    for p in candidates:
        if p.exists():
            return p.read_bytes()
    raise FileNotFoundError("final_key.bin が見つかりません。stage83 で生成した鍵を "
                            "stage86 フォルダか ../stage83 に置いてください。")

def derive_keys(master_key: bytes):
    """
    マスター鍵から暗号鍵(enc_key)とMAC鍵(mac_key)を導出
    ここではシンプルに SHA-256(master_key) を 2 つに分割
    """
    if not isinstance(master_key, (bytes, bytearray)):
        raise TypeError("master_key は bytes 型である必要があります")
    digest = sha256(master_key).digest()  # 32 バイト
    enc_key = digest[:16]
    mac_key = digest[16:]
    return enc_key, mac_key

def xor_bytes(data: bytes, key: bytes) -> bytes:
    """XOR（排他的論理和）で暗号化／復号を行う"""
    if not key:
        raise ValueError("鍵が空です")
    k = key
    return bytes(d ^ k[i % len(k)] for i, d in enumerate(data))

def make_packet(plaintext: bytes, enc_key: bytes, mac_key: bytes) -> bytes:
    """
    平文 → 暗号文 + HMAC タグ をまとめたパケットにする
    packet = ciphertext || tag(32B)
    """
    ciphertext = xor_bytes(plaintext, enc_key)
    tag = hmac.new(mac_key, ciphertext, sha256).digest()
    return ciphertext + tag

def open_packet(packet: bytes, enc_key: bytes, mac_key: bytes):
    """
    パケットを検証して平文に戻す。
    戻り値: (plaintext: bytes, valid: bool)
    """
    if len(packet) < 32:
        return b"", False
    ciphertext = packet[:-32]
    recv_tag = packet[-32:]
    calc_tag = hmac.new(mac_key, ciphertext, sha256).digest()
    valid = hmac.compare_digest(recv_tag, calc_tag)
    plaintext = xor_bytes(ciphertext, enc_key) if valid else b""
    return plaintext, valid
