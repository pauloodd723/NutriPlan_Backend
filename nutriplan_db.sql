-- ============================================================
-- NUTRIPLAN - Base de datos completa MySQL
-- Se ejecuta automáticamente al iniciar el backend
-- ============================================================

CREATE DATABASE IF NOT EXISTS nutriplan_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE nutriplan_db;

-- ============================================================
-- TABLA: roles
-- ============================================================
CREATE TABLE IF NOT EXISTS roles (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    nombre      VARCHAR(50) NOT NULL UNIQUE,
    descripcion VARCHAR(200),
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT IGNORE INTO roles (nombre, descripcion) VALUES
('admin',     'Administrador del sistema / desarrollador'),
('directivo', 'Directivo de institución / hospital'),
('doctor',    'Doctor o usuario clínico');

-- ============================================================
-- TABLA: instituciones
-- ============================================================
CREATE TABLE IF NOT EXISTS instituciones (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    nombre     VARCHAR(200) NOT NULL,
    nit        VARCHAR(50),
    ciudad     VARCHAR(100),
    activa     BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================
-- TABLA: tokens_acceso
-- ============================================================
CREATE TABLE IF NOT EXISTS tokens_acceso (
    id                   INT AUTO_INCREMENT PRIMARY KEY,
    token                VARCHAR(100) NOT NULL UNIQUE,
    institucion_id       INT,
    generado_por         INT,
    usado                BOOLEAN DEFAULT FALSE,
    usado_por_usuario_id INT DEFAULT NULL,
    fecha_expiracion     DATETIME,
    created_at           TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (institucion_id) REFERENCES instituciones(id) ON DELETE SET NULL
);

-- ============================================================
-- TABLA: usuarios
-- ============================================================
CREATE TABLE IF NOT EXISTS usuarios (
    id                  INT AUTO_INCREMENT PRIMARY KEY,
    username            VARCHAR(100) NOT NULL UNIQUE,
    password_hash       VARCHAR(255) NOT NULL,
    rol_id              INT NOT NULL,
    institucion_id      INT,
    creado_por          INT,
    nombre_display      VARCHAR(200) DEFAULT NULL COMMENT 'Nombre que aparece en PDF y perfil',
    email               VARCHAR(200) DEFAULT NULL COMMENT 'Correo electrónico',
    identificacion      VARCHAR(20)  DEFAULT NULL COMMENT 'Cédula / documento',
    firma_imagen        LONGTEXT     DEFAULT NULL COMMENT 'Firma en base64 (PNG)',
    terminos_aceptados  BOOLEAN      DEFAULT FALSE,
    terminos_fecha      DATETIME     DEFAULT NULL,
    activo              BOOLEAN DEFAULT TRUE,
    ultimo_login        DATETIME,
    created_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at          TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (rol_id)         REFERENCES roles(id),
    FOREIGN KEY (institucion_id) REFERENCES instituciones(id) ON DELETE SET NULL,
    FOREIGN KEY (creado_por)     REFERENCES usuarios(id) ON DELETE SET NULL
);

-- Admin inicial: usuario=admin, password=admin123
-- Hash bcrypt de 'admin123'
INSERT IGNORE INTO usuarios (username, password_hash, rol_id, nombre_display, terminos_aceptados)
VALUES (
    'admin',
    '$2b$12$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi',
    1,
    'Administrador NutriPlan',
    TRUE
);

-- ============================================================
-- TABLA: pacientes
-- ============================================================
CREATE TABLE IF NOT EXISTS pacientes (
    id               INT AUTO_INCREMENT PRIMARY KEY,
    doctor_id        INT NOT NULL,
    institucion_id   INT,
    identificacion   VARCHAR(20)  DEFAULT NULL COMMENT 'Cédula del paciente',
    email            VARCHAR(200) DEFAULT NULL COMMENT 'Correo del paciente',
    nombre           VARCHAR(200) NOT NULL,
    edad             INT,
    sexo_biologico   ENUM('Femenino','Masculino') NOT NULL,
    peso_kg          DECIMAL(5,2),
    estatura_cm      DECIMAL(5,1),
    imc              DECIMAL(4,2),
    nivel_actividad  ENUM('sedentario','ligero','moderado','activo','muy_activo'),
    objetivo_principal VARCHAR(100),
    comidas_por_dia  INT DEFAULT 5,
    glucosa_ayunas   DECIMAL(6,2),
    hba1c            DECIMAL(4,2),
    medicamentos     TEXT,
    activo           BOOLEAN DEFAULT TRUE,
    created_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (doctor_id)      REFERENCES usuarios(id) ON DELETE RESTRICT,
    FOREIGN KEY (institucion_id) REFERENCES instituciones(id) ON DELETE SET NULL
);

-- ============================================================
-- TABLA: condiciones_medicas_paciente
-- ============================================================
CREATE TABLE IF NOT EXISTS condiciones_medicas_paciente (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    paciente_id  INT NOT NULL,
    condicion    VARCHAR(100) NOT NULL,
    FOREIGN KEY (paciente_id) REFERENCES pacientes(id) ON DELETE CASCADE
);

-- ============================================================
-- TABLA: preferencias_paciente
-- ============================================================
CREATE TABLE IF NOT EXISTS preferencias_paciente (
    id                 INT AUTO_INCREMENT PRIMARY KEY,
    paciente_id        INT NOT NULL UNIQUE,
    tipo_alimentacion  VARCHAR(100),
    restricciones      TEXT,
    presupuesto        ENUM('economico','moderado','sin_restriccion') DEFAULT 'moderado',
    notas_adicionales  TEXT,
    alimentos_favoritos TEXT,
    FOREIGN KEY (paciente_id) REFERENCES pacientes(id) ON DELETE CASCADE
);

-- ============================================================
-- TABLA: planes_nutricionales
-- ============================================================
CREATE TABLE IF NOT EXISTS planes_nutricionales (
    id                   INT AUTO_INCREMENT PRIMARY KEY,
    paciente_id          INT NOT NULL,
    doctor_id            INT NOT NULL,
    contenido_plan       LONGTEXT NOT NULL,
    calorias_estimadas   INT,
    carbohidratos_g      DECIMAL(6,2),
    proteinas_g          DECIMAL(6,2),
    grasas_g             DECIMAL(6,2),
    observaciones        TEXT,
    version              INT DEFAULT 1,
    activo               BOOLEAN DEFAULT TRUE,
    created_at           TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (paciente_id) REFERENCES pacientes(id) ON DELETE CASCADE,
    FOREIGN KEY (doctor_id)   REFERENCES usuarios(id) ON DELETE RESTRICT
);

-- ============================================================
-- TABLA: sesiones_consulta
-- ============================================================
CREATE TABLE IF NOT EXISTS sesiones_consulta (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    paciente_id     INT NOT NULL,
    doctor_id       INT NOT NULL,
    plan_id         INT,
    notas_sesion    TEXT,
    fecha_consulta  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (paciente_id) REFERENCES pacientes(id) ON DELETE CASCADE,
    FOREIGN KEY (doctor_id)   REFERENCES usuarios(id) ON DELETE RESTRICT,
    FOREIGN KEY (plan_id)     REFERENCES planes_nutricionales(id) ON DELETE SET NULL
);

-- ============================================================
-- TABLA: audit_log
-- ============================================================
CREATE TABLE IF NOT EXISTS audit_log (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    usuario_id INT,
    accion     VARCHAR(200) NOT NULL,
    detalle    TEXT,
    ip_address VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id) ON DELETE SET NULL
);

-- ============================================================
-- ÍNDICES
-- ============================================================
CREATE INDEX IF NOT EXISTS idx_pacientes_doctor         ON pacientes(doctor_id);
CREATE INDEX IF NOT EXISTS idx_pacientes_institucion    ON pacientes(institucion_id);
CREATE INDEX IF NOT EXISTS idx_pacientes_identificacion ON pacientes(identificacion);
CREATE INDEX IF NOT EXISTS idx_planes_paciente          ON planes_nutricionales(paciente_id);
CREATE INDEX IF NOT EXISTS idx_tokens_token             ON tokens_acceso(token);
CREATE INDEX IF NOT EXISTS idx_usuarios_username        ON usuarios(username);
CREATE INDEX IF NOT EXISTS idx_usuarios_email           ON usuarios(email);
CREATE INDEX IF NOT EXISTS idx_usuarios_identificacion  ON usuarios(identificacion);
CREATE INDEX IF NOT EXISTS idx_sesiones_paciente        ON sesiones_consulta(paciente_id);

-- ============================================================
-- VISTAS
-- ============================================================
CREATE OR REPLACE VIEW v_pacientes_resumen AS
SELECT
    p.id,
    p.identificacion,
    p.nombre           AS paciente,
    p.email            AS email_paciente,
    p.edad,
    p.sexo_biologico,
    p.peso_kg,
    p.estatura_cm,
    p.imc,
    p.glucosa_ayunas,
    p.hba1c,
    p.objetivo_principal,
    u.username         AS doctor_username,
    u.nombre_display   AS doctor_nombre,
    u.email            AS doctor_email,
    i.nombre           AS institucion,
    p.created_at
FROM pacientes p
JOIN usuarios u ON p.doctor_id = u.id
LEFT JOIN instituciones i ON p.institucion_id = i.id
WHERE p.activo = TRUE;

CREATE OR REPLACE VIEW v_historial_planes AS
SELECT
    pl.id               AS plan_id,
    pa.identificacion   AS identificacion_paciente,
    pa.nombre           AS paciente,
    pa.email            AS email_paciente,
    u.username          AS doctor,
    u.nombre_display    AS doctor_nombre,
    u.email             AS doctor_email,
    pl.calorias_estimadas,
    pl.carbohidratos_g,
    pl.proteinas_g,
    pl.grasas_g,
    pl.version,
    pl.created_at       AS fecha_plan
FROM planes_nutricionales pl
JOIN pacientes pa ON pl.paciente_id = pa.id
JOIN usuarios u  ON pl.doctor_id   = u.id
ORDER BY pl.created_at DESC;

CREATE OR REPLACE VIEW v_tokens_resumen AS
SELECT
    t.token,
    t.usado,
    t.fecha_expiracion,
    u_gen.username  AS generado_por,
    u_uso.username  AS usado_por,
    i.nombre        AS institucion,
    t.created_at
FROM tokens_acceso t
LEFT JOIN usuarios u_gen ON t.generado_por         = u_gen.id
LEFT JOIN usuarios u_uso ON t.usado_por_usuario_id = u_uso.id
LEFT JOIN instituciones i ON t.institucion_id      = i.id;
