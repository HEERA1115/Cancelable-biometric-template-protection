import os
import base64
import numpy as np
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

MASTER_KEY_FILE = "master.key"

def load_master_key():
    if os.path.exists(MASTER_KEY_FILE):
        with open(MASTER_KEY_FILE, "rb") as f:
            return f.read()
    key = AESGCM.generate_key(bit_length=256)
    with open(MASTER_KEY_FILE, "wb") as f:
        f.write(key)
    print("New master key created (idhu dhaan namma KMS substitute)")
    return key

def encrypt_template(template, master_key):
    dek = AESGCM.generate_key(bit_length=256)
    nonce = os.urandom(12)
    ciphertext = AESGCM(dek).encrypt(nonce, template.astype(np.float32).tobytes(), None)

    wrap_nonce = os.urandom(12)
    wrapped_dek = AESGCM(master_key).encrypt(wrap_nonce, dek, None)

    return {
        "nonce": base64.b64encode(nonce).decode(),
        "ciphertext": base64.b64encode(ciphertext).decode(),
        "wrap_nonce": base64.b64encode(wrap_nonce).decode(),
        "wrapped_dek": base64.b64encode(wrapped_dek).decode(),
    }

def decrypt_template(record, master_key):
    dek = AESGCM(master_key).decrypt(
        base64.b64decode(record["wrap_nonce"]),
        base64.b64decode(record["wrapped_dek"]), None)
    data = AESGCM(dek).decrypt(
        base64.b64decode(record["nonce"]),
        base64.b64decode(record["ciphertext"]), None)
    return np.frombuffer(data, dtype=np.float32).copy()

if __name__ == "__main__":
    master_key = load_master_key()
    template = np.random.default_rng(1).standard_normal(64).astype(np.float32)
    template /= np.linalg.norm(template)

    record = encrypt_template(template, master_key)
    print("Database la save aagardhu:")
    for k, v in record.items():
        print(k, ":", v[:50] + "...")

    recovered = decrypt_template(record, master_key)
    print("Recovered match:", np.allclose(template, recovered))

    wrong_key = AESGCM.generate_key(bit_length=256)
    try:
        decrypt_template(record, wrong_key)
        print("Wrong key: decrypt aayiduchu (BAD)")
    except Exception:
        print("Wrong key: decrypt fail (GOOD)")