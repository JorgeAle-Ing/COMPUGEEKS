# 💻 COMPUGEEKS - Sistema de Gestión Comercial & Punto de Venta (POS)

![Django](https://img.shields.io/badge/Django-5.0+-092E20?style=for-the-badge&logo=django&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![TailwindCSS](https://img.shields.io/badge/Tailwind_CSS-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-ES6+-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)

**COMPUGEEKS** es una plataforma web integral desarrollada para la gestión comercial, control de inventario especializado (componentes informáticos y números de serie/IMEI), punto de venta (POS), servicio técnico (RMA) y ensamblaje de computadoras a medida.

---

## 🚀 Características Principales

* **🔐 Autenticación y Control de Acceso por Roles (RBAC):**
  * Gestión de roles jerárquicos: *Administrador, Gerente, Supervisor, Cajero, Vendedor, Almacenero y Técnico*.
  * Asignación automática de permisos por grupos de Django.
  * Protección CSRF y sanitización de sesiones.

* **🏷️ Catálogo de Productos (`apps.catalog`):**
  * Organización multicategoría y gestión de marcas.
  * Control de precios base, ofertas y precios de lista.

* **📦 Inventario y Trazabilidad (`apps.inventory`):**
  * Trazabilidad exacta de stock por números de serie e IMEIs.
  * Kardex valorado e historial de movimientos.
  * Alertas de stock mínimo.

* **🖥️ Punto de Venta / POS (`apps.pos`):**
  * Interfaz rápida en tiempo real desarrollada con JavaScript.
  * Apertura, arqueo y cierre de cajas.
  * Emisión de comprobantes y ventas transaccionales atómicas (`@transaction.atomic`).

* **🛠️ Servicio Técnico y Garantías (`apps.rma`):**
  * Emisión y seguimiento de órdenes de trabajo.
  * Diagnóstico, estado de reparación y control de repuestos.

* **🧱 Armador de PCs (`apps.builder`):**
  * Módulo interactivo con verificación automática de compatibilidad entre procesador, placa madre, memorias RAM y fuentes.

* **📊 Dashboard y Analítica (`apps.dashboard`):**
  * Reportes e indicadores clave de ventas, productos más vendidos e ingresos.

---

## 🛠️ Pila Tecnológica (Tech Stack)

* **Backend:** Python 3.11+ / Django Framework 5.0
* **Frontend:** HTML5, Tailwind CSS (JIT Engine), JavaScript ES6+ (Fetch API)
* **Base de Datos:** SQLite3 (Desarrollo) / PostgreSQL (Producción)
* **Control de Versiones:** Git / GitHub

---

## 📂 Estructura del Proyecto

```text
COMPUGEEKS/
├── .venv/                  # Entorno virtual aislado
├── apps/                   # Módulos desacoplados del sistema
│   ├── builder/            # Armador de PCs / Compatibilidad
│   ├── catalog/            # Productos, Categorías y Marcas
│   ├── dashboard/          # Métricas e informes gráficos
│   ├── inventory/          # Stock físico y N° Serie / IMEI
│   ├── pos/                # Punto de Venta y Facturación
│   ├── rma/                # Servicio Técnico y Garantías
│   └── users/              # Autenticación y Roles (RBAC)
├── config/                 # Ajustes globales de Django (settings, urls, wsgi)
├── media/                  # Archivos subidos (imágenes de productos)
├── static/                 # Recursos estáticos (CSS, JS, iconos)
├── templates/              # Plantillas base HTML
├── db.sqlite3              # Base de datos de desarrollo
├── manage.py               # Script de administración de Django
└── requirements.txt        # Dependencias del proyecto