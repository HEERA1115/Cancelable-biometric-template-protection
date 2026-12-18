import cv2, json, os, hashlib, secrets
import numpy as np
from crypto_utils import load_master_key, encrypt_template, decrypt_template


DB_FILE = "database.json"
SECRET_FILE = "secrets.json"
THRESHOLD = 0.35

detector = cv2.FaceDetectorYN.create("models/yunet.onnx", "", (320, 320))
recognizer = cv2.FaceRecognizerSF.create("models/sface.onnx", "")
master_key = load_master_key()

def load_json(path, default):
    if os.path.exists(path):
        with open(path) as f: return json.load(f)
    return default

def save_json(path, data):
    with open(path, "w") as f: json.dump(data, f, indent=2)

def transform(embedding, secret):
    rng = np.random.default_rng(secret)
    matrix = rng.standard_normal((128, 64))
    projected = embedding @ matrix
    return (projected / np.linalg.norm(projected)).astype(np.float32)

def capture_embedding():
    cap = cv2.VideoCapture(0)
    print("Liveness: thalaya LEFT apram RIGHT thirupu, apram SPACE press pannu")
    embedding = None
    seen_left = False
    seen_right = False
    while True:
        ok, frame = cap.read()
        if not ok: break
        h, w = frame.shape[:2]
        detector.setInputSize((w, h))
        _, faces = detector.detect(frame)
        if faces is not None:
            x, y, fw, fh = faces[0][:4].astype(int)
            nose_x = faces[0][8]
            ratio = (nose_x - x) / fw
            if ratio < 0.42: seen_left = True
            if seen_left and ratio > 0.58: seen_right = True
            live = seen_left and seen_right
            color = (0, 255, 0) if live else (0, 0, 255)
            cv2.rectangle(frame, (x, y), (x+fw, y+fh), color, 2)
            msg = "LIVE - press SPACE" if live else "Turn your head left-right"
            cv2.putText(frame, msg, (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
        cv2.imshow("Capture", frame)
        key = cv2.waitKey(1) & 0xFF
        if key == ord(' ') and faces is not None:
            if not (seen_left and seen_right):
                print("LIVENESS FAILED: movement illa, photo va irukalaam")
                break
            aligned = recognizer.alignCrop(frame, faces[0])
            embedding = recognizer.feature(aligned).flatten()
            embedding = embedding / np.linalg.norm(embedding)
            print("Liveness passed")
            break
        if key == ord('q'):
            break
    cap.release(); cv2.destroyAllWindows()
    return embedding

def enroll(name):
    db = load_json(DB_FILE, {"users": {}, "revoked": []})
    secret_store = load_json(SECRET_FILE, {})
    embedding = capture_embedding()
    if embedding is None: return
    secret = secrets.randbelow(10**9)
    template = transform(embedding, secret)
    record = encrypt_template(template, master_key)
    record["version"] = db["users"].get(name, {}).get("version", 0) + 1
    record["template_id"] = hashlib.sha256(record["ciphertext"].encode()).hexdigest()[:16]
    db["users"][name] = record
    secret_store[name] = secret
    save_json(DB_FILE, db); save_json(SECRET_FILE, secret_store)
    print(f"Enrolled {name}, template v{record['version']}, id {record['template_id']}")

def verify(name):
    db = load_json(DB_FILE, {"users": {}, "revoked": []})
    secret_store = load_json(SECRET_FILE, {})
    if name not in db["users"]:
        print("User illa"); return
    record = db["users"][name]
    if record["template_id"] in db["revoked"]:
        print("REJECTED: revoked template"); return
    embedding = capture_embedding()
    if embedding is None: return
    probe = transform(embedding, secret_store[name])
    stored = decrypt_template(record, master_key)
    score = float(probe @ stored)
    print("Score:", round(score, 4))
    print("ACCESS GRANTED" if score > THRESHOLD else "ACCESS DENIED")

def revoke(name):
    db = load_json(DB_FILE, {"users": {}, "revoked": []})
    if name not in db["users"]:
        print("User illa"); return
    old_id = db["users"][name]["template_id"]
    db["revoked"].append(old_id)
    save_json(DB_FILE, db)
    print("Revoked template:", old_id)
    print("Ipo pudhu template ku marupadiyum capture pannu")
    enroll(name)

while True:
    print("\n1 Enroll  2 Verify  3 Revoke+Reissue  4 Show Database  5 Exit")
    choice = input("Choice: ").strip()
    if choice == "1": enroll(input("Name: ").strip())
    elif choice == "2": verify(input("Name: ").strip())
    elif choice == "3": revoke(input("Name: ").strip())
    elif choice == "4":
        print(json.dumps(load_json(DB_FILE, {}), indent=2)[:800])
    elif choice == "5": break