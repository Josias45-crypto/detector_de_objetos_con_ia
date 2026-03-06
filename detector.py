import os
import cv2
import numpy as np
import time
from datetime import datetime
from tensorflow.keras.models import load_model
from PIL import Image
from supabase import create_client

# Esto le dice a OpenCV que use X11 en lugar de Wayland (necesario en Arch Linux)
os.environ["QT_QPA_PLATFORM"] = "xcb"

# ── Configuración ──────────────────────────────────────────────
MODEL_PATH  = "keras_model.h5"
LABELS_PATH = "labels.txt"
IMG_SIZE    = 224
CONFIDENCE_THRESHOLD = 0.6
SAVE_THRESHOLD       = 0.85
IGNORAR_GUARDADO     = []

# ── Supabase ───────────────────────────────────────────────────
SUPABASE_URL = "https://edsssndcnfkgpnxldccn.supabase.co"
SUPABASE_KEY = "sb_publishable_vVfwZyNty4cAvZJ8M3wq_Q_U-J8MDce"
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

def guardar_deteccion(clase, confianza):
    ahora = datetime.now()
    try:
        supabase.table("detecciones2").insert({
            "clase":     clase,
            "confianza": round(float(confianza), 4),
            "fecha":     ahora.strftime("%Y-%m-%d"),
            "hora":      ahora.strftime("%H:%M:%S"),
            "camara":    "laptop",
        }).execute()
        print(f"[DB] Guardado: {clase} {confianza*100:.1f}% — {ahora.strftime('%H:%M:%S')}")
    except Exception as e:
        print(f"[DB ERROR] {e}")

# ── Cargar modelo y etiquetas ──────────────────────────────────
model = load_model(MODEL_PATH, compile=False)

with open(LABELS_PATH, "r") as f:
    labels = [line.strip().split(" ", 1)[1] if " " in line.strip() else line.strip()
              for line in f.readlines()]

print(f"✅ Modelo cargado — {len(labels)} clases: {labels}")

# ── Abrir cámara ───────────────────────────────────────────────
def abrir_camara():
    for idx in [0, 1, 2, 3]:
        print(f"🔍 Probando cámara /dev/video{idx}...")
        cap = cv2.VideoCapture(idx)
        if not cap.isOpened():
            cap.release()
            continue
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        time.sleep(0.5)
        for _ in range(20):
            cap.read()
        for _ in range(10):
            ret, frame = cap.read()
            if ret and frame is not None and frame.mean() > 1.0:
                print(f"✅ Cámara OK: /dev/video{idx}")
                return cap
        cap.release()
    return None

# ── Llamar a la función para abrir la cámara ──────────────────
# Aquí es donde realmente se abre la cámara y se guarda en 'cap'
cap = abrir_camara()
if cap is None:
    print("❌ No se pudo abrir la cámara.")
    exit()

# ── Funciones ──────────────────────────────────────────────────
def preprocess(frame):
    img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    img = Image.fromarray(img).resize((IMG_SIZE, IMG_SIZE))
    img = np.array(img, dtype=np.float32) / 127.5 - 1.0
    return np.expand_dims(img, axis=0)

# ── Loop principal ─────────────────────────────────────────────
print("🎥 Abriendo ventana... presiona Q para salir.")

cv2.namedWindow("Detector", cv2.WINDOW_NORMAL)
cv2.resizeWindow("Detector", 640, 480)
cv2.moveWindow("Detector", 100, 100)

frame_count     = 0
ultimo_guardado = ""
ultimo_tiempo   = 0

while True:
    for _ in range(2):
        ret, frame = cap.read()

    if not ret or frame is None:
        print("❌ Error leyendo frame.")
        break

    frame = cv2.flip(frame, 1)

    input_data = preprocess(frame)
    preds      = model.predict(input_data, verbose=0)[0]
    top_idx    = int(np.argmax(preds))
    top_conf   = preds[top_idx]
    top_clase  = labels[top_idx]

    # Mostrar nombre si supera el 60%
    if top_conf >= CONFIDENCE_THRESHOLD:
        texto = f"{top_clase.upper()}  {top_conf*100:.0f}%"
        cv2.putText(frame, texto, (20, 60),
                    cv2.FONT_HERSHEY_DUPLEX, 1.6, (0, 0, 0), 6, cv2.LINE_AA)
        cv2.putText(frame, texto, (20, 60),
                    cv2.FONT_HERSHEY_DUPLEX, 1.6, (0, 255, 70), 2, cv2.LINE_AA)

    # Guardar en BD si supera 85% y no está en la lista de ignorados
    ahora = time.time()
    if (top_conf >= SAVE_THRESHOLD and
            top_clase not in IGNORAR_GUARDADO and
            (top_clase != ultimo_guardado or ahora - ultimo_tiempo >= 3)):
        guardar_deteccion(top_clase, top_conf)
        ultimo_guardado = top_clase
        ultimo_tiempo   = ahora

        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (frame.shape[1], frame.shape[0]), (0, 255, 70), -1)
        frame = cv2.addWeighted(frame, 0.85, overlay, 0.15, 0)
        cv2.putText(frame, "GUARDADO EN BD", (20, frame.shape[0]-20),
                    cv2.FONT_HERSHEY_PLAIN, 1.2, (0, 255, 70), 2, cv2.LINE_AA)

    cv2.imshow("Detector", frame)

    frame_count += 1
    if frame_count == 1:
        cv2.moveWindow("Detector", 640, 300)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
print("👋 Cerrado.")
