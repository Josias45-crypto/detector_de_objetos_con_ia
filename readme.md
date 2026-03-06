🎯 Detector de Objetos con IA
Sistema de detección de objetos en tiempo real usando inteligencia artificial. Captura imágenes desde una cámara web, las analiza con un modelo entrenado en Teachable Machine y guarda las detecciones automáticamente en una base de datos en la nube con Supabase.

📋 Descripción del Proyecto
Este proyecto tiene dos versiones:

Versión Web (index.html) — corre en el navegador, no requiere instalación adicional
Versión Python (detector.py) — corre en la terminal con mayor control y velocidad

El sistema detecta objetos en tiempo real y cuando la confianza supera el 85%, guarda automáticamente en la base de datos la clase detectada, el porcentaje de confianza, la fecha y la hora.
Clases entrenadas

Persona
Encendedor
Lapicero
Cuter


🖥️ Requisitos
Sistema operativo

Linux (probado en Arch Linux)
Windows 10/11

Software necesario

Python 3.10 (se recomienda usar Conda)
Node.js (para Live Server en versión web)
Git


⚙️ Instalación
1. Clonar el repositorio
bashgit clone https://github.com/tu-usuario/tu-repositorio.git
cd tu-repositorio
2. Instalar Miniconda (recomendado para Linux)
bashwget https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh
bash Miniconda3-latest-Linux-x86_64.sh
source ~/.bashrc
3. Crear el entorno virtual con Python 3.10
bashconda create -n detector python=3.10
conda activate detector

⚠️ En Arch Linux es obligatorio usar Conda porque el sistema trae Python 3.14 que es incompatible con TensorFlow.

4. Instalar las dependencias
bashpip install opencv-python tensorflow==2.15.0 numpy Pillow supabase
5. Agregar los archivos del modelo
Descarga tu modelo desde Teachable Machine y coloca estos archivos en la raíz del proyecto:
keras_model.h5
labels.txt

🚀 Cómo Usar
Versión Python
Activa el entorno y corre el detector:
bashconda activate detector
python detector.py

Se abre una ventana con la cámara en vivo
Si la confianza supera el 60% aparece el nombre del objeto en pantalla
Si supera el 85% se guarda automáticamente en Supabase
Presiona Q para cerrar

Versión Web

Instala la extensión Live Server en VS Code
Click derecho en index.html → Open with Live Server
En el campo URL escribe ./ y click en Iniciar


⚠️ No abras el index.html con doble click — necesitas un servidor local para que la cámara funcione.


🗄️ Base de Datos Supabase
Las detecciones se guardan automáticamente en Supabase cuando la confianza es ≥ 85%.
Crear la tabla
Ve al SQL Editor de Supabase y ejecuta:
sqlCREATE TABLE detecciones2 (
  id          BIGSERIAL PRIMARY KEY,
  clase       TEXT NOT NULL,
  confianza   FLOAT NOT NULL,
  fecha       DATE NOT NULL,
  hora        TIME NOT NULL,
  camara      TEXT DEFAULT 'laptop',
  creado_en   TIMESTAMPTZ DEFAULT NOW()
);
Configurar las credenciales
En detector.py edita estas líneas con tus datos:
pythonSUPABASE_URL = "https://tu-proyecto.supabase.co"
SUPABASE_KEY = "sb_publishable_tu_clave_aqui"
Ver los datos guardados
sqlSELECT * FROM detecciones2 ORDER BY creado_en DESC;

📁 Estructura de Archivos
Proyeto_ia/
├── detector.py          # Script principal de detección (Python)
├── index.html           # Versión web del detector
├── keras_model.h5       # Modelo entrenado (no incluido en el repo)
├── labels.txt           # Nombres de las clases (no incluido en el repo)
├── README.md            # Este archivo
└── web/
    ├── model.json       # Modelo para versión web
    ├── metadata.json    # Metadatos del modelo
    └── weights.bin      # Pesos del modelo

⚠️ Los archivos del modelo (keras_model.h5, weights.bin) no se incluyen en el repositorio por su tamaño. Debes entrenar y exportar tu propio modelo desde Teachable Machine.


🔧 Configuración del Detector
En detector.py puedes ajustar estos parámetros:
pythonCONFIDENCE_THRESHOLD = 0.6   # Umbral para mostrar en pantalla (60%)
SAVE_THRESHOLD       = 0.85  # Umbral para guardar en BD (85%)
IGNORAR_GUARDADO     = []    # Clases que no se guardan en BD

🛠️ Tecnologías Usadas

Teachable Machine — entrenamiento del modelo
TensorFlow 2.15 — motor de IA
OpenCV — captura de cámara y visualización
Supabase — base de datos en la nube
Miniconda — gestión de entornos Python


📝 Notas

Entrena con mínimo 150-200 fotos por clase para mejor precisión
Usa fondos, iluminaciones y ángulos variados al grabar
Agrega una clase "Ninguno" para reducir falsas detecciones
Usa siempre la misma cámara para entrenar y detectar