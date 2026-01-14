# Nitowarden 🔐

**Gestor de contraseñas local y seguro** construido con Python, PySide6 y SQLite.

![Python](https://img.shields.io/badge/python-3.11+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Platform](https://img.shields.io/badge/platform-Linux%20%7C%20Windows%20%7C%20macOS-lightgrey.svg)

## 🌟 Características

### Seguridad de Nivel Militar
- **Cifrado AES-256-GCM**: Estándar militar (NSA Suite B)
- **Argon2id**: Derivación de clave resistente a ataques GPU/ASIC
  - 4 iteraciones
  - 128 MB de memoria
  - Superior a PBKDF2 usado por Bitwarden/1Password
- **Autenticación integrada**: AEAD (Authenticated Encryption with Associated Data)
- **Zero-knowledge**: Tus datos nunca salen de tu dispositivo

### Múltiples Bóvedas
- ✅ Crea bóvedas ilimitadas en cualquier ubicación
- ✅ Bóveda personal, de trabajo, familiar, etc.
- ✅ Portabilidad: Guarda bóvedas en USB cifrado
- ✅ Lista de bóvedas recientes para acceso rápido

### Tipos de Entrada Soportados
1. **Inicio de Sesión**: Usuario, contraseña, URL
2. **Claves API**: Nombre, clave, endpoint/proyecto
3. **Tarjetas de Pago**: Titular, número, CVV, caducidad, web del banco

### Interfaz en Español
- Completamente traducida al español
- Interfaz oscura moderna
- Copiar contraseñas al portapapeles con un clic

## 📋 Requisitos

- **Python**: 3.11 o superior
- **Conda**: Anaconda o Miniconda (recomendado)
- **Sistema Operativo**: Linux, Windows, macOS

## 🚀 Instalación

### 1. Clonar el Repositorio
```bash
git clone https://github.com/tuusuario/nitowarden.git
cd nitowarden
```

### 2. Ejecutar el Script de Inicio

#### Linux/macOS
```bash
chmod +x run.sh
./run.sh
```

#### Windows
```cmd
run.bat
```

El script automáticamente:
- Crea un entorno Conda llamado `nitowarden`
- Instala Python 3.11
- Instala todas las dependencias
- Ejecuta la aplicación

## 📖 Uso

### Primera Ejecución

1. **Selector de Bóveda**: Aparecerá una ventana para crear tu primera bóveda
   - Pulsa "Nueva Bóveda..."
   - Elige un nombre (ej: "Personal")
   - Selecciona la ubicación donde guardarla

2. **Contraseña Maestra**: Se te pedirá crear una contraseña maestra
   - **IMPORTANTE**: Esta es la única forma de acceder a tus datos
   - **No hay recuperación**: Si la pierdes, los datos son irrecuperables
   - **Recomendación**: Mínimo 16 caracteres con letras, números y símbolos

3. **Gestión de Entradas**:
   - Pulsa "+ Nuevo Item"
   - Selecciona el tipo (Login, API Key, Tarjeta)
   - Rellena los campos
   - Pulsa "Guardar"

### Múltiples Bóvedas

Puedes crear bóvedas para diferentes propósitos:

```
~/Documents/personal.db      # Bóveda personal
~/Work/trabajo.db            # Bóveda de trabajo
/media/usb/portable.db       # Bóveda portable en USB
```

Para cambiar de bóveda:
1. Cierra la aplicación
2. Ejecuta `./run.sh` o `run.bat`
3. Selecciona otra bóveda de la lista

## 🔒 Seguridad

### Comparación con Gestores Comerciales

| Característica | Nitowarden | Bitwarden | 1Password |
|----------------|------------|-----------|-----------|
| Cifrado | AES-256-GCM | AES-256-GCM | AES-256-GCM |
| KDF | Argon2id (4 iter, 128MB) | PBKDF2 (600k iter) | PBKDF2 (650k iter) |
| Resistencia GPU | ✅ Excelente | ⚠️ Moderada | ⚠️ Moderada |
| Almacenamiento | Local | Nube | Nube |
| Múltiples Bóvedas | ✅ Sí | ❌ No | ✅ Sí |
| Código Abierto | ✅ Sí | ✅ Sí | ❌ No |
| Precio | 🆓 Gratis | Freemium | Pago |

### Recomendaciones

1. **Contraseña Maestra Fuerte**: Mínimo 16 caracteres
2. **Backup Regular**: Copia tus archivos `.db` a un lugar seguro
3. **No Compartas**: Nunca compartas tu contraseña maestra
4. **Cierra Sesión**: Cierra la aplicación cuando no la uses
5. **Bóvedas Separadas**: Usa bóvedas diferentes para contextos diferentes

## 🛠️ Estructura del Proyecto

```
nitowarden/
├── main.py                 # Punto de entrada
├── config.py              # Gestión de configuración
├── requirements.txt       # Dependencias Python
├── run.sh                 # Script de inicio (Linux/macOS)
├── run.bat                # Script de inicio (Windows)
├── core/
│   ├── security.py        # Cifrado AES-GCM + Argon2id
│   └── database.py        # Gestión SQLite
└── gui/
    ├── vault_selector.py  # Selector de bóvedas
    ├── login.py           # Login/Registro
    ├── vault.py           # Ventana principal
    ├── entry_dialog.py    # Añadir/Editar entradas
    └── styles.py          # Tema oscuro
```

## 🤝 Contribuir

Las contribuciones son bienvenidas! Por favor:

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📝 Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo `LICENSE` para más detalles.

## ⚠️ Disclaimer

Este software se proporciona "tal cual", sin garantía de ningún tipo. Úsalo bajo tu propio riesgo. Siempre mantén backups de tus datos importantes.

## 🙏 Agradecimientos

- [cryptography](https://cryptography.io/) - Biblioteca de cifrado
- [PySide6](https://wiki.qt.io/Qt_for_Python) - Framework GUI
- [SQLite](https://www.sqlite.org/) - Base de datos

---

**Hecho con ❤️ para la privacidad y seguridad**
